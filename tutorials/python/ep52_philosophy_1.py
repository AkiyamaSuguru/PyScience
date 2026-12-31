# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 52 集：回望设计哲学（上）：方便从哪里来，坑从哪里来

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 52 集：回望设计哲学（上）：方便从哪里来，
# 坑从哪里来
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 理念一：统一，但占内存
# 看，一个数字，一个函数，一个类，一个模块，都能放进同一个列表，都能问它是什么类型。
# %% [1]
import math

for x in [42, len, int, math]:
    print(type(x))

# 代价呢？一个整数，本来 8 个字节就能放下；可是作为对象，它还要记着自己的类型，和引用计数，
# 一共要 28 个字节。
# %% [2]
import sys

print(sys.getsizeof(5))

# 数量一多，就很明显了。一百万个整数，放进列表：列表自己，是一百万个箭头，每个 8 字节，一共
# 8 兆；那些整数对象，还要 28 兆。加起来，36 兆。
# %% [3]
nums = list(range(1_000_000))
print(sys.getsizeof(nums) / 1_000_000)
print(sum(sys.getsizeof(n) for n in nums) / 1_000_000)

# 如果只是一排数字，紧挨着存，需要多少？标准库的 array，就是这样存的，不用每个数都做成对象，
# "q" 表示每个数用 8 字节。只要 8 兆。
# %% [4]
from array import array

print(sys.getsizeof(array("q", nums)) / 1_000_000)

# 理念二：省事，但会共用
# 系列里最有名的几个坑，其实是同一个坑。第一个，第 2 集的：b = a，以为复制了一份。
# %% [5]
a = [1, 2]
b = a
b.append(3)
a

# 第二个，第 14 集的：默认值写成空列表。默认值只造一次，每次调用，用的是同一个。
# %% [6]
def add(x, box=[]):
    box.append(x)
    return box

print(add(1), add(2))

# 第三个，第 21 集的：用乘号，造一个表格。三行，是同一行的三个箭头。
# %% [7]
grid = [[0] * 2] * 3
grid[0][0] = 1
grid

# 第四个，第 22 集的：浅拷贝。外层是新的，里层还是共用的。
# %% [8]
a = [[1], [2]]
b = a.copy()
b[0].append(9)
a

# 理念四：灵活，但晚报错
# 代价是：错误，可能要到运行的时候才知道，更糟的是，有时候根本不报错，只是悄悄给出一个奇怪的结果。
# %% [9]
def double(x):
    return x * 2

print(double(5))
print(double([1, 2]))
print(double("5"))
