# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 30 集：要一个算一个：生成器

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 30 集：要一个算一个：生成器
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# yield：交出一个，停下来
# 先看一个最小的例子。它看起来像普通的函数，只是把 return 换成了 yield，而且有两个。
# 只要函数里有 yield，它就是一个“生成器函数”。
# %% [1]
def three():
    print("开始")
    yield 1
    print("继续")
    yield 2
    print("结束")

# 调用它，看看会怎样。没有打印“开始”！函数里的代码，一行也没有运行，只是交给我们一个“生成器”。
# %% [2]
g = three()
g

# 它是一个迭代器，所以要用上一集的 next。第一次 next，它从头开始跑，打印“开始”，
# 跑到第一个 yield，交出 1，然后就停在那里。
# %% [3]
next(g)

# 再来一次。它不是从头开始，而是从刚才停下的地方，接着往下走，打印“继续”，交出 2，又停下了。
# %% [4]
next(g)

# 第三次，打印“结束”，函数走到头了，没有东西可以交，就抛出 StopIteration，正好是
# for 循环认识的信号。
# %% [5]
# next(g)

# 因为它懂得 for 的那一套，所以可以直接放进 for 里，next 和结束，都由 for
# 来管。
# %% [6]
for x in three():
    print(x)

# 没有尽头的数列
# 现在来写开头说的数列，斐波那契数：每一个，等于前两个的和。while True，
# 是一个没有尽头的循环，可是没关系：每次走到 yield，它就停下来等你。
# %% [7]
def fib():
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b

g = fib()
print(next(g), next(g), next(g), next(g))

# 要前十个，用 itertools 里的 islice：从头取 10 个，就停下。islice
# 就是“对迭代器做切片”的意思。
# %% [8]
from itertools import islice

list(islice(fib(), 10))

# 或者，自己在循环里加一个条件：超过 100，就 break。要多少，由用的人决定，
# 写数列的人不用管。
# %% [9]
for n in fib():
    if n > 100:
        break
    print(n, end=" ")

# 省多少内存
# 一百万个平方数，用列表推导式，马上全部造出来；换成圆括号，就是上上集见过的生成器表达式，
# 一个也没有造。
# %% [10]
import sys

a = [n * n for n in range(1_000_000)]
b = (n * n for n in range(1_000_000))
print(sys.getsizeof(a))
print(sys.getsizeof(b))

# 接成流水线
# 生成器最漂亮的用法，是一个接一个，像一条流水线。这里有几行原始数据，有空行，有不合格的。
# 三个小步骤：去掉空行，拆开，只留下及格的。
# %% [11]
lines = ["小明,85", "", "小红,92", "小刚,42", "", "小丽,78"]

def not_empty(rows):
    for r in rows:
        if r:
            yield r

def parse(rows):
    for r in rows:
        name, s = r.split(",")
        yield name, int(s)

# 把它们接起来：前一个的结果，交给后一个；最后一步，用生成器表达式。到这里，
# 其实一行数据也没有处理！
# %% [12]
step1 = not_empty(lines)
step2 = parse(step1)
step3 = (name for name, s in step2 if s >= 60)
print(step3)

# 直到有人开始要。list 向第三步要一个，第三步向第二步要，第二步向第一步要，一行数据，
# 就这样从头流到尾，然后才轮到下一行。
# %% [13]
print(list(step3))

# yield from 与 itertools
# 想把另一堆东西，一个个转交出去，不用自己写循环，用 yield from。它特别适合递归：第
# 16 集的嵌套列表，用它来摊平，几行就够了。
# %% [14]
def flat(items):
    for x in items:
        if isinstance(x, list):
            yield from flat(x)
        else:
            yield x

list(flat([1, [2, [3, 4]], 5]))

# 标准库 itertools，专门收集这类工具。count，从某个数开始，一直数下去；chain，
# 把几个连成一个；product，列出所有的搭配。
# %% [15]
from itertools import chain, count, product

print(list(islice(count(10, 5), 4)))
print(list(chain([1, 2], "ab")))
print(list(product("红蓝", [1, 2])))

# groupby，把相邻的、相同的分在一起。注意是“相邻”：后面又出现的 a，会另外成一组。
# 所以要先排好序，再分组；不想排序，就用第 26 集的 defaultdict。
# %% [16]
from itertools import groupby

for key, group in groupby("aabba"):
    print(key, len(list(group)))

# 深入一层：暂停的时候，名字去哪了
# 深入一层：第 14 集讲过，函数结束以后，局部的名字表就丢掉了。可是生成器停下来的时候，a 和
# b 的值都还在，它们放在哪里？
# %% [17]
g = fib()
for i in range(6):
    next(g)
g.gi_frame.f_locals

# 四个常见坑
# 坑一：和所有迭代器一样，只能走一遍。求第二次和，就是 0。要再来一遍，就重新调用函数，
# 造一个新的。
# %% [18]
g = (n * n for n in range(4))
print(sum(g))
print(sum(g))

# 坑二：没有长度，也不能按位置取。因为它自己也不知道，后面还有多少个。需要这些，就先用 list
# 变成列表。
# %% [19]
# len(fib())

# 坑四：出错的时间，会推迟。调用的时候，什么都没有运行，所以写错了也不报错；等到第一次 next，
# 错误才冒出来，看报错的时候要想到这一点。
# %% [20]
def bad():
    yield 1 / 0

g = bad()
print("到这里都没有报错")
# next(g)

# 练一练
# range 每次走 n 步，切出一段，yield 出去，函数自己会记住走到哪里了。顺便说一句，
# 3.12 起，标准库里已经有了现成的，叫 itertools.batched，每次交出一个元组。
# %% [21]
def batch(items, n):
    for i in range(0, len(items), n):
        yield items[i:i + n]

for b in batch([1, 2, 3, 4, 5, 6, 7], 3):
    print(b)
