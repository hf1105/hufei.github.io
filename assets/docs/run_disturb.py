import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from ecosim import EcosystemCA

# ====================== 配置参数 ======================
SIZE = 80
SIM_STEPS = 2000
FIXED_SEED = 42

# 固定参数
P_COLONIZE = 0.3
P_REPLACE_SHRUB = 0.2
P_REPLACE_FOREST = 0.1

# 三组 p_disturb（任务书要求：0.0001, 0.001, 0.01）
P_DISTURB_VALUES = [0.0001, 0.001, 0.01]

# 路径（与全组保持一致）
base_dir = os.path.dirname(os.path.abspath(__file__))
data_dir = os.path.join(os.path.dirname(base_dir), "data")
fig_dir = os.path.join(os.path.dirname(base_dir), "figures")
os.makedirs(data_dir, exist_ok=True)
os.makedirs(fig_dir, exist_ok=True)

# 自定义配色（全组完全一致）
color_list = ["white", "#90EE90", "#228B22", "#8B4513"]
custom_cmap = ListedColormap(color_list)
bounds = [-0.5, 0.5, 1.5, 2.5, 3.5]
norm = BoundaryNorm(bounds, custom_cmap.N)

# 时序图颜色
colors = {"bare": "gray", "herb": "#90EE90", "shrub": "#228B22", "forest": "#8B4513"}
# =====================================================

print("=" * 50)
print("开始运行扰动概率对照实验")
print("=" * 50)

# ---------- 1. 生成固定的初始网格 ----------
print("\n[1/5] 生成固定的初始网格（三组共用）...")
temp_ca = EcosystemCA(size=SIZE, seed=FIXED_SEED)
init_grid = temp_ca.grid.copy()
total_cells = SIZE * SIZE
init_bare = np.sum(init_grid == 0)
init_herb = np.sum(init_grid == 1)
print(f"      初始: 裸地{init_bare} ({init_bare/total_cells:.1%}), 草本{init_herb} ({init_herb/total_cells:.1%})")

# ---------- 2. 批量运行 ----------
print("\n[2/5] 开始批量运行三组实验...")
all_results = []

for idx, p_disturb in enumerate(P_DISTURB_VALUES, 1):
    print(f"\\n  --- 第 {idx}/3 组: p_disturb = {p_disturb} ---")
    
    ca = EcosystemCA(
        size=SIZE,
        p_colonize=P_COLONIZE,
        p_replace_shrub=P_REPLACE_SHRUB,
        p_replace_forest=P_REPLACE_FOREST,
        p_disturb=p_disturb,
        seed=FIXED_SEED
    )
    # 手动覆盖初始网格（确保三组完全一致）
    ca.grid = init_grid.copy()
    
    count_history = []
    shannon_history = []
    
    for step in range(SIM_STEPS + 1):
        stat = ca.get_stats()
        count_history.append(stat["count"])
        shannon_history.append(stat["shannon"])
        if step < SIM_STEPS:
            ca.step()
        if step % 500 == 0:
            print(f"      step {step}/{SIM_STEPS}")
    
    count_history = np.array(count_history)
    shannon_history = np.array(shannon_history)
    
    for step in range(SIM_STEPS + 1):
        all_results.append({
            "p_disturb": p_disturb,
            "step": step,
            "bare": count_history[step, 0],
            "herb": count_history[step, 1],
            "shrub": count_history[step, 2],
            "forest": count_history[step, 3],
            "shannon": shannon_history[step]
        })
    
    max_forest_idx = np.argmax(count_history[:, 3])
    print(f"      最大森林: {count_history[max_forest_idx, 3]} (第{max_forest_idx}步)")
    print(f"      最终森林: {count_history[-1, 3]}")
    print(f"      香农均值: {np.mean(shannon_history):.4f}")

# ---------- 3. 保存CSV ----------
print("\n[3/5] 保存CSV数据...")
df = pd.DataFrame(all_results)
csv_path = os.path.join(data_dir, "disturb_experiment.csv")
df.to_csv(csv_path, index=False)
print(f"      已保存: {csv_path} ({len(df)} 行)")

# ---------- 4. 绘图：三组占比对比 ----------
print("\n[4/5] 生成对比图...")
ln4 = np.log(4)

fig, axes = plt.subplots(1, 3, figsize=(18, 5))
for idx, p in enumerate(P_DISTURB_VALUES):
    ax = axes[idx]
    sub = df[df["p_disturb"] == p]
    
    ax.plot(sub["step"], sub["bare"], color=colors["bare"], label="Bare", linewidth=1.5)
    ax.plot(sub["step"], sub["herb"], color=colors["herb"], label="Herb", linewidth=1.5)
    ax.plot(sub["step"], sub["shrub"], color=colors["shrub"], label="Shrub", linewidth=1.5)
    ax.plot(sub["step"], sub["forest"], color=colors["forest"], label="Forest", linewidth=1.5)
    
    ax.set_title(f"p_disturb = {p}")
    ax.set_xlabel("Time step")
    ax.set_ylabel("Count")
    ax.grid(alpha=0.3)
    if idx == 2:
        ax.legend(loc="upper right")

plt.suptitle("Vegetation counts under different disturbance probabilities")
plt.tight_layout()
plt.savefig(os.path.join(fig_dir, "disturb_proportion_comparison.png"), dpi=150)
plt.close()
print("      已保存: figures/disturb_proportion_comparison.png")

# ---------- 5. 绘图：香农对比 ----------
plt.figure(figsize=(10, 6))
for p in P_DISTURB_VALUES:
    sub = df[df["p_disturb"] == p]
    plt.plot(sub["step"], sub["shannon"], label=f"p_disturb = {p}", linewidth=2)

plt.axhline(y=ln4, linestyle="--", color="black", label=f"H_max = ln4 = {ln4:.3f}")
plt.xlabel("Time step")
plt.ylabel("Shannon diversity index H")
plt.title("Shannon diversity comparison")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(fig_dir, "disturb_shannon_comparison.png"), dpi=150)
plt.close()
print("      已保存: figures/disturb_shannon_comparison.png")

# ---------- 6. 汇总统计表 ----------
print("\n[5/5] 生成汇总统计表...")
summary_rows = []
for p in P_DISTURB_VALUES:
    sub = df[df["p_disturb"] == p]
    max_forest_idx = sub["forest"].idxmax()
    max_forest_step = sub.loc[max_forest_idx, "step"]
    
    summary_rows.append({
        "p_disturb": p,
        "init_herb": round(sub.iloc[0]["herb"], 4),
        "final_herb": round(sub.iloc[-1]["herb"], 4),
        "final_forest": round(sub.iloc[-1]["forest"], 4),
        "max_forest": round(sub["forest"].max(), 4),
        "max_forest_step": int(max_forest_step),
        "shannon_mean": round(sub["shannon"].mean(), 4),
        "shannon_final": round(sub.iloc[-1]["shannon"], 4),
        "shannon_gap_to_max": round(ln4 - sub.iloc[-1]["shannon"], 4),
    })

summary_df = pd.DataFrame(summary_rows)
summary_df.to_csv(os.path.join(data_dir, "disturb_summary.csv"), index=False)

print("\n" + "=" * 50)
print("汇总表格：")
print("=" * 50)
print(summary_df.to_string(index=False))
print(f"\n理论最大香农指数 H_max = ln4 = {ln4:.4f}")
print("\n✅ 全部完成！")