# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 3 集：ndarray 解剖：shape、ndim、size、dtype 与 nbytes

本集逐个认识 ndarray 的基本属性：shape、ndim、size、dtype、itemsize、nbytes，
以及 len()、.data、.T 和 .tolist()。示例是 np.arange(24).reshape(2, 3, 4)（0 到 23）
和直接敲出来的小气温表 temps（2 个城市 × 3 天 × 4 个时刻）。所有数据都在代码里写出。

运行：在本文件夹里 ``uv run --with numpy python ep03_ndarray_anatomy.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 导入 NumPy，造一个三维数组
import numpy as np

a = np.arange(24).reshape(2, 3, 4)
print(a)

# %% [2] shape 和 ndim
print(a.shape)
print(a.ndim)
print(len(a.shape))

# %% [3] 用索引一层层打开
print(a[0])
print(a[0, 1])
print(a[0, 1, 2])

# %% [4] size 和 len()
print(a.size)
print(2 * 3 * 4)
print(len(a))
print(len(a[0]), len(a[0, 0]))

# %% [5] dtype、itemsize 和 nbytes
print(a.dtype)
print(a.itemsize)
print(a.nbytes)
print(a.nbytes == a.size * a.itemsize)

# %% [6] 换成 temps 看一看
temps = np.array(
    [
        [[-6.2, -7.5, 0.9, -2.8], [-6.3, -8.0, 1.5, -2.1], [-4.8, -6.1, 2.7, -0.9]],
        [[12.1, 11.4, 18.6, 15.2], [12.8, 12.0, 19.3, 15.9], [11.5, 10.9, 17.8, 14.6]],
    ]
)
print(temps.shape, temps.ndim, temps.size)
print(temps.dtype, temps.itemsize, temps.nbytes)

# %% [7] 自己记下每一维是什么
city = np.array(["Beijing", "Guangzhou"])
day = np.array([1, 2, 3])
hour = np.array([0, 6, 12, 18])
print(city.shape, day.shape, hour.shape)

# %% [8] 0 维数组和空数组
s = np.array(5)
print(s.shape, s.ndim, s.size)
e = np.zeros((0, 3))
print(e.shape, e.ndim, e.size, e.nbytes)

# %% [9] 0 维数组没有 len()
try:
    print(len(s))
except TypeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [10] 数据缓冲区和元数据
buf = a.data
print(type(buf).__name__, buf.nbytes)
print(a.shape, a.dtype, a.strides)

# %% [11] 转置 .T
print(a.T.shape)
v = np.arange(3)
print(v.shape, v.T.shape)

# %% [12] 不要直接给 shape 赋值
b = np.arange(6)
b.shape = (2, 3)
print(b.shape)

# %% [13] 改形状请用 reshape
b = np.arange(6)
c = b.reshape(2, 3)
print(b.shape, c.shape)

# %% [14] 变回 Python 列表：.tolist()
first = a[0]
lst = first.tolist()
print(lst)
t1 = type(first[0, 0]).__name__
t2 = type(lst[0][0]).__name__
print(t1, t2)

# %% [15] 常见坑：(3,)、(3, 1)、(1, 3) 不一样
x = np.zeros(3)
y = np.zeros((3, 1))
z = np.zeros((1, 3))
print(x.shape, y.shape, z.shape)
print(x.ndim, y.ndim, z.ndim)
print((x + y).shape)
