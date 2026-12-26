# Lab2 Checkpoint 1

## 实验内容
- C 语言静态数组实现 101×101 方格子（若按 100×100，修改 `#define L 100`）。
- 实现 4 种地形分布：随机重排、排序按行列、排序按 i+j、排序按距离中心。
- 实现局域粗糙度与全局粗糙度计算。
- 实现温度模型随机行走，路径长度 5000（≥1000），记录路径。
- Python 使用 ctypes 传递地势、驱动行走、取回路径，并用 matplotlib 绘制地形图与路径。

## 文件说明
- `lattice.h` / `lattice.c`：C 核心代码
- `run_checkpoint1.py`：Python 调用与绘图
- 编译命令：
  - Linux/macOS: `gcc -O2 -fPIC -shared lattice.c -o liblattice.so -lm`
  - Windows: `gcc -O2 -shared lattice.c -o lattice.dll -lm`
- 运行命令：`python run_checkpoint1.py`

## 实现细节
- 地势值在 [0,1) 均匀分布。
- 局域粗糙度：`rho_i = sum_j |v_i - v_j|`。
- 全局粗糙度：所有格点局域粗糙度之和。
- 随机行走接受概率：`delta <= 0` 时概率 1；否则 `exp(-delta / T)`。
- 路径长度：5000。

## 结果
程序输出每个地形的全局粗糙度与路径长度，并生成 surface 与 contour 图。