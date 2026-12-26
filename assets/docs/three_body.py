"""
三体问题数值模拟 (P4)
使用四阶龙格-库塔 (RK4) 离散化牛顿运动方程。
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib

# 防止中文乱码
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
matplotlib.rcParams['axes.unicode_minus'] = False

# --- 物理参数 ---
masses = np.array([1.0, 1.0, 1.0])
G = 1.0

# --- 初始条件：著名的“8字形”周期轨道 ---
state_initial = np.array([
    -0.97000436,  0.24308753,   # 天体1 位置
     0.97000436, -0.24308753,   # 天体2 位置
     0.0,          0.0,         # 天体3 位置
     0.4662036850, 0.4323657300, # 天体1 速度
     0.4662036850, 0.4323657300, # 天体2 速度
    -0.93240737,  -0.86473146   # 天体3 速度
])

# 微扰版（速度扰动1%，展示混沌）
state_perturbed = state_initial.copy()
state_perturbed[6] *= 1.01   # 天体1的x方向速度增加1%

# --- 能量计算函数（用于监测数值稳定性） ---
def compute_energy(state, masses, G):
    """计算系统总能量（动能+势能），用于检验数值积分可靠性"""
    x1, y1, x2, y2, x3, y3 = state[0:6]
    vx1, vy1, vx2, vy2, vx3, vy3 = state[6:12]
    # 动能
    KE = 0.5 * masses[0] * (vx1**2 + vy1**2) + \
         0.5 * masses[1] * (vx2**2 + vy2**2) + \
         0.5 * masses[2] * (vx3**2 + vy3**2)
    # 势能
    r12 = np.sqrt((x2-x1)**2 + (y2-y1)**2) + 1e-12
    r13 = np.sqrt((x3-x1)**2 + (y3-y1)**2) + 1e-12
    r23 = np.sqrt((x3-x2)**2 + (y3-y2)**2) + 1e-12
    PE = -G * masses[0]*masses[1]/r12 - G * masses[0]*masses[2]/r13 - G * masses[1]*masses[2]/r23
    return KE + PE

# --- 加速度计算 ---
def compute_accelerations(state):
    x1, y1, x2, y2, x3, y3 = state[0:6]
    r12 = np.array([x2 - x1, y2 - y1])
    r13 = np.array([x3 - x1, y3 - y1])
    r23 = np.array([x3 - x2, y3 - y2])
    dist12 = np.linalg.norm(r12) + 1e-12
    dist13 = np.linalg.norm(r13) + 1e-12
    dist23 = np.linalg.norm(r23) + 1e-12
    a1 = G * masses[1] * r12 / dist12**3 + G * masses[2] * r13 / dist13**3
    a2 = G * masses[0] * (-r12) / dist12**3 + G * masses[2] * r23 / dist23**3
    a3 = G * masses[0] * (-r13) / dist13**3 + G * masses[1] * (-r23) / dist23**3
    return np.array([a1[0], a1[1], a2[0], a2[1], a3[0], a3[1]])

# --- RK4积分器 ---
def rk4_step(state, dt):
    def derivatives(s):
        return np.concatenate([s[6:12], compute_accelerations(s)])
    k1 = derivatives(state)
    k2 = derivatives(state + 0.5 * dt * k1)
    k3 = derivatives(state + 0.5 * dt * k2)
    k4 = derivatives(state + dt * k3)
    return state + (dt / 6.0) * (k1 + 2*k2 + 2*k3 + k4)

# --- 模拟函数（带过程打印） ---
def run_simulation(initial_state, total_time=50.0, dt=0.001, label="模拟"):
    steps = int(total_time / dt)
    trajectory = np.zeros((steps, 12))
    state = initial_state.copy()
    
    # 记录初始能量
    E0 = compute_energy(state, masses, G)
    print(f"[{label}] 初始能量: {E0:.6f}")
    
    for i in range(steps):
        trajectory[i] = state
        state = rk4_step(state, dt)
        # 每10%打印一次进度
        if (i + 1) % (steps // 10) == 0:
            progress = (i + 1) / steps * 100
            E_current = compute_energy(state, masses, G)
            print(f"[{label}] 进度 {progress:.0f}%, 当前能量: {E_current:.6f}")
    
    # 记录最终能量
    E_final = compute_energy(state, masses, G)
    drift = abs(E_final - E0) / abs(E0) * 100
    print(f"[{label}] 最终能量: {E_final:.6f}, 能量漂移: {drift:.4f}%")
    print(f"[{label}] 模拟完成！\\n")
    return trajectory

# ========== 开始运行 ==========
print("=" * 50)
print("开始 P4 三体问题数值模拟")
print("=" * 50)

print("\\n>>> 实验1: 稳定轨道 (8字形初始条件)")
traj_stable = run_simulation(state_initial, dt=0.01, label="稳定解")

print("\\n>>> 实验2: 混沌轨道 (速度扰动1%)")
traj_chaos = run_simulation(state_perturbed, dt=0.01, label="混沌解")

# ========== 绘图 ==========
print("正在生成对比图...")
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

# 稳定解
ax1.plot(traj_stable[:,0], traj_stable[:,1], label='天体1', linewidth=1)
ax1.plot(traj_stable[:,2], traj_stable[:,3], label='天体2', linewidth=1)
ax1.plot(traj_stable[:,4], traj_stable[:,5], label='天体3', linewidth=1)
ax1.scatter(traj_stable[-1,0], traj_stable[-1,1], c='red', s=50, label='终点')
ax1.set_title("稳定解 (8字形周期轨道)")
ax1.legend(); ax1.grid(True); ax1.axis('equal')

# 混沌解
ax2.plot(traj_chaos[:,0], traj_chaos[:,1], label='天体1(扰动)', linewidth=1)
ax2.plot(traj_chaos[:,2], traj_chaos[:,3], label='天体2(扰动)', linewidth=1)
ax2.plot(traj_chaos[:,4], traj_chaos[:,5], label='天体3(扰动)', linewidth=1)
ax2.scatter(traj_chaos[-1,0], traj_chaos[-1,1], c='red', s=50, label='终点')
ax2.set_title("混沌解 (初值扰动1%)")
ax2.legend(); ax2.grid(True); ax2.axis('equal')

plt.suptitle("P4 三体问题：初值敏感性对比", fontsize=16)
print("图形窗口已弹出，请截图保存。")
plt.show()