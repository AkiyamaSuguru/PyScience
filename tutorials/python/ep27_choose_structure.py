# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 27 集：怎样选对数据结构：数据变多时谁会变慢（时间复杂度）

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 27 集：怎样选对数据结构：
# 数据变多时谁会变慢（时间复杂度）
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 实测：数据变多，谁会变慢
# 来实测。四种大小：一千、一万、十万、一百万；每一种，分别在列表和集合里，找最后一个，各找一百次。
# %% [1]
import timeit

print(f"{'个数':>6}{'列表':>10}{'集合':>10}")
for n in [1_000, 10_000, 100_000, 1_000_000]:
    a = timeit.timeit(f"{n - 1} in x", f"x = list(range({n}))", number=100)
    b = timeit.timeit(f"{n - 1} in x", f"x = set(range({n}))", number=100)
    print(f"{n:>9}{a:>12.6f}{b:>12.6f}")

# 两层循环，换成集合
# 一个真实的问题：两个列表，找出共同的元素。最直接的写法：取出第一个列表的每一个，
# 去第二个列表里找。
# %% [2]
a = list(range(0, 10_000))
b = list(range(5_000, 15_000))

common = []
for x in a:
    if x in b:
        common.append(x)
len(common)

# 换成集合：先把 b 变成集合，再判断在不在里面，每次都是 O(1)，一共就是 O(n)。
# %% [3]
code1 = """for x in a:
    x in b"""
code2 = """s = set(b)
for x in a:
    x in s"""
ready = "a = list(range(10_000)); b = list(range(5_000, 15_000))"
print(timeit.timeit(code1, ready, number=1))
print(timeit.timeit(code2, ready, number=1))

# 深入一层：二分查找
# 每次排除一半，这就是 O(log n)。log 在这里的意思是：一个数，要除以 2 多少次，
# 才变成 1。一百万，除以 2，大约 20 次就到 1 了，因为 2 的 20 次方，
# 是一百零四万多。
# %% [4]
print(2 ** 20)
n, steps = 1_000_000, 0
while n > 1:
    n = n // 2
    steps += 1
print(steps)

# 标准库的 bisect，已经写好了。bisect_left 告诉你：这个数该放在第几个位置，
# 才能保持从小到大。30 本来就在，位置是 2；35 不在，应该放在位置 3。
# %% [5]
import bisect

nums = [10, 20, 30, 40]
print(bisect.bisect_left(nums, 30))
print(bisect.bisect_left(nums, 35))
bisect.insort(nums, 35)
print(nums)

# insort 直接插进去，列表仍然是排好的。一个常见的用处，是按分数定等级：三条分数线，
# 把分数分成四段，算出落在第几段，就取第几个等级。
# %% [6]
lines = [60, 80, 90]
names = ["不及格", "及格", "良好", "优秀"]
for s in [55, 60, 85, 99]:
    print(s, names[bisect.bisect_right(lines, s)])

# 对照表
# 时间快了，往往要多用一点空间。同样一百万个整数，集合占的内存，是列表的好几倍。这就是第 19
# 集说的：用空间，换时间。
# %% [7]
import sys

x = list(range(1_000_000))
print(sys.getsizeof(x))
print(sys.getsizeof(set(x)))
