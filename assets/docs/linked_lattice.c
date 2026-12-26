#include "linked_lattice.h"
#include <stdlib.h>
#include <math.h>
#include <string.h>

static Node *grid[L][L] = {NULL};
static Node *entry = NULL;

void set_seed(unsigned int seed) {
    srand(seed);
}

void build_lattice(void) {
    for (int i = 0; i < L; i++) {
        for (int j = 0; j < L; j++) {
            grid[i][j] = (Node*)malloc(sizeof(Node));
            grid[i][j]->i = i;
            grid[i][j]->j = j;
            grid[i][j]->value = 0.0;
            grid[i][j]->up = grid[i][j]->down = grid[i][j]->left = grid[i][j]->right = NULL;
        }
    }
    for (int i = 0; i < L; i++) {
        for (int j = 0; j < L; j++) {
            if (i > 0)    grid[i][j]->up = grid[i-1][j];
            if (i < L-1)  grid[i][j]->down = grid[i+1][j];
            if (j > 0)    grid[i][j]->left = grid[i][j-1];
            if (j < L-1)  grid[i][j]->right = grid[i][j+1];
        }
    }
    entry = grid[L/2][L/2];  // 0-based (50,50)，对应课件 1-based (51,51)
}

void free_lattice(void) {
    for (int i = 0; i < L; i++) {
        for (int j = 0; j < L; j++) {
            free(grid[i][j]);
            grid[i][j] = NULL;
        }
    }
    entry = NULL;
}

void set_terrain_from_array(double *terrain, int lx, int ly) {
    for (int i = 0; i < lx; i++) {
        for (int j = 0; j < ly; j++) {
            grid[i][j]->value = terrain[i * ly + j];
        }
    }
}

static double local_roughness_node(Node *n) {
    double v = n->value;
    double sum = 0.0;
    if (n->up)    sum += fabs(v - n->up->value);
    if (n->down)  sum += fabs(v - n->down->value);
    if (n->left)  sum += fabs(v - n->left->value);
    if (n->right) sum += fabs(v - n->right->value);
    return sum;
}

double global_roughness_linked(void) {
    double sum = 0.0;
    for (int i = 0; i < L; i++) {
        for (int j = 0; j < L; j++) {
            sum += local_roughness_node(grid[i][j]);
        }
    }
    return sum;
}

int traverse_all(int *out_i, int *out_j) {
    int visited[L][L] = {0};
    Node *queue[L * L];
    int head = 0, tail = 0, count = 0;
    if (!entry) return 0;
    queue[tail++] = entry;
    visited[entry->i][entry->j] = 1;

    while (head < tail) {
        Node *n = queue[head++];
        out_i[count] = n->i;
        out_j[count] = n->j;
        count++;

        Node *neis[4] = {n->up, n->down, n->left, n->right};
        for (int k = 0; k < 4; k++) {
            if (neis[k] && !visited[neis[k]->i][neis[k]->j]) {
                visited[neis[k]->i][neis[k]->j] = 1;
                queue[tail++] = neis[k];
            }
        }
    }
    return count;
}

int random_walk_linked(double T, int steps, int *path_i, int *path_j) {
    if (!entry) return -1;
    Node *cur = entry;
    for (int t = 0; t < steps; t++) {
        path_i[t] = cur->i;
        path_j[t] = cur->j;

        int dir = rand() % 4;
        Node *next = NULL;
        if (dir == 0) next = cur->up;
        else if (dir == 1) next = cur->down;
        else if (dir == 2) next = cur->left;
        else if (dir == 3) next = cur->right;

        if (!next) continue;

        double delta = next->value - cur->value;
        double p = (delta <= 0.0) ? 1.0 : exp(-delta / T);
        double r = (double)rand() / RAND_MAX;
        if (r < p) {
            cur = next;
        }
    }
    return 0;
}

Node* get_entry(void) {
    return entry;
}