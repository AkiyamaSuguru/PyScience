# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 2 集：设计哲学初见：内存、类型、整体运算与广播

本集用几个小例子预览 NumPy 的四条核心理念：
理念一 数组是一块内存加一套解读方式；理念二 同质定长；理念三 整体运算；
理念四 形状对上就能算，能不复制就不复制。最后看 NumPy 在科学 Python 里的位置。
所有数据都在代码里直接写出，可以按顺序复制进 Jupyter 笔记本逐格运行。

运行：在本文件夹里 ``uv run --with numpy python ep02_design_philosophy.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 导入 NumPy
import numpy as np

# %% [2] 成绩表：当场敲出来
scores = np.array(
    [
        [86, 70, 64],
        [72, 64, 82],
        [81, 78, 82],
        [80, 62, 73],
        [72, 67, 69],
    ]
)
print(scores.shape)

# %% [3] 一个例子：每科成绩减去该科平均分（循环写法）
mean = scores.mean(axis=0)
print(mean)

diff_loop = np.empty(scores.shape)
for i in range(scores.shape[0]):
    for j in range(scores.shape[1]):
        diff_loop[i, j] = scores[i, j] - mean[j]
print(diff_loop)

# %% [4] 同一个计算，一行写完
diff = scores - mean
print(np.array_equal(diff, diff_loop))
print(scores.shape, mean.shape, diff.shape)

# %% [5] 理念一：同一块内存，不同的解读方式
a = np.arange(12)
print(a.dtype, a.shape, a.strides)

b = a.reshape(3, 4)
print(b.shape, b.strides)
print(np.shares_memory(a, b))
print(b)
print(b.T.shape, b.T.strides)

# %% [6] 理念二：同质定长
x = np.array([1, 2.5, 3])
print(x, x.dtype)

y = np.array([1, 2, 3])
print(y.dtype, y.itemsize)

small = np.array([200, 100], dtype=np.uint8)
print(small + small)

# %% [7] 混进一个字符串：全部变成字符串
z = np.array([1, 2.5, "3"])
print(z, z.dtype)

# %% [8] 小气温表：2 个城市 × 3 天 × 4 个时刻
temps = np.array(
    [
        [[-6.2, -7.5, 0.9, -2.8], [-6.3, -8.0, 1.5, -2.1], [-4.8, -6.1, 2.7, -0.9]],
        [[12.1, 11.4, 18.6, 15.2], [12.8, 12.0, 19.3, 15.9], [11.5, 10.9, 17.8, 14.6]],
    ]
)
print(temps.shape)

# %% [9] 理念三：整体运算（摄氏度换成华氏度）
flat = temps.ravel().tolist()
f_loop = [t * 9 / 5 + 32 for t in flat]
print(f_loop[:4])

f_vec = temps * 9 / 5 + 32
print(f_vec[0, 0])
print(np.allclose(f_loop, f_vec.ravel()))

# %% [10] 理念四：能不复制就不复制
row = scores[0]
print(np.shares_memory(row, scores))

stretched = np.broadcast_to(mean, (5, 3))
print(stretched.shape, stretched.strides)
print(np.shares_memory(stretched, mean))

# %% [11] 形状对不上就会报错
try:
    row_mean = scores.mean(axis=1)
    print(row_mean.shape)
    print(scores - row_mean)
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [12] 按位置的 axis：axis=2 是哪一维？
print(temps.shape)
print(temps.mean(axis=2).shape)
print(temps.mean(axis=1).shape)

# %% [13] 提前看一个坑：改了切片，原数组也变了
first = scores[0]
first[0] = 100
print(scores[0])
