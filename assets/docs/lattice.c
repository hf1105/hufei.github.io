#include "lattice.h"
#include <stdlib.h>
#include <math.h>
#include <string.h>

static int cmp_double(const void *a, const void *b) {
    double da = *(const double*)a;
    double db = *(const double*)b;
    return (da > db) - (da < db);
}

void set_seed(unsigned int seed) {
    srand(seed);
}

void init_terrain(double *terrain, int lx, int ly, int mode, unsigned int seed) {
    int n = lx * ly;
    double *vals = (double*)malloc(n * sizeof(double));
    srand(seed);
    for (int k = 0; k < n; k++) {
        vals[k] = (double)rand() / RAND_MAX;
    }

    if (mode == 0) {
        // 完全随机
    } else if (mode == 1) {
        // 随机重排
        for (int k = n - 1; k > 0; k--) {
            int r = rand() % (k + 1);
            double tmp = vals[k]; vals[k] = vals[r]; vals[r] = tmp;
        }
    } else if (mode == 2) {
        // 排序后按从左到右、从上到下分配
        qsort(vals, n, sizeof(double), cmp_double);
    } else if (mode == 3) {
        // 排序后按 i+j 从小到大分配
        qsort(vals, n, sizeof(double), cmp_double);
        int *idx = (int*)malloc(n * sizeof(int));
        for (int k = 0; k < n; k++) idx[k] = k;
        for (int a = 0; a < n; a++) {
            for (int b = a + 1; b < n; b++) {
                int ia = idx[a] / ly, ja = idx[a] % ly;
                int ib = idx[b] / ly, jb = idx[b] % ly;
                if (ia + ja > ib + jb ||
                    (ia + ja == ib + jb && (ia > ib || (ia == ib && ja > jb)))) {
                    int tmp = idx[a]; idx[a] = idx[b]; idx[b] = tmp;
                }
            }
        }
        double *out = (double*)malloc(n * sizeof(double));
        for (int k = 0; k < n; k++) out[idx[k]] = vals[k];
        memcpy(vals, out, n * sizeof(double));
        free(idx); free(out);
    } else if (mode == 4) {
        // 排序后按到中心距离从小到大分配
        qsort(vals, n, sizeof(double), cmp_double);
        int ci = lx / 2, cj = ly / 2;
        int *idx = (int*)malloc(n * sizeof(int));
        for (int k = 0; k < n; k++) idx[k] = k;
        for (int a = 0; a < n; a++) {
            for (int b = a + 1; b < n; b++) {
                int ia = idx[a] / ly, ja = idx[a] % ly;
                int ib = idx[b] / ly, jb = idx[b] % ly;
                int da = (ia - ci)*(ia - ci) + (ja - cj)*(ja - cj);
                int db = (ib - ci)*(ib - ci) + (jb - cj)*(jb - cj);
                if (da > db) {
                    int tmp = idx[a]; idx[a] = idx[b]; idx[b] = tmp;
                }
            }
        }
        double *out = (double*)malloc(n * sizeof(double));
        for (int k = 0; k < n; k++) out[idx[k]] = vals[k];
        memcpy(vals, out, n * sizeof(double));
        free(idx); free(out);
    }

    memcpy(terrain, vals, n * sizeof(double));
    free(vals);
}

double local_roughness(double *terrain, int lx, int ly, int i, int j) {
    double v = terrain[i * ly + j];
    double sum = 0.0;
    if (i > 0)    sum += fabs(v - terrain[(i - 1) * ly + j]);
    if (i < lx-1) sum += fabs(v - terrain[(i + 1) * ly + j]);
    if (j > 0)    sum += fabs(v - terrain[i * ly + (j - 1)]);
    if (j < ly-1) sum += fabs(v - terrain[i * ly + (j + 1)]);
    return sum;
}

double global_roughness(double *terrain, int lx, int ly) {
    double sum = 0.0;
    for (int i = 0; i < lx; i++)
        for (int j = 0; j < ly; j++)
            sum += local_roughness(terrain, lx, ly, i, j);
    return sum;
}

int random_walk(double *terrain, int lx, int ly,
                int start_i, int start_j,
                double T, int steps,
                int *path_i, int *path_j) {
    int cur_i = start_i, cur_j = start_j;
    for (int t = 0; t < steps; t++) {
        path_i[t] = cur_i;
        path_j[t] = cur_j;

        int dir = rand() % 4;
        int ni = cur_i, nj = cur_j;
        if (dir == 0) ni--;
        else if (dir == 1) ni++;
        else if (dir == 2) nj--;
        else if (dir == 3) nj++;

        if (ni < 0 || ni >= lx || nj < 0 || nj >= ly) continue;

        double v_cur = terrain[cur_i * ly + cur_j];
        double v_next = terrain[ni * ly + nj];
        double delta = v_next - v_cur;
        double p = (delta <= 0.0) ? 1.0 : exp(-delta / T);
        double r = (double)rand() / RAND_MAX;
        if (r < p) {
            cur_i = ni;
            cur_j = nj;
        }
    }
    return 0;
}