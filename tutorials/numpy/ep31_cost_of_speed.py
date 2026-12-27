# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 31 集：回望设计哲学（上）：快的代价

回望设计哲学（上）：快的代价。把四条理念各带来的好处和代价放在一起再看一次：
理念一（内存加解读方式）让切片不复制，代价是改一处、处处变；
理念二（同质定长）省内存、算得快，代价是溢出、截断和精度有限；
理念三（整体运算）把循环交给底层，代价是中间数组占内存、前后依赖的递推写不成整体运算；
理念四（广播、视图）不用复制数据，代价是广播可能撑爆内存或悄悄算错形状。
最后讲什么时候不该用 NumPy。计时结果和电脑有关。

运行：在本文件夹里 ``uv run --with numpy python ep31_cost_of_speed.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 理念一的好处：切片不复制
import numpy as np

a = np.arange(12)
b = a.reshape(3, 4)
print(np.shares_memory(a, b))
print(a.strides, b.strides)
b[0, 0] = 100
print(a[:4])

# %% [2] 理念一的代价：改一处，处处变
a = np.arange(8)
part = a[2:5]
part[:] = -1
print(a)
a = np.arange(8)
safe = a[2:5].copy()
safe[:] = -1
print(a)

# %% [3] 理念一的代价：视图可能不连续
m = np.arange(12).reshape(3, 4)
t = m.T
print(m.flags["C_CONTIGUOUS"], t.flags["C_CONTIGUOUS"])
print(np.shares_memory(m.ravel(), m))
print(np.shares_memory(t.ravel(), m))

# %% [4] 理念二的好处：省内存
x64 = np.zeros(1_000_000)
x32 = np.zeros(1_000_000, dtype=np.float32)
print(x64.itemsize, x64.nbytes / 1e6, "MB")
print(x32.itemsize, x32.nbytes / 1e6, "MB")

# %% [5] 理念二的代价：溢出和截断
a8 = np.array([250, 5], dtype=np.uint8)
print(a8 + 10)
print(a8.astype(np.int16) + 10)
f = np.array([1.7, -1.7, 2.5])
print(f.astype(np.int64))
print(np.round(f).astype(np.int64))

# %% [6] 理念二的代价：精度有限
print(0.1 + 0.2 == 0.3)
print(np.isclose(0.1 + 0.2, 0.3))
big = np.float32(16_777_216)
print(big + np.float32(1))
print(np.float64(16_777_216) + 1)

# %% [7] 理念二的代价：混合类型会变样
arr = np.array([1, "a", 2.5])
print(arr, arr.dtype)
print(arr[0] + arr[2])

# %% [8] 理念三的好处：循环交给底层
import time


def best_ms(f, n=5):
    best = float("inf")
    for _ in range(n):
        t0 = time.perf_counter()
        f()
        best = min(best, time.perf_counter() - t0)
    return round(best * 1000, 2)


x = np.arange(1_000_000, dtype=np.float64)
xs = x.tolist()
print(best_ms(lambda: sum(v * v for v in xs)))
print(best_ms(lambda: (x * x).sum()))

# %% [9] 理念三的代价：中间数组
x = np.arange(1_000_000, dtype=np.float64)
y = x**2 + 2 * x + 1
print(x.nbytes / 1e6, "MB")
z = x + 1
z *= z
print(np.array_equal(y, z))

# %% [10] 理念三的代价：前后依赖的递推
y = np.empty(6)
y[0] = 1.0
for i in range(1, 6):
    y[i] = 0.5 * y[i - 1] + 1
print(y)

# %% [11] 理念四的好处：广播不复制
col = np.arange(3).reshape(3, 1)
row = np.arange(4)
print((col + row).shape)
view = np.broadcast_to(row, (3, 4))
print(view.strides, np.shares_memory(view, row))

# %% [12] 理念四的代价：撑爆内存、悄悄算错
print(np.broadcast_shapes((10_000, 1), (1, 10_000)))
print(10_000 * 10_000 * 8 / 1e6, "MB")
x = np.array([1.0, 2.0, 3.0])
y = np.array([[1.0], [2.0], [3.0]])
print((x - y).shape)
print((x - y.ravel()).shape)

# %% [13] 不规则数据：NumPy 不擅长
try:
    rows = [[1, 2, 3], [4, 5]]
    print([len(r) for r in rows])
    arr = np.array(rows)
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [14] 练一练：先想结果，再运行
a = np.arange(6)
b = a[::2]
b += 10
print(a)
print(np.array([100], dtype=np.int8) * 2)
print((np.ones((3, 1)) + np.ones(4)).shape)
