#ifndef LATTICE_H
#define LATTICE_H

#define L 101
#define MAX_STEPS 5000

void set_seed(unsigned int seed);
void init_terrain(double *terrain, int lx, int ly, int mode, unsigned int seed);
double local_roughness(double *terrain, int lx, int ly, int i, int j);
double global_roughness(double *terrain, int lx, int ly);
int random_walk(double *terrain, int lx, int ly,
                int start_i, int start_j,
                double T, int steps,
                int *path_i, int *path_j);

#endif