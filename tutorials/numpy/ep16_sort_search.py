# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 16 集：排序、查找、计数与集合

本集讲排序、查找、计数与集合：np.sort、argsort（NumPy 2.5 新增 descending=True），
降序与 [::-1] 在相等元素和 nan 上的区别；partition / argpartition 找前几名；
searchsorted 与 digitize 把分数分到等级区间；unique（return_counts、return_inverse）、
unique_values、unique_counts；bincount（2.5 起非整数报错）、count_nonzero；
isin（in1d 已在 2.4 移除）、intersect1d、union1d、setdiff1d；histogram 统计分布。
示例都是直接敲出来的小数组：5 个人的数学成绩、10 次掷骰子的点数等。

运行：在本文件夹里 ``uv run --with numpy python ep16_sort_search.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 导入 NumPy，敲出 5 个人的数学成绩
import numpy as np

ids = np.array(["A", "B", "C", "D", "E"])
math = np.array([70, 64, 78, 62, 67])
print(ids, math)

# %% [2] np.sort：返回排好序的新数组
print(np.sort(math))
print(math)
m2 = math.copy()
m2.sort()
print(m2)

# %% [3] argsort：排好序后，每个位置原来在哪
order = np.argsort(math)
print(order)
print(ids[order])
print(math[order])

# %% [4] 降序：descending=True（NumPy 2.5 新增）
print(np.sort(math, descending=True))
rank = np.argsort(math, descending=True)
print(ids[rank])

# %% [5] 和 [::-1] 的区别一：nan 的位置
x = np.array([2.0, np.nan, 5.0, 1.0])
print(np.sort(x)[::-1])
print(np.sort(x, descending=True))

# %% [6] 和 [::-1] 的区别二：相等元素的先后
t = np.array([80, 90, 80])
print(np.argsort(t, stable=True)[::-1])
print(np.argsort(t, descending=True, stable=True))

# %% [7] partition：只找前 3 名，不用全部排序
big = np.array([67, 92, 75, 88, 59, 95, 70, 81])
p = np.partition(big, -3)
print(p)
print(p[-3:])

# %% [8] argpartition：前 3 名在哪
idx = np.argpartition(big, -3)[-3:]
print(idx)
print(big[idx])

# %% [9] searchsorted：在有序数组里找插入位置
cuts = np.array([60, 70, 80, 90])
print(np.searchsorted(cuts, [55, 60, 85, 99]))
print(np.searchsorted(cuts, [55, 60, 85, 99], side="right"))

# %% [10] 把分数分到等级
levels = np.array(["F", "D", "C", "B", "A"])
s = np.array([55, 60, 72, 85, 99])
k = np.searchsorted(cuts, s, side="right")
print(k)
print(levels[k])
print(np.array_equal(np.digitize(s, cuts), k))

# %% [11] 掷 10 次骰子：unique 去重计数
rolls = np.array([3, 6, 1, 3, 5, 6, 6, 2, 4, 3])
v, c = np.unique(rolls, return_counts=True)
print(v)
print(c)

# %% [12] return_inverse：每个元素是第几个唯一值
u, inv = np.unique(rolls, return_inverse=True)
print(inv)
print(np.array_equal(u[inv], rolls))

# %% [13] unique_values 与 unique_counts
print(np.unique_values(rolls))
r = np.unique_counts(rolls)
print(r.values, r.counts)

# %% [14] bincount：数每个非负整数出现几次
print(np.bincount(rolls))
print(np.bincount(rolls, minlength=7)[1:])

# %% [15] 版本注意：bincount 不收小数
try:
    bad = np.bincount(np.array([1.0, 2.0]))
except TypeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [16] count_nonzero：数满足条件的个数
print(np.count_nonzero(rolls == 6))
print(np.count_nonzero(rolls >= 5))

# %% [17] isin：每个元素在不在一组值里
print(np.isin(rolls, [1, 6]))
print(rolls[np.isin(rolls, [1, 6])])
print(hasattr(np, "in1d"))

# %% [18] 集合运算：交集、并集、差集
a = np.array([1, 2, 3, 4])
b = np.array([3, 4, 5])
print(np.intersect1d(a, b))
print(np.union1d(a, b))
print(np.setdiff1d(a, b))

# %% [19] histogram：成绩落在每个区间的人数
allm = np.array([86, 72, 81, 80, 72, 70, 64, 78, 62, 67, 64, 82, 82, 73, 69])
counts, edges = np.histogram(allm, bins=[60, 70, 80, 90])
print(counts)
print(edges)

# %% [20] 练一练：先想结果，再运行
q = np.array([5, 2, 5, 9, 2])
print(np.sort(q, descending=True))
print(np.unique(q, return_counts=True)[1])
print(np.searchsorted(np.array([3, 6]), q))
