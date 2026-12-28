# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 11 集：形状变换与 axis 的真正含义

本集讲形状变换与 axis：reshape（含 -1）按 C 顺序（行优先）重新分组，数据顺序不变；
reshape 和转置的区别；ravel 与 flatten；transpose、.T、swapaxes、moveaxis 调换维度顺序；
expand_dims、None、squeeze 增减长度为 1 的维；
把 axis 理解为“沿着哪一维走、哪一维被压掉”，以及 keepdims。
示例是 np.arange 和直接敲出来的小气温表 temps（2 个城市 × 3 天 × 4 个时刻）。

运行：在本文件夹里 ``uv run --with numpy python ep11_shape_axis.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 导入 NumPy；reshape：按顺序重新分组
import numpy as np

a = np.arange(24)
b = a.reshape(2, 3, 4)
print(b)

# %% [2] 同样 24 个数，换一种分组
c = a.reshape(4, 3, 2)
print(c[0])
print(c.shape)

# %% [3] reshape 通常是视图：形状只是元数据
print(np.shares_memory(a, b))
b[0, 0, 0] = 100
print(a[:3])
a[0] = 0

# %% [4] -1：让 NumPy 自己算
print(a.reshape(4, -1).shape)
print(a.reshape(-1, 6).shape)

# %% [5] 常见报错：总数对不上
try:
    bad = a.reshape(5, 5)
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [6] 常见报错：两个 -1
try:
    bad = a.reshape(-1, -1)
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [7] 版本注意：newshape 参数已移除
try:
    print(np.reshape(a, (4, 6)).shape)
    print(np.reshape(a, shape=(4, 6)).shape)
    bad = np.reshape(a, newshape=(4, 6))
except TypeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [8] reshape 不等于转置
m = np.arange(6).reshape(2, 3)
print(m.reshape(3, 2))
print(m.T)

# %% [9] 转置也是视图，只是改了 strides
print(np.shares_memory(m, m.T))
print(m.strides, m.T.strides)

# %% [10] ravel 与 flatten
print(m.ravel())
print(np.shares_memory(m, m.ravel()))
print(np.shares_memory(m, m.flatten()))
print(np.shares_memory(m.T, m.T.ravel()))

# %% [11] reshape 什么时候会复制
try:
    print(np.reshape(m, -1, copy=False))
    bad = np.reshape(m.T, -1, copy=False)
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [12] temps：城市 × 日期 × 时刻
temps = np.array(
    [
        [[-6.2, -7.5, 0.9, -2.8], [-6.3, -8.0, 1.5, -2.1], [-4.8, -6.1, 2.7, -0.9]],
        [[12.1, 11.4, 18.6, 15.2], [12.8, 12.0, 19.3, 15.9], [11.5, 10.9, 17.8, 14.6]],
    ]
)
print(temps.shape)

# %% [13] 改成“城市 × 全部时刻”
flat = temps.reshape(2, -1)
print(flat.shape)
print(temps[0, 1, :3])
print(flat[0, 4:7])

# %% [14] 再还原
back = flat.reshape(2, 3, 4)
print(np.array_equal(back, temps))

# %% [15] 城市和日期合成一维：每一天一行
rows = temps.reshape(-1, 4)
print(rows.shape)
print(rows.argmax(axis=1))

# %% [16] moveaxis：把“时刻”维移到最前面
by_hour = np.moveaxis(temps, 2, 0)
print(by_hour.shape)
print(by_hour[2, 0, 0], temps[0, 0, 2])

# %% [17] transpose 和 swapaxes
print(temps.transpose(2, 0, 1).shape)
print(np.swapaxes(temps, 0, 2).shape)
print(temps.T.shape)

# %% [18] 增加长度为 1 的维
v = np.arange(3)
print(v[None, :].shape)
print(v[:, None].shape)
print(np.expand_dims(v, axis=0).shape)

# %% [19] squeeze：去掉长度为 1 的维
try:
    x = np.zeros((1, 3, 1))
    print(x.squeeze().shape)
    print(x.squeeze(axis=0).shape)
    bad = x.squeeze(axis=1)
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [20] axis：哪一维被压掉
print(m)
print(m.sum(axis=0))
print(m.sum(axis=1))

# %% [21] 三维的 axis
print(temps.mean(axis=2).shape)
print(temps.mean(axis=1).shape)
print(temps.mean(axis=(1, 2)).round(1))

# %% [22] keepdims：压掉的维留下长度 1
daily = temps.mean(axis=2, keepdims=True)
print(daily.shape)
print((temps - daily).shape)

# %% [23] 练一练：先想形状，再运行
print(temps.reshape(6, 4).shape)
print(temps.sum(axis=0).shape)
print(np.moveaxis(temps, 0, -1).shape)
