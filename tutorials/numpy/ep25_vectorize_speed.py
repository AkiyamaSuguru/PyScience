# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 25 集：向量化与性能：怎样让代码快起来

本集讲向量化与性能：先写一个计时函数 best_ms（用 time.perf_counter 计时，取多次中最快的一次）；
日较差的循环写法与向量化写法；把计算距离矩阵的三层循环一步一步改成向量化，每一步都计时；
a = a + b 与 a += b 的区别、out= 参数；np.vectorize 和 apply_along_axis 并不提速；
C 序数组按行和按列遍历的速度差别；float32 与 float64；中间数组太大时分块处理；
数组很小时向量化的优势不明显。计时结果和电脑有关，每次运行也会略有不同。

运行：在本文件夹里 ``uv run --with numpy python ep25_vectorize_speed.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 先写一个计时函数
import time

import numpy as np


def best_ms(f, n=5):
    times = []
    for _ in range(n):
        t0 = time.perf_counter()
        f()
        times.append(time.perf_counter() - t0)
    return round(min(times) * 1000, 3)


print(best_ms(lambda: sum(range(100_000))))

# %% [2] 数据：10 万天的最高和最低气温
rng = np.random.default_rng(0)
hi = rng.uniform(20, 30, 100_000)
lo = hi - rng.uniform(5, 10, 100_000)
print(hi[:3].round(1))
print(lo[:3].round(1))


# %% [3] 日较差：循环与向量化
def range_loop():
    out = np.empty(len(hi))
    for i in range(len(hi)):
        out[i] = hi[i] - lo[i]
    return out


print(best_ms(range_loop))
print(best_ms(lambda: hi - lo))
print(np.array_equal(range_loop(), hi - lo))


# %% [4] 累计和：循环与 np.cumsum
def running_loop():
    out = np.empty(len(hi))
    total = 0.0
    for i in range(len(hi)):
        total += hi[i]
        out[i] = total
    return out


print(best_ms(running_loop))
print(best_ms(lambda: np.cumsum(hi)))
print(np.allclose(running_loop(), np.cumsum(hi)))


# %% [5] 不要在循环里 np.append
def grow_append():
    out = np.array([])
    for i in range(20_000):
        out = np.append(out, i * 0.5)
    return out


def grow_empty():
    out = np.empty(20_000)
    for i in range(20_000):
        out[i] = i * 0.5
    return out


print(best_ms(grow_append, 3))
print(best_ms(grow_empty))
print(best_ms(lambda: np.arange(20_000) * 0.5))

# %% [6] 距离矩阵：300 个点
pts = rng.random((300, 2))
n = len(pts)
print(pts.shape)
print(pts[:2].round(3))


# %% [7] 第 1 步：三层循环
def dist_v1():
    d = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            s = 0.0
            for k in range(2):
                s += (pts[i, k] - pts[j, k]) ** 2
            d[i, j] = s**0.5
    return d


print(best_ms(dist_v1, 3))


# %% [8] 第 2 步：去掉最里层的循环
def dist_v2():
    d = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            d[i, j] = np.sqrt(np.sum((pts[i] - pts[j]) ** 2))
    return d


print(best_ms(dist_v2, 3))


# %% [9] 第 3 步：一次算出一整行
def dist_v3():
    d = np.zeros((n, n))
    for i in range(n):
        d[i] = np.sqrt(np.sum((pts[i] - pts) ** 2, axis=1))
    return d


print(best_ms(dist_v3, 3))


# %% [10] 第 4 步：广播，一个循环都不要
def dist_v4():
    diff = pts[:, None, :] - pts[None, :, :]
    return np.sqrt((diff**2).sum(axis=-1))


print(best_ms(dist_v4, 3))
print(np.allclose(dist_v1(), dist_v4()))

# %% [11] a = a + b 与 a += b
a = np.ones(5_000_000)
b = np.ones(5_000_000)
old = id(a)
a = a + b
print(id(a) == old)
old = id(a)
a += b
print(id(a) == old)


# %% [12] 原地运算省掉临时数组
def add_new():
    return a + b


def add_inplace():
    np.add(a, b, out=a)


print(best_ms(add_new))
print(best_ms(add_inplace))

# %% [13] np.vectorize 并不提速
x = rng.normal(size=1_000_000)


def f(v):
    return v * 2 if v > 0 else 0.0


vf = np.vectorize(f)
print(best_ms(lambda: vf(x), 3))
print(best_ms(lambda: np.where(x > 0, x * 2, 0.0)))

# %% [14] apply_along_axis 也一样
m = rng.random((2000, 200))
print(best_ms(lambda: np.apply_along_axis(np.max, 1, m), 3))
print(best_ms(lambda: m.max(axis=1)))

# %% [15] 按行与按列：内存连续性
big = np.ones((3000, 3000))


def by_rows():
    for i in range(3000):
        big[i, :].sum()


def by_cols():
    for i in range(3000):
        big[:, i].sum()


print(best_ms(by_rows, 3))
print(best_ms(by_cols, 3))

# %% [16] float32 与 float64
x64 = rng.random(10_000_000)
x32 = x64.astype(np.float32)
print(x64.nbytes // 10**6, x32.nbytes // 10**6)
print(best_ms(lambda: x64.sum()))
print(best_ms(lambda: x32.sum()))
print(x64.sum(), x32.sum())

# %% [17] 向量化的边界：中间数组太大
N = 20_000
print(N * N * 2 * 8 / 1e9)

# %% [18] 分块处理：每次 500 个点
N = 3000
P = rng.random((N, 2))


def nearest_chunked(size=500):
    near = np.empty(N)
    for st in range(0, N, size):
        blk = P[st : st + size]
        d2 = ((blk[:, None, :] - P[None, :, :]) ** 2).sum(axis=-1)
        d2[np.arange(len(blk)), np.arange(st, st + len(blk))] = np.inf
        near[st : st + size] = np.sqrt(d2.min(axis=1))
    return near


r = nearest_chunked()
print(r.shape, r.mean().round(4))
print(500 * N * 2 * 8 / 1e6)

# %% [19] 数组很小时：差别不明显
s = rng.random(10)


def repeat(g, k=10_000):
    for _ in range(k):
        g()


print(best_ms(lambda: repeat(lambda: [v * 2 for v in s.tolist()])))
print(best_ms(lambda: repeat(lambda: s * 2)))

# %% [20] 练一练：先想结果，再运行
c = np.zeros(3)
old = id(c)
c *= 2
print(id(c) == old)
c = c * 2
print(id(c) == old)
