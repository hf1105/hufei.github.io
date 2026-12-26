import ctypes
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import cm
import sys

L = 101
MAX_STEPS = 5000
T = 1.0

if sys.platform.startswith("win"):
    lib_path = "./linked_lattice.dll"
else:
    lib_path = "./liblinked.so"
lib = ctypes.CDLL(lib_path)

lib.set_seed.argtypes = [ctypes.c_uint]
lib.build_lattice.argtypes = []
lib.free_lattice.argtypes = []
lib.set_terrain_from_array.argtypes = [ctypes.POINTER(ctypes.c_double), ctypes.c_int, ctypes.c_int]
lib.global_roughness_linked.argtypes = []
lib.global_roughness_linked.restype = ctypes.c_double
lib.random_walk_linked.argtypes = [ctypes.c_double, ctypes.c_int, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int)]
lib.random_walk_linked.restype = ctypes.c_int
lib.traverse_all.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int)]
lib.traverse_all.restype = ctypes.c_int

def generate_terrain(mode, seed=42):
    rng = np.random.default_rng(seed)
    vals = rng.random(L * L)
    if mode == 0:
        return vals.reshape((L, L))
    if mode == 1:
        rng.shuffle(vals)
        return vals.reshape((L, L))
    if mode == 2:
        vals.sort()
        return vals.reshape((L, L))
    if mode == 3:
        vals.sort()
        coords = [(i + j, i, j) for i in range(L) for j in range(L)]
        coords.sort()
        out = np.empty((L, L))
        for k, (_, i, j) in enumerate(coords):
            out[i, j] = vals[k]
        return out
    if mode == 4:
        vals.sort()
        ci, cj = L // 2, L // 2
        coords = [((i - ci)**2 + (j - cj)**2, i, j) for i in range(L) for j in range(L)]
        coords.sort()
        out = np.empty((L, L))
        for k, (_, i, j) in enumerate(coords):
            out[i, j] = vals[k]
        return out
    raise ValueError

def plot_terrain(terrain, path_i, path_j, gr, title, fname):
    X, Y = np.meshgrid(np.arange(L), np.arange(L), indexing="ij")
    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection="3d")
    ax.plot_surface(X, Y, terrain, cmap=cm.terrain, alpha=0.8)
    ax.plot(path_i, path_j, terrain[path_i, path_j], color="red", linewidth=1.0, label="walk path")
    ax.set_title(f"{title}\\nGlobal roughness = {gr:.2f}")
    ax.set_xlabel("i")
    ax.set_ylabel("j")
    ax.set_zlabel("height")
    ax.legend()
    plt.tight_layout()
    plt.savefig(fname, dpi=150)
    plt.close(fig)

    fig2, ax2 = plt.subplots(figsize=(8, 7))
    cs = ax2.contourf(X, Y, terrain, levels=20, cmap=cm.terrain)
    fig2.colorbar(cs, ax=ax2)
    ax2.plot(path_i, path_j, color="red", linewidth=1.0)
    ax2.set_title(f"{title} contour\\nGlobal roughness = {gr:.2f}")
    ax2.set_xlabel("i")
    ax2.set_ylabel("j")
    plt.tight_layout()
    plt.savefig(fname.replace(".png", "_contour.png"), dpi=150)
    plt.close(fig2)

def main():
    lib.build_lattice()
    lib.set_seed(123)

    out_i = (ctypes.c_int * (L * L))()
    out_j = (ctypes.c_int * (L * L))()
    count = lib.traverse_all(out_i, out_j)
    print(f"Traversed {count} nodes (expected {L*L})")

    modes = [1, 2, 3, 4]
    titles = [
        "Random reshuffle",
        "Sorted row-major",
        "Sorted by i+j",
        "Sorted by distance to center"
    ]
    for mode, title in zip(modes, titles):
        terrain = generate_terrain(mode)
        c_terrain = np.ascontiguousarray(terrain, dtype=np.float64)
        ptr = c_terrain.ctypes.data_as(ctypes.POINTER(ctypes.c_double))
        lib.set_terrain_from_array(ptr, L, L)
        gr = lib.global_roughness_linked()
        path_i = (ctypes.c_int * MAX_STEPS)()
        path_j = (ctypes.c_int * MAX_STEPS)()
        lib.set_seed(123)
        lib.random_walk_linked(ctypes.c_double(T), MAX_STEPS, path_i, path_j)
        pi = np.array(path_i[:MAX_STEPS], dtype=np.int32)
        pj = np.array(path_j[:MAX_STEPS], dtype=np.int32)
        fname = f"linked_terrain_mode_{mode}.png"
        plot_terrain(terrain, pi, pj, gr, title, fname)
        print(f"mode={mode}, global roughness={gr:.4f}, path length={len(pi)}")
    lib.free_lattice()

if __name__ == "__main__":
    main()