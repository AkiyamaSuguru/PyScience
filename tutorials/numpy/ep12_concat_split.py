# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 12 集：拼接与拆分

本集讲拼接与拆分：concatenate 沿已有的维拼接，stack 新增一个维再堆叠；vstack、hstack、
column_stack、dstack 这几个快捷写法；np.block 拼分块矩阵；split 均分、array_split 不均分、
unstack 沿一维拆开；tile 与 repeat 的区别；拼接总会分配新内存，循环里先收集再一次性 stack。
示例数据是直接敲出来的三张小成绩表：A 班第 1、2 次考试，B 班第 1 次考试（各 5 名学生 × 3 门课）。

运行：在本文件夹里 ``uv run --with numpy python ep12_concat_split.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 导入 NumPy，敲出三张小成绩表
import numpy as np

a1 = np.array([[86, 70, 64], [72, 64, 82], [81, 78, 82], [80, 62, 73], [72, 67, 69]])
a2 = np.array([[88, 75, 70], [70, 68, 85], [84, 80, 80], [78, 66, 75], [75, 70, 72]])
b1 = np.array([[90, 85, 78], [65, 72, 70], [77, 69, 88], [83, 74, 66], [70, 80, 75]])
print(a1.shape, a2.shape, b1.shape)

# %% [2] concatenate：沿已有的第 0 维拼
both = np.concatenate([a1, b1])
print(both.shape)
print(both[4:6])

# %% [3] concatenate：axis=1 横着拼
side = np.concatenate([a1, a2], axis=1)
print(side.shape)
print(side[0])

# %% [4] 常见报错：其他维的长度要一样
try:
    bad = np.concatenate([a1, a2[:, :2]])
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [5] stack：新增一个维再堆叠
exams = np.stack([a1, a2])
print(exams.shape)
print(exams[1, 0])

# %% [6] stack 的 axis：新维放在哪
pair = np.stack([a1, a2], axis=-1)
print(pair.shape)
print(pair[0])

# %% [7] 常见报错：stack 要求形状完全相同
try:
    bad = np.stack([a1, b1[:3]])
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [8] vstack 与 hstack
v = np.array([1, 2, 3])
w = np.array([4, 5, 6])
print(np.vstack([v, w]))
print(np.hstack([v, w]))
print(np.vstack([a1, b1]).shape)
print(np.hstack([a1, a2]).shape)

# %% [9] column_stack 与 dstack
print(np.column_stack([v, w]))
print(np.dstack([a1, a2]).shape)

# %% [10] 版本注意：row_stack 已移除
print(hasattr(np, "row_stack"))
print(hasattr(np, "vstack"))

# %% [11] 拼接总会分配新内存
print(np.shares_memory(a1, both))
c = np.concatenate([a1, b1])
c[0, 0] = 0
print(a1[0, 0])

# %% [12] 循环里：先收集，最后一次 stack
rows = []
for k in range(3):
    rows.append(np.full(3, k))
print(np.stack(rows))

# %% [13] np.block：拼分块矩阵
I = np.eye(2, dtype=int)
Z = np.zeros((2, 2), dtype=int)
print(np.block([[I, Z], [Z, 2 * I]]))

# %% [14] split：均分
x = np.arange(10)
left, right = np.split(x, 2)
print(left, right)
p, q, r = np.split(x, [3, 7])
print(p, q, r)

# %% [15] 二维的 split：拆回两个班
ca, cb = np.split(both, 2)
print(ca.shape, cb.shape)
print(np.array_equal(cb, b1))
print(np.shares_memory(both, cb))

# %% [16] 常见报错：分不均
try:
    bad = np.split(x, 3)
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [17] array_split：不均分
g1, g2, g3 = np.array_split(both, 3)
print(g1.shape, g2.shape, g3.shape)

# %% [18] unstack：沿一维拆开（NumPy 2.1 新增）
parts = np.unstack(exams)
print(type(parts), len(parts))
print(parts[0].shape, np.array_equal(parts[0], a1))
print(np.split(exams, 2)[0].shape)

# %% [19] tile 与 repeat
print(np.tile([1, 2, 3], 2))
print(np.repeat([1, 2, 3], 2))
print(np.tile(a1, (1, 2)).shape)
print(np.repeat(a1, 2, axis=0).shape)

# %% [20] 练一练：先想形状，再运行
print(np.concatenate([a1, a2, b1]).shape)
print(np.stack([a1, a2, b1], axis=1).shape)
print(np.array_split(np.arange(7), 3)[0])
