# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 1 集：列表不够用：为什么需要 NumPy

本集对比 Python 列表和 NumPy 数组：列表的“乘法”其实是重复；同样把 100 万个数乘以 2，
数组比列表推导快得多；列表在内存里是一排指针，数组是一排紧挨着的数；最后认识本系列的示例数据。
计时结果和你的电脑有关，每次运行也会略有不同。

运行：在本文件夹里 ``uv run --with numpy python ep01_why_numpy.py``
（NumPy 2.5.5，Python 3.12 及以上）。
所有示例只用模拟数据。``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
"""

# %% [1] 导入
import sys
import time
import timeit

import numpy as np
from pyscience_np_data import make_scores, make_temps, make_tiny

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

# %% [5] 100 万个数乘以 2：计时对比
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

# %% [6] 两种算法结果相同
print(np.array_equal(doubled_list, doubled_arr))

# %% [7] 求和：内置 sum 与数组的 .sum()
t0 = time.perf_counter()
s_list = sum(big_list)
t1 = time.perf_counter()
s_arr = big_arr.sum()
t2 = time.perf_counter()
print(s_list, s_arr)
print(f"sum(列表)：{(t1 - t0) * 1000:.1f} ms")
print(f"数组 .sum()：{(t2 - t1) * 1000:.2f} ms")
print(big_arr.mean(), big_arr.max())

# %% [8] 列表擅长的事：一个一个往后加
names = []
for i in range(3):
    names.append(f"student_{i}")
print(names)

grow = np.array([1, 2, 3])
grow = np.append(grow, 4)
print(grow)

# %% [9] 粗略比较内存
list_bytes = sys.getsizeof(big_list) + sum(sys.getsizeof(x) for x in big_list)
print(f"列表：约 {list_bytes / 1e6:.0f} MB")
print(f"数组：{big_arr.nbytes / 1e6:.0f} MB")
print(sys.getsizeof(12345), big_arr.itemsize)

# %% [10] 列表里什么都能放，数组只有一种类型
mixed = [1, 2.5, "3"]
print([type(x).__name__ for x in mixed])
print(big_arr.dtype, big_arr.itemsize)

# %% [11] 确认 NumPy 版本
print(np.__version__)

# %% [12] 本系列的示例数据
tiny = make_tiny()
print(tiny.shape)
print(tiny[0])

scores = make_scores()
print(scores.shape)
print(scores)

temps, city, day, hour = make_temps()
print(temps.shape)
print(city)
print(temps[0, 0, :6])

# %% [13] 坑：列表转数组也要时间
t0 = time.perf_counter()
converted = np.array(big_list)
t1 = time.perf_counter()
print(f"列表转数组：{(t1 - t0) * 1000:.1f} ms")

# %% [14] 坑：计时要多跑几次
best_list = min(timeit.repeat(lambda: [x * 2 for x in big_list], number=1, repeat=5))
best_arr = min(timeit.repeat(lambda: big_arr * 2, number=1, repeat=5))
print(f"列表推导（5 次取最快）：{best_list * 1000:.1f} ms")
print(f"数组乘法（5 次取最快）：{best_arr * 1000:.2f} ms")
