# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 2 集：设计哲学初见：内存、类型、整体运算与广播

本集用几个小例子预览 NumPy 的四条核心理念：
理念一 数组是一块内存加一套解读方式；理念二 同质定长；理念三 整体运算；
理念四 形状对上就能算，能不复制就不复制。最后看 NumPy 在科学 Python 里的位置。
计时结果和你的电脑有关，每次运行也会略有不同。

运行：在本文件夹里 ``uv run --with numpy python ep02_design_philosophy.py``
（NumPy 2.5.5，Python 3.12 及以上）。
所有示例只用模拟数据。``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
"""

# %% [1] 导入
import time

import numpy as np
from pyscience_np_data import make_scores, make_temps

# %% [2] 一个例子：每科成绩减去该科平均分（循环写法）
scores = make_scores()
mean = scores.mean(axis=0)
print(mean)

diff_loop = np.empty(scores.shape)
for i in range(scores.shape[0]):
    for j in range(scores.shape[1]):
        diff_loop[i, j] = scores[i, j] - mean[j]
print(diff_loop)

# %% [3] 同一个计算，一行写完
diff = scores - mean
print(np.array_equal(diff, diff_loop))
print(scores.shape, mean.shape, diff.shape)

# %% [4] 理念一：同一块内存，不同的解读方式
a = np.arange(12)
print(a.dtype, a.shape, a.strides)

b = a.reshape(3, 4)
print(b.shape, b.strides)
print(np.shares_memory(a, b))
print(b)
print(b.T.shape, b.T.strides)

# %% [5] 理念二：同质定长
x = np.array([1, 2.5, 3])
print(x, x.dtype)

y = np.array([1, 2, 3])
print(y.dtype, y.itemsize)

small = np.array([200, 100], dtype=np.uint8)
print(small + small)

# %% [6] 混进一个字符串：全部变成字符串
z = np.array([1, 2.5, "3"])
print(z, z.dtype)

# %% [7] 理念三：整体运算（摄氏度换成华氏度）
temps, city, day, hour = make_temps()
flat = temps.ravel().tolist()

t0 = time.perf_counter()
f_loop = [t * 9 / 5 + 32 for t in flat]
t1 = time.perf_counter()
f_vec = temps * 9 / 5 + 32
t2 = time.perf_counter()

print(temps.size, f_vec.shape)
print(f"循环：{(t1 - t0) * 1e6:.0f} µs，整体运算：{(t2 - t1) * 1e6:.0f} µs")
print(np.allclose(np.array(f_loop).reshape(temps.shape), f_vec))

# %% [8] 理念四：能不复制就不复制
row = scores[0]
print(np.shares_memory(row, scores))

stretched = np.broadcast_to(mean, (5, 3))
print(stretched.shape, stretched.strides)
print(np.shares_memory(stretched, mean))

# %% [9] 形状对不上就会报错
try:
    row_mean = scores.mean(axis=1)
    print(row_mean.shape)
    print(scores - row_mean)
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [10] 按位置的 axis：axis=2 是哪一维？
print(temps.shape)
print(temps.mean(axis=2).shape)
print(temps.mean(axis=1).shape)

# %% [11] 提前看一个坑：改了切片，原数组也变了
first = scores[0]
first[0] = 100
print(scores[0])
