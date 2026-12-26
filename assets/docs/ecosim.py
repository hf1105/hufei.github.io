import numpy as np

BARE = 0
HERB = 1
SHRUB = 2
FOREST = 3


class EcosystemCA:
    def __init__(self, size=80,
                 p_colonize=0.3,
                 p_replace_shrub=0.2,
                 p_replace_forest=0.1,
                 p_disturb=0.001,
                 seed=42):
        self.size = size
        self.p_colonize = p_colonize
        self.p_replace_shrub = p_replace_shrub
        self.p_replace_forest = p_replace_forest
        self.p_disturb = p_disturb

        self.rng = np.random.default_rng(seed)
        # 初始化：92%裸地，8%草本
        self.grid = np.full((size, size), BARE, dtype=np.int32)
        n_herb = int(size * size * 0.08)
        idx_i = self.rng.integers(0, size, n_herb)
        idx_j = self.rng.integers(0, size, n_herb)
        self.grid[idx_i, idx_j] = HERB

    def count_neighbor(self, grid, i, j, target_state):
        """统计8邻域内目标状态元胞数量"""
        cnt = 0
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                if di == 0 and dj == 0:
                    continue
                ni = (i + di) % self.size
                nj = (j + dj) % self.size
                if grid[ni, nj] == target_state:
                    cnt += 1
        return cnt

    def step(self):
        old_grid = self.grid.copy()
        new_grid = old_grid.copy()
        for i in range(self.size):
            for j in range(self.size):
                s = old_grid[i, j]

                # ==========仅森林受扰动变回裸地 ==========
                if s == FOREST:
                    r = self.rng.random()
                    if r < self.p_disturb:
                        new_grid[i, j] = BARE
                        continue

                # 裸地：邻域有草本才可以定植草本
                if s == BARE:
                    n_herb = self.count_neighbor(old_grid, i, j, HERB)
                    if n_herb > 0:
                        r = self.rng.random()
                        if r < self.p_colonize:
                            new_grid[i, j] = HERB

                # 草本 → 灌木：邻居灌木越多概率加成 (1 + n/8)
                elif s == HERB:
                    n_shrub = self.count_neighbor(old_grid, i, j, SHRUB)
                    prob = self.p_replace_shrub * (1.0 + n_shrub / 8.0)
                    r = self.rng.random()
                    if r < prob:
                        new_grid[i, j] = SHRUB

                # 灌木 → 森林：邻居森林越多概率加成 (1 + n/8)
                elif s == SHRUB:
                    n_forest = self.count_neighbor(old_grid, i, j, FOREST)
                    prob = self.p_replace_forest * (1.0 + n_forest / 8.0)
                    r = self.rng.random()
                    if r < prob:
                        new_grid[i, j] = FOREST

        self.grid = new_grid

    def get_stats(self):
        """统计数量 + 香农多样性指数（自然对数）"""
        counts = np.bincount(self.grid.flatten(), minlength=4)
        total = counts.sum()
        p = counts / total
        shannon = 0.0
        for pi in p:
            if pi > 1e-10:
                shannon -= pi * np.log(pi)
        return {
            "count": counts.tolist(),
            "shannon": shannon
        }


if __name__ == "__main__":
    ca = EcosystemCA(size=20, seed=42)
    for _ in range(10):
        ca.step()
    stat = ca.get_stats()
    print("cell count:", stat["count"])
    print("shannon:", stat["shannon"])
