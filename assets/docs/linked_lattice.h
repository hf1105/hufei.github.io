#ifndef LINKED_LATTICE_H
#define LINKED_LATTICE_H

#define L 101
#define MAX_STEPS 5000

typedef struct Node {
    int i, j;
    double value;
    struct Node *up;
    struct Node *down;
    struct Node *left;
    struct Node *right;
} Node;

void set_seed(unsigned int seed);
void build_lattice(void);
void free_lattice(void);
void set_terrain_from_array(double *terrain, int lx, int ly);
double global_roughness_linked(void);
int random_walk_linked(double T, int steps, int *path_i, int *path_j);
int traverse_all(int *out_i, int *out_j);
Node* get_entry(void);

#endif