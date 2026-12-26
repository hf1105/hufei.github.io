# Lab2 Checkpoint 2

## 实验内容
- C 语言定义四方向指针节点，链接为 101×101 链状方格子。
- 边界指针为 NULL，入口为中心节点 (50,50)（0-based，对应课件 1-based (51,51)）。
- 实现数组格子 → 链状格子的地势转换。
- 从入口节点出发 BFS/DFS 遍历所有节点。
- 在链状格子上计算局域粗糙度与全局粗糙度。
- 在链状格子上实现随机行走，记录路径。
- Python 通过 ctypes 调用链状格子，传递地势、驱动行走、取回路径并绘图。

## 文件说明
- `linked_lattice.h` / `linked_lattice.c`：C 链状格子实现
- `run_checkpoint2.py`：Python 调用与绘图
- 编译命令：
  - Linux/macOS: `gcc -O2 -fPIC -shared linked_lattice.c -o liblinked.so -lm`
  - Windows: `gcc -O2 -shared linked_lattice.c -o linked_lattice.dll -lm`
- 运行命令：`python run_checkpoint2.py`

## 实现细节
- 节点结构包含 `i, j, value` 和 `up/down/left/right` 四个指针。
- 使用静态二维指针数组 `grid[L][L]` 辅助建立链接。
- 遍历方案：从入口节点出发，使用队列进行 BFS，`visited` 标记防止重复。
- 随机行走规则与检查点 1 相同：`delta <= 0` 接受，否则以 `exp(-delta/T)` 接受。

## 结果
程序输出遍历节点数、每个地形的全局粗糙度与路径长度，并生成 surface 与 contour 图。