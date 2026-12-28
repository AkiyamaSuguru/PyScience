# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 26 集：步幅技巧：滑动窗口与 as_strided

本集讲步幅技巧：sliding_window_view 得到所有滑动窗口，窗口的 strides 说明它没有复制数据；
窗口视图是只读的；用窗口求滑动平均并与 np.convolve 对比，滑动最大值和极差；
对窗口做运算得到的是完整大小的新数组；给带噪声的正弦信号做平滑；二维窗口和 axis 参数；
as_strided 可以随意指定 shape 和 strides，但默认不检查越界，写入时一个位置会改到多处；
writeable=False 的只读写法；broadcast_to 用 stride 0 重复数据。

运行：在本文件夹里 ``uv run --with numpy python ep26_stride_tricks.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 准备：导入和一个小数组
import numpy as np
from numpy.lib.stride_tricks import (
    as_strided,
    sliding_window_view,
)

x = np.arange(8)
print(x)
print(x.itemsize, x.strides)

# %% [2] 滑动窗口：所有长度为 5 的窗口
w = sliding_window_view(x, 5)
print(w)
print(w.shape, w.strides)

# %% [3] 窗口没有复制数据
print(np.shares_memory(w, x))
print(w.flags.writeable)
x[4] = 40
print(w[:, 0], w[:, -1])
x[4] = 4

# %% [4] 窗口视图是只读的
try:
    w[0, 0] = 100
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [5] 数据：10 天的气温
t = np.array([12.0, 14, 13, 17, 19, 18, 21, 20, 16, 15])
w3 = sliding_window_view(t, 3)
print(w3.shape)
print(w3[:3])

# %% [6] 3 天滑动平均
m = w3.mean(axis=1)
print(m.round(2))
print(m.shape)

# %% [7] 和 np.convolve 对比
c = np.convolve(t, np.ones(3) / 3, mode="valid")
print(c.round(2))
print(np.allclose(m, c))

# %% [8] 滑动最大值、最小值和极差
print(w3.max(axis=1))
print(w3.min(axis=1))
print(np.ptp(w3, axis=1))

# %% [9] 对窗口做运算：得到新数组
r = w3 * 2
print(r.shape, np.shares_memory(r, t))
big = np.zeros(1_000_000)
wb = sliding_window_view(big, 100)
print(wb.shape, np.shares_memory(wb, big))
print(wb.size * 8 / 1e6)
print(wb.mean(axis=1).shape)

# %% [10] 平滑带噪声的正弦信号
rng = np.random.default_rng(0)
n = np.arange(200)
clean = np.sin(2 * np.pi * n / 50)
noisy = clean + rng.normal(0, 0.3, 200)
smooth = sliding_window_view(noisy, 9).mean(axis=1)
print(noisy.shape, smooth.shape)
print(np.abs(noisy - clean).mean().round(3))
print(np.abs(smooth - clean[4:-4]).mean().round(3))

# %% [11] 二维窗口：2 × 2 的小块
a = np.arange(16).reshape(4, 4)
w2 = sliding_window_view(a, (2, 2))
print(w2.shape)
print(w2[0, 0])
print(w2.mean(axis=(2, 3)))

# %% [12] axis 参数：只沿一个方向滑动
print(sliding_window_view(a, 2, axis=1).shape)
print(sliding_window_view(a, 2, axis=0).shape)
print(sliding_window_view(a, 2, axis=1)[0])

# %% [13] 窗口比数组还长
try:
    sliding_window_view(t, 11)
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [14] as_strided：手动指定 strides
base = np.arange(10)
y = base[:6]
v = as_strided(y, shape=(4, 3), strides=(8, 8))
print(v)
print(np.array_equal(v, sliding_window_view(y, 3)))

# %% [15] shape 写错：读到数组以外的内存
bad = as_strided(y, shape=(6, 3), strides=(8, 8))
print(y)
print(bad[-2:])

# %% [16] as_strided 视图：一处改，多处变
v = as_strided(y, shape=(4, 3), strides=(8, 8))
print(v.flags.writeable)
v[1, 1] = 100
print(y)
print(v)
y[2] = 2

# %% [17] 安全写法：writeable=False
try:
    v2 = as_strided(y, shape=(4, 3), strides=(8, 8), writeable=False)
    print(v2.flags.writeable)
    v2[0, 0] = 1
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [18] broadcast_to：stride 为 0
b = np.broadcast_to(np.array([1, 2, 3]), (4, 3))
print(b)
print(b.strides, b.flags.writeable)

# %% [19] 一百万行，只存 3 个数
row = np.arange(3.0)
huge = np.broadcast_to(row, (1_000_000, 3))
print(huge.shape, huge.strides)
print(np.shares_memory(huge, row))
print((huge * 2).nbytes / 1e6)

# %% [20] 需要修改时：先 copy
cb = b.copy()
cb[0, 0] = 100
print(cb.strides, cb.flags.writeable)
print(cb[:2])

# %% [21] 练一练：先想结果，再运行
z = np.arange(6)
wz = sliding_window_view(z, 4)
print(wz.shape, wz.strides)
print(wz.sum(axis=1))
