# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 8 集：基本索引与切片

本集讲基本索引与切片：一维的正负索引和 start:stop:step 切片，多维数组用 a[i, j, k] 一次定位，
整数索引会降维而切片会保留维度，a[:][1] 和 a[:, 1] 的区别，...（Ellipsis）和 np.newaxis，
用索引赋值，以及切片为什么是视图。最后在 4 个城市 1 月逐小时气温 temps（形状 (4, 31, 24)）上练习。

运行：在本文件夹里 ``uv run --with numpy python ep08_indexing_slicing.py``
（NumPy 2.5.5，Python 3.12 及以上）。
所有示例只用模拟数据。``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
"""

# %% [1] 导入
import numpy as np
from pyscience_np_data import make_temps

# %% [2] 一维：正索引和负索引
x = np.arange(10, 20)
print(x)
print(x[0], x[3], x[-1], x[-2])

# %% [3] 切片 start:stop:step
print(x[2:5])
print(x[:3], x[7:])
print(x[::2])
print(x[::-1])

# %% [4] 负步长：起点要在终点后面
print(x[7:2:-1])
print(x[2:7:-1])
print(x[-3:])

# %% [5] 切片越界不报错
print(x[5:100])
print(x[100:])

# %% [6] 常见报错：单个索引越界
try:
    print(x[10])
except IndexError as e:
    print(f"{type(e).__name__}: {e}")

# %% [7] 常见报错：下标写成了小数
try:
    print(x[len(x) / 2])
except IndexError as e:
    print(f"{type(e).__name__}: {e}")

# %% [8] 修正：用整除 //
print(x[len(x) // 2])

# %% [9] 多维数组：一次写全所有下标
a = np.arange(24).reshape(2, 3, 4)
print(a)
print(a[1, 2, 3])
print(a[1][2][3])

# %% [10] 整数索引降维，切片保留维度
print(a[1].shape)
print(a[1:2].shape)
print(a[:, 0].shape)
print(a[:, 0:1].shape)

# %% [11] 二维切片
m = np.arange(12).reshape(3, 4)
print(m)
print(m[1:, ::2])
print(m[:, -1])

# %% [12] 倒序：行倒过来、列倒过来
print(m[::-1])
print(m[:, ::-1])

# %% [13] 常见的坑：m[:][1] 不是第 1 列
print(m[:, 1])
print(m[:][1])

# %% [14] 变体写法：slice 对象和 np.s_
rows = slice(1, None)
cols = slice(None, None, 2)
print(m[rows, cols])
idx = np.s_[1:, ::2]
print(idx)
print(m[idx])

# %% [15] ...（Ellipsis）：省略中间所有的冒号
print(a[..., 0])
print(a[..., 0].shape, a[:, :, 0].shape)
print(a[0, ...].shape)

# %% [16] 常见报错：只能写一个 ...
try:
    a[..., 0, ...]
except IndexError as e:
    print(f"{type(e).__name__}: {e}")

# %% [17] np.newaxis：插入一个长度为 1 的轴
v = np.arange(3)
print(v[:, np.newaxis].shape)
print(v[np.newaxis, :].shape)
print(np.newaxis is None)

# %% [18] 预告第 13 集：列向量加行向量
print(v[:, None] * 10 + v)

# %% [19] 用索引赋值
m = np.arange(12).reshape(3, 4)
m[0] = 0
m[:, 1] = [10, 20, 30]
print(m)

# %% [20] 常见报错：赋值的形状对不上
try:
    m[:, 1] = [1, 2]
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [21] 切片是视图：只改了起点和 strides
m = np.arange(12).reshape(3, 4)
s = m[::2, ::2]
print(s)
print(m.strides, s.strides)
print(np.shares_memory(m, s))

# %% [22] 实战：4 个城市 1 月的逐小时气温
temps, city, day, hour = make_temps()
print(temps.shape)
print(city)

# %% [23] 取出想要的那一块
print(temps[0].shape)
print(temps[0, 0, 12])
print(temps[:, 14, 15])
print(temps[1, :7, 15])

# %% [24] 每天中午 12 点、每周一天
print(temps[..., 12].shape)
print(temps[:, ::7, 0].shape)
