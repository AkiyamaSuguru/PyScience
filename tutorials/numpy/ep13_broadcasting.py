# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 13 集：广播：形状不同也能算

本集讲广播：形状不同的数组也能直接做逐元素运算。两条规则：从最后一维开始对齐；
每一维要么相等，要么有一方为 1（缺的维当作 1）。读懂广播报错，并用 None（np.newaxis）
或 keepdims=True 插入长度为 1 的维来修正；用 np.broadcast_shapes 预先算结果形状；
用 np.broadcast_to 看到广播不复制数据（strides 里有 0，结果只读）。
示例是直接敲出来的小成绩表 scores（5 名学生 × 3 门课）、小气温表 temps（2 个城市 × 4 个时刻）、
九九乘法表和 4 个点的两两距离。

运行：在本文件夹里 ``uv run --with numpy python ep13_broadcasting.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 导入 NumPy；最简单的广播：数组和一个数
import numpy as np

v = np.array([1, 2, 3])
print(v * 10)
print(v + 0.5)

# %% [2] 敲出小成绩表
scores = np.array(
    [[86, 70, 64], [72, 64, 82], [81, 78, 82], [80, 62, 73], [72, 67, 69]]
)
print(scores.shape)

# %% [3] 每个人减去各科平均分
m = scores.mean(axis=0)
print(m.shape)
print(m)
d = scores - m
print(d.shape)
print(d)

# %% [4] 加权总分：每列乘一个权重
w = np.array([0.4, 0.4, 0.2])
total = (scores * w).sum(axis=1)
print(total.round(1))

# %% [5] 比较也会广播：哪些成绩高于平均
above = scores > m
print(above)
print(above.sum(axis=0))

# %% [6] 用 np.broadcast_shapes 算结果形状
print(np.broadcast_shapes((5, 3), (3,)))
print(np.broadcast_shapes((5, 1), (1, 3)))
print(np.broadcast_shapes((2, 1, 4), (3, 1)))

# %% [7] 规则不满足：报错
try:
    bad = np.broadcast_shapes((5, 3), (5,))
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [8] 常见报错：减去每个人的平均分
try:
    r = scores.mean(axis=1)
    print(r.shape)
    bad = scores - r
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [9] 修正：给 r 加一个长度为 1 的维
print(r[:, None].shape)
d2 = scores - r[:, None]
print(d2.round(1))

# %% [10] 另一种修正：keepdims=True
rk = scores.mean(axis=1, keepdims=True)
print(rk.shape)
print(np.array_equal(scores - rk, d2))

# %% [11] np.newaxis 就是 None
print(np.newaxis is None)
print(r[:, np.newaxis].shape)

# %% [12] 小气温表：每个城市减去自己的平均
temps = np.array([[-6.0, -1.5, 0.9, -3.2], [12.1, 15.8, 19.0, 14.6]])
city = temps.mean(axis=1, keepdims=True)
print(city)
print((temps - city).round(1))

# %% [13] 九九乘法表
a = np.arange(1, 10)
print(a[:, None].shape, a.shape)
t = a[:, None] * a
print(t.shape)
print(t[:3])

# %% [14] 广播不复制：broadcast_to 与 strides 里的 0
base = np.array([1, 2, 3])
b = np.broadcast_to(base, (4, 3))
print(b)
print(base.strides, b.strides)
print(np.shares_memory(base, b))

# %% [15] broadcast_to 的结果是只读的
try:
    b[0, 0] = 100
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [16] 要修改就先 copy
c = b.copy()
c[0, 0] = 100
print(c[:2])
print(base)

# %% [17] 常见坑：不小心得到 N × N
x = np.arange(3)
y = x[:, None]
print((y - x).shape)
print(y - x)

# %% [18] 4 个点两两之间的距离
pts = np.array([[0, 0], [3, 0], [0, 4], [3, 4]])
diff = pts[:, None, :] - pts[None, :, :]
print(diff.shape)
dist = np.sqrt((diff**2).sum(axis=-1))
print(dist)

# %% [19] 练一练：先想形状，再运行
print(np.broadcast_shapes((4, 1), (3,)))
print(np.broadcast_shapes((2, 3, 1), (1, 5)))
print(np.broadcast_shapes((6,), (1,)))
