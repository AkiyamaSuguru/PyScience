# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 3 集：ndarray 解剖：shape、ndim、size、dtype 与 nbytes

本集逐个认识 ndarray 的基本属性：shape、ndim、size、dtype、itemsize、nbytes，
以及 len()、.data、.T 和 .tolist()。示例是 0 到 23 的迷你数组（形状 (2, 3, 4)）
和 4 个城市 1 月逐小时气温 temps（形状 (4, 31, 24)）。

运行：在本文件夹里 ``uv run --with numpy python ep03_ndarray_anatomy.py``
（NumPy 2.5.5，Python 3.12 及以上）。
所有示例只用模拟数据。``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
"""

# %% [1] 导入
import numpy as np
from pyscience_np_data import make_temps, make_tiny

# %% [2] 一个三维数组
a = make_tiny()
print(a)

# %% [3] shape 和 ndim
print(a.shape)
print(a.ndim)
print(len(a.shape))

# %% [4] 用索引一层层打开
print(a[0])
print(a[0, 1])
print(a[0, 1, 2])

# %% [5] size 和 len()
print(a.size)
print(2 * 3 * 4)
print(len(a))
print(len(a[0]), len(a[0, 0]))

# %% [6] dtype、itemsize 和 nbytes
print(a.dtype)
print(a.itemsize)
print(a.nbytes)
print(a.nbytes == a.size * a.itemsize)

# %% [7] 换成 temps 看一看
temps, city, day, hour = make_temps()
print(temps.shape, temps.ndim, temps.size)
print(temps.dtype, temps.itemsize)
kb = round(temps.nbytes / 1024, 1)
print(temps.nbytes, "字节 ≈", kb, "KB")

# %% [8] 三个标签数组，对应三个 axis
print(city)
print(city.shape, day.shape, hour.shape)

# %% [9] 0 维数组和空数组
s = np.array(5)
print(s.shape, s.ndim, s.size)
e = np.zeros((0, 3))
print(e.shape, e.ndim, e.size, e.nbytes)

# %% [10] 0 维数组没有 len()
try:
    print(len(s))
except TypeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [11] 数据缓冲区和元数据
buf = a.data
print(type(buf).__name__, buf.nbytes)
print(a.shape, a.dtype, a.strides)

# %% [12] 转置 .T
print(a.T.shape)
v = np.arange(3)
print(v.shape, v.T.shape)

# %% [13] 不要直接给 shape 赋值
b = np.arange(6)
b.shape = (2, 3)
print(b.shape)

# %% [14] 改形状请用 reshape
b = np.arange(6)
c = b.reshape(2, 3)
print(b.shape, c.shape)

# %% [15] 变回 Python 列表：.tolist()
first = a[0]
lst = first.tolist()
print(lst)
t1 = type(first[0, 0]).__name__
t2 = type(lst[0][0]).__name__
print(t1, t2)

# %% [16] 常见坑：(3,)、(3, 1)、(1, 3) 不一样
x = np.zeros(3)
y = np.zeros((3, 1))
z = np.zeros((1, 3))
print(x.shape, y.shape, z.shape)
print(x.ndim, y.ndim, z.ndim)
print((x + y).shape)
