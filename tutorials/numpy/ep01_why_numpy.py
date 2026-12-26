# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 1 集：列表不够用：为什么需要 NumPy

本集对比 Python 列表和 NumPy 数组：列表的“乘法”其实是重复；同样把 100 万个数乘以 2，
数组比列表推导快得多；列表在内存里是一排指针，数组是一排紧挨着的数；最后看本系列的数据怎么来：都在视频里当场敲出来。
所有代码可以按顺序复制进一个 Jupyter 笔记本逐格运行。计时结果和你的电脑有关，每次运行也会略有不同。

运行：在本文件夹里 ``uv run --with numpy python ep01_why_numpy.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 导入 NumPy 并确认版本
import numpy as np

print(np.__version__)

# %% [2] 列表的“乘法”是重复
nums = [1, 2, 3, 4]
print(nums * 2)
print([x * 2 for x in nums])

# %% [3] 数组的乘法是逐个相乘
arr = np.array([1, 2, 3, 4])
print(arr * 2)
print(type(arr))

# %% [4] 列表的 + 是拼接，数组的 + 是逐个相加
print([1, 2] + [3, 4])
print(np.array([1, 2]) + np.array([3, 4]))
print(arr * arr)
print(np.sqrt(arr))

# %% [5] np.arange：生成一串整数
print(np.arange(5))
print(list(range(5)))

# %% [6] 100 万个数乘以 2：计时对比
import time

n = 1_000_000
big_list = list(range(n))
big_arr = np.arange(n)

t0 = time.perf_counter()
doubled_list = [x * 2 for x in big_list]
t1 = time.perf_counter()
doubled_arr = big_arr * 2
t2 = time.perf_counter()
print(f"列表推导：{(t1 - t0) * 1000:.1f} ms")
print(f"数组乘法：{(t2 - t1) * 1000:.1f} ms")
print(f"快了约 {(t1 - t0) / (t2 - t1):.0f} 倍")

# %% [7] 两种算法结果相同
print(np.array_equal(doubled_list, doubled_arr))

# %% [8] 求和：内置 sum 与数组的 .sum()
t0 = time.perf_counter()
s_list = sum(big_list)
t1 = time.perf_counter()
s_arr = big_arr.sum()
t2 = time.perf_counter()
print(s_list, s_arr)
print(f"sum(列表)：{(t1 - t0) * 1000:.1f} ms")
print(f"数组 .sum()：{(t2 - t1) * 1000:.2f} ms")
print(big_arr.mean(), big_arr.max())

# %% [9] 列表擅长的事：一个一个往后加
names = []
for i in range(3):
    names.append(f"student_{i}")
print(names)

grow = np.array([1, 2, 3])
grow = np.append(grow, 4)
print(grow)

# %% [10] 粗略比较内存
import sys

list_bytes = sys.getsizeof(big_list)
list_bytes += sum(sys.getsizeof(x) for x in big_list)
print(f"列表：约 {list_bytes / 1e6:.0f} MB")
print(f"数组：{big_arr.nbytes / 1e6:.0f} MB")
print(sys.getsizeof(12345), big_arr.itemsize)

# %% [11] 列表里什么都能放，数组只有一种类型
mixed = [1, 2.5, "3"]
print([type(x).__name__ for x in mixed])
print(big_arr.dtype, big_arr.itemsize)

# %% [12] 本系列的数据：当场敲出来
scores = np.array(
    [
        [86, 70, 64],
        [72, 64, 82],
        [81, 78, 82],
        [80, 62, 73],
        [72, 67, 69],
    ]
)
print(scores)
print(scores.shape)

# %% [13] 坑：列表转数组也要时间
t0 = time.perf_counter()
converted = np.array(big_list)
t1 = time.perf_counter()
print(f"列表转数组：{(t1 - t0) * 1000:.1f} ms")

# %% [14] 坑：计时要多跑几次
import timeit

list_times = timeit.repeat(lambda: [x * 2 for x in big_list], number=1, repeat=5)
arr_times = timeit.repeat(lambda: big_arr * 2, number=1, repeat=5)
best_list = min(list_times)
best_arr = min(arr_times)
print(f"列表推导（5 次取最快）：{best_list * 1000:.1f} ms")
print(f"数组乘法（5 次取最快）：{best_arr * 1000:.2f} ms")
