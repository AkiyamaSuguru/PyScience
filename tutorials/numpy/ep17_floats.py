# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 17 集：浮点数的真相

本集讲浮点数的真相：0.1 + 0.2 为什么不等于 0.3；双精度数的结构与 np.finfo；
机器精度 eps、np.spacing、np.nextafter；大数吃小数；一百万个 0.1 相加时
for 循环与 np.sum 的误差；用 np.isclose、np.allclose 比较浮点数（判据与两个坑）；
nan 不等于它自己、nan 的传染与 nansum；inf 与溢出；np.errstate；float32 与 float64。
所有示例都是直接敲出来的小数字。

运行：在本文件夹里 ``uv run --with numpy python ep17_floats.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 0.1 + 0.2 等于 0.3 吗
import numpy as np

print(0.1 + 0.2)
print(0.1 + 0.2 == 0.3)

# %% [2] 多打印几位：0.1 存的并不是 0.1
print(f"{0.1:.20f}")
print(f"{0.2:.20f}")
print(f"{0.3:.20f}")
print(f"{0.1 + 0.2:.20f}")

# %% [3] 0.1 在计算机里其实是一个分数
p, q = (0.1).as_integer_ratio()
print(p, q)
print(q == 2**55)

# %% [4] np.finfo：查看 float64 的规格
fi = np.finfo(np.float64)
print(fi.bits, fi.nexp, fi.nmant)
print(fi.eps)
print(fi.max)
print(fi.precision)

# %% [5] 机器精度 eps：1.0 旁边最近的数
eps = np.finfo(np.float64).eps
print(1.0 + eps == 1.0)
print(1.0 + eps / 2 == 1.0)
print(np.spacing(1.0))
print(np.nextafter(1.0, 2.0))

# %% [6] 大数吃小数：1e16 + 1 - 1e16
print(1e16 + 1 - 1e16)
print(np.spacing(1e16))
print(2.0**53 + 1 == 2.0**53)

# %% [7] 一百万个 0.1：for 循环逐个加
s = 0.0
for _ in range(1_000_000):
    s = s + 0.1
print(s)
print(s - 100000)

# %% [8] 一百万个 0.1：np.sum
a = np.full(1_000_000, 0.1)
t = np.sum(a)
print(t)
print(t - 100000)

# %% [9] 比较浮点数：不要用 ==
a, b = 0.1 + 0.2, 0.3
print(a == b)
print(abs(a - b))
print(abs(a - b) < 1e-9)
print(np.isclose(a, b))

# %% [10] isclose 坑一：很小的数
print(np.isclose(1e-10, 2e-10))
print(np.isclose(1e-10, 2e-10, atol=0))

# %% [11] isclose 坑二：a 和 b 换个位置
print(np.isclose(1, 2, rtol=0.5, atol=0))
print(np.isclose(2, 1, rtol=0.5, atol=0))

# %% [12] allclose：整组一起比
x = np.array([0.1 + 0.2, 1.0, 2.0])
y = np.array([0.3, 1.0, 2.0])
print(np.isclose(x, y))
print(np.allclose(x, y))
print(np.array_equal(x, y))

# %% [13] nan 不等于它自己
print(np.nan == np.nan)
x = np.array([2.0, np.nan, 5.0])
print(x == np.nan)
print(np.isnan(x))
print(x[~np.isnan(x)])

# %% [14] nan 会传染
print(np.sum(x), np.mean(x), np.max(x))
print(np.nansum(x), np.nanmean(x), np.nanmax(x))
print(np.isclose(x, x))
print(np.isclose(x, x, equal_nan=True))

# %% [15] inf：除以 0 和溢出
print(np.array([1.0, -1.0, 0.0]) / 0.0)
print(np.float64(1e308) * 10)

# %% [16] inf 怎么算
print(np.inf > 1e308)
print(np.inf + 1, np.inf - np.inf, 0 * np.inf)
v = np.array([1.0, np.inf, -np.inf, np.nan])
print(np.isinf(v))
print(np.isfinite(v))

# %% [17] np.errstate：把警告变成报错
try:
    with np.errstate(divide="raise"):
        r = np.array([1.0]) / 0.0
except FloatingPointError as e:
    print(f"{type(e).__name__}: {e}")

# %% [18] np.errstate：明知会出现，暂时不提示
with np.errstate(divide="ignore", invalid="ignore"):
    r = np.array([1.0, -1.0, 0.0]) / 0.0
print(r)

# %% [19] float32：省一半内存，精度也少一半
print(np.finfo(np.float32).eps)
print(np.finfo(np.float32).precision)
print(np.float64(np.float32(0.1)))
print(np.float32(3e38) * np.float32(10))

# %% [20] 练一练：先想结果，再运行
print(0.1 * 3 == 0.3)
print(np.isclose(0.1 * 3, 0.3))
print(np.nanmax(np.array([1.0, np.nan, 4.0])))
print(1e20 + 1 - 1e20)
