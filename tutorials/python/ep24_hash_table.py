# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 24 集：字典（下）：字典为什么这么快——哈希表

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 24 集：字典（下）：字典为什么这么快——哈希表
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 实测：快多少
# 十万个整数，分别放进列表和字典，找最后一个，各找一千次。dict.fromkeys 用一串键，
# 造一个字典，值都是 None。
# %% [1]
import timeit

in_list = "x = list(range(100_000))"
in_dict = "x = dict.fromkeys(range(100_000))"
print(timeit.timeit("99_999 in x", in_list, number=1000))
print(timeit.timeit("99_999 in x", in_dict, number=1000))

# 再把个数变成十倍，一百万个。列表也慢了十倍，字典却几乎没有变。用第 19 集的话说：
# 列表的查找是 O(n)，字典是 O(1)。
# %% [2]
in_list = "x = list(range(1_000_000))"
in_dict = "x = dict.fromkeys(range(1_000_000))"
print(timeit.timeit("999_999 in x", in_list, number=1000))
print(timeit.timeit("999_999 in x", in_dict, number=1000))

# 哈希表：算出在哪一格
# 字典就是这样做的。第一步，用 hash，把键算成一个整数，这个整数叫“哈希值”。同一个键，
# 每次算出来都一样。
# %% [3]
print(hash("小明") == hash("小明"))
print(hash(42), hash(10))

# 为什么要留空格
# 可以观察到。一个个往里添加，大小变了，就打印出来。放第 6 个的时候，一下子变大了，然后是第
# 11 个、第 22 个。
# %% [4]
import sys

d = {}
old = sys.getsizeof(d)
for i in range(30):
    d[i] = None
    new = sys.getsizeof(d)
    if new != old:
        print(len(d), new)
    old = new

# 这也是字典的代价：用一部分空着的格子，换来查找的速度。同样多的元素，字典比列表占的内存多好几倍。
# %% [5]
nums = list(range(1000))
print(sys.getsizeof(nums))
print(sys.getsizeof(dict.fromkeys(nums)))

# 什么样的对象能当键
# 所以 Python 规定：键的哈希值，在它活着的时候不能变。列表、字典、集合这些能改的，
# 干脆不给算哈希值，叫“不可哈希”。
# %% [6]
# hash([1, 2])

# 还有一条规则：两个对象如果相等，哈希值就必须相等。1 和 1.0 相等，所以哈希值也一样，
# 在字典里就是同一个键。
# %% [7]
print(1 == 1.0, hash(1) == hash(1.0))
print(1 == True, hash(1) == hash(True))

# 三个常见坑
# 坑一：以为字符串的哈希值是固定的。重新启动 Python，再算一次，就变了，而整数的不变。
# 这是故意的：防止有人专门准备一大批会冲突的键，把程序拖慢。
# 终端：
# ```text
# $ python -c "print(hash('小明'), hash(42))"
# -3582275933673280764 42
# $ python -c "print(hash('小明'), hash(42))"
# 2643668710355247284 42
# ```
# 坑二：以为字典没有顺序。很老的教程会这么说，那是 3.7 以前。现在可以放心依靠添加的顺序。
# 不过比较两个字典是否相等的时候，不看顺序。
# %% [8]
print({"a": 1, "b": 2} == {"b": 2, "a": 1})

# 坑三：依赖内部的细节。比如 hash(-1) 等于 -2，这是 CPython 里 -1
# 有特殊用途造成的；知道就好，程序不能靠它。
# %% [9]
hash(-1), hash(-2)
