# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 5 集：内存布局与 strides：多维数组怎么摆进一维内存

本集讲多维数组怎样摆进一维内存：C 序和 F 序、strides 的含义、
手算任意元素的字节偏移，转置和带步长的切片为什么不用复制数据，
连续与不连续数组，以及按行、按列遍历的速度差别（计时和电脑有关）。
运行时会看到一条 DeprecationWarning，它是本集要演示的内容。

运行：在本文件夹里 ``uv run --with numpy python ep05_strides.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 导入 NumPy，造一个 3 行 4 列的数组
import numpy as np

a = np.arange(12, dtype=np.int64).reshape(3, 4)
print(a)
print(a.strides)

# %% [2] 手算 a[2, 1] 的字节偏移
offset = 2 * a.strides[0] + 1 * a.strides[1]
print(offset, offset // a.itemsize)
print(a[2, 1], a.ravel()[9])

# %% [3] 三维数组的 strides
t = np.arange(24).reshape(2, 3, 4)
print(t.strides)

# %% [4] reshape 按 C 序重新解读
r = a.reshape(4, 3)
print(r)
print(r.strides, np.shares_memory(a, r))

# %% [5] F 序：列优先
f = np.asfortranarray(a)
print(f.strides)
print(a.ravel(order="C"))
print(a.ravel(order="F"))

# %% [6] flags：连续不连续
print(a.flags["C_CONTIGUOUS"], a.flags["F_CONTIGUOUS"])
print(f.flags["C_CONTIGUOUS"], f.flags["F_CONTIGUOUS"])

# %% [7] 动手算一算：三维和 F 序
off = 1 * t.strides[0] + 2 * t.strides[1] + 3 * t.strides[2]
print(off, off // t.itemsize, t[1, 2, 3])
off_f = 2 * f.strides[0] + 1 * f.strides[1]
k = off_f // f.itemsize
print(off_f, k, f[2, 1], a.ravel(order="F")[k])

# %% [8] 转置：只把 strides 对调
print(a.T.strides)
print(a.T.flags["F_CONTIGUOUS"])
print(np.shares_memory(a, a.T))

# %% [9] 带步长的切片
b = a[:, ::2]
print(b)
print(b.strides, b.flags["C_CONTIGUOUS"])
print(np.shares_memory(a, b))

# %% [10] strides 也可以是 0
row = np.arange(4)
rep = np.broadcast_to(row, (3, 4))
print(rep.strides)

# %% [11] 倒着走：strides 可以是负数
x = np.arange(6)
print(x[::-1], x[::-1].strides)

# %% [12] 需要连续时：np.ascontiguousarray
c = np.ascontiguousarray(a.T)
print(c.strides, c.flags["C_CONTIGUOUS"])
print(np.shares_memory(a, c))

# %% [13] 按行遍历 vs 按列遍历
import timeit

big = np.random.default_rng(2026).random((4000, 4000))


def by_rows():
    return sum(big[i, :].sum() for i in range(big.shape[0]))


def by_cols():
    return sum(big[:, j].sum() for j in range(big.shape[1]))


t_r = min(timeit.repeat(by_rows, number=1, repeat=5))
t_c = min(timeit.repeat(by_cols, number=1, repeat=5))
print(f"按行：{t_r * 1e3:.0f} ms，按列：{t_c * 1e3:.0f} ms")

# %% [14] 换成 int32，strides 也跟着变
a32 = np.arange(12, dtype=np.int32).reshape(3, 4)
print(a32.itemsize, a32.strides)

# %% [15] 不要直接给 strides 赋值
z = np.zeros((3, 4))
z.strides = (8, 24)
print(z.strides)
