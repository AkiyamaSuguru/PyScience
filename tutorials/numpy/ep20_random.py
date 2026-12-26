# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 20 集：随机数：Generator、种子与可复现

本集讲随机数：用 np.random.default_rng(seed) 创建生成器（Generator），
integers、random、uniform、normal 抽各种分布；同一个种子得到同样的结果；
掷 6000 次骰子看频率；给测量值加正态噪声；choice、permutation、shuffle 抽签分组；
spawn 给并行任务独立的生成器；旧接口 np.random.seed / rand 的问题；
NumPy 2.5 修正了 binomial 的采样算法，可复现要连版本一起锁定。

运行：在本文件夹里 ``uv run --with numpy python ep20_random.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 创建一个生成器
import numpy as np

rng = np.random.default_rng(42)
print(rng)

# %% [2] integers：掷 10 次骰子
print(rng.integers(1, 7, size=10))
print(rng.integers(1, 7, size=10))

# %% [3] endpoint=True：包含右端
rng = np.random.default_rng(42)
print(rng.integers(1, 6, size=10, endpoint=True))

# %% [4] 同一个种子，同样的结果
a = np.random.default_rng(42).integers(1, 7, size=10)
b = np.random.default_rng(42).integers(1, 7, size=10)
c = np.random.default_rng(43).integers(1, 7, size=10)
print(a)
print(b)
print(c)
print(np.array_equal(a, b))

# %% [5] size 可以是形状
rng = np.random.default_rng(42)
print(rng.integers(1, 7, size=(2, 3)))

# %% [6] 掷 6000 次骰子：频率接近 1/6
rng = np.random.default_rng(7)
rolls = rng.integers(1, 7, size=6000)
counts = np.bincount(rolls, minlength=7)[1:]
print(counts)
print((counts / 6000).round(3))
print(round(1 / 6, 3))

# %% [7] random 与 uniform：均匀分布的小数
rng = np.random.default_rng(1)
print(rng.random(3))
print(rng.uniform(0, 10, size=3))

# %% [8] normal：正态分布
rng = np.random.default_rng(1)
z = rng.normal(0, 1, size=100000)
print(z[:5].round(2))
print(z.mean().round(3), z.std().round(3))
print(np.mean(np.abs(z) < 1).round(3))

# %% [9] 用 histogram 看正态分布的形状
counts, edges = np.histogram(z, bins=[-3, -2, -1, 0, 1, 2, 3])
print(counts)
print(edges)

# %% [10] 给测量值加噪声
rng = np.random.default_rng(1)
true = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
measured = true + rng.normal(0, 0.1, size=5)
print(measured.round(3))
print((measured - true).round(3))

# %% [11] choice：抽签
rng = np.random.default_rng(5)
names = np.array(["A", "B", "C", "D", "E", "F"])
print(rng.choice(names, size=3, replace=False))
print(rng.choice(names, size=3))

# %% [12] 不放回时，抽的个数不能比总数多
try:
    pick = rng.choice(names, size=7, replace=False)
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [13] choice 带概率 p
rng = np.random.default_rng(10)
pick = rng.choice(["红", "黄", "蓝"], size=10000, p=[0.5, 0.3, 0.2])
print(pick[:8])
v, c = np.unique(pick, return_counts=True)
print(v, c / 10000)

# %% [14] 概率加起来必须等于 1
try:
    bad = rng.choice(["红", "黄", "蓝"], size=3, p=[0.5, 0.3, 0.1])
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [15] permutation 与 shuffle：打乱顺序
rng = np.random.default_rng(5)
names = np.array(["A", "B", "C", "D", "E", "F"])
print(rng.permutation(names))
print(names)
rng.shuffle(names)
print(names)

# %% [16] 随机分成 3 组
rng = np.random.default_rng(8)
people = np.array(["A", "B", "C", "D", "E", "F"])
groups = rng.permutation(people).reshape(3, 2)
print(groups)

# %% [17] spawn：给并行任务独立的生成器
parent = np.random.default_rng(0)
kids = parent.spawn(3)
for k in kids:
    print(k.integers(0, 100, size=3))

# %% [18] 旧接口：全局种子
np.random.seed(0)
print(np.random.rand(3))
print(np.random.randint(1, 7, size=5))

# %% [19] 全局种子的问题：别处的代码会打乱它
np.random.seed(0)
x1 = np.random.rand(3)
np.random.seed(0)
_ = np.random.rand(1)
x2 = np.random.rand(3)
print(x1)
print(x2)

# %% [20] 版本注意：binomial 在 2.5 有变化
rng = np.random.default_rng(10)
print(rng.binomial(100, 0.5, size=5))
print(np.__version__)

# %% [21] 练一练：先想结果，再运行
r1 = np.random.default_rng(2026).random(2)
r2 = np.random.default_rng(2026).random(2)
print(np.array_equal(r1, r2))
rng = np.random.default_rng(1)
print(np.sort(rng.permutation(5)))
print(rng.integers(0, 1, size=3))
