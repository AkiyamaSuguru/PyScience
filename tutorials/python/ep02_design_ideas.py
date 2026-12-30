# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 2 集：设计哲学初见：Python 背后的四个基本想法

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
演示报错的格写成了注释，想看报错就把它复制进笔记本运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 2 集：设计哲学初见——Python 背后的四个基本想法
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python 3.15.3。id 打印的编号在每台电脑上都不同。
# 先看一个奇怪的现象
# 方括号里放几个值，就是一个列表。
# %% [1]
a = [1, 2, 3]
a

# append 是列表的方法（属于某个值的函数）：往末尾加一个值。
# %% [2]
a.append(4)
a

# 数字：改了 y，x 不变。
# %% [3]
x = 1
y = x
y = y + 1

# %% [4]
print(x)
print(y)

# 列表：最后一步只动了 b，a 却也变了。
# %% [5]
a = [1, 2, 3]
b = a
b.append(4)

# %% [6]
print(a)
print(b)

# 理念一：每个值都是一个对象
# 对象是内存里的一个东西，有身份、类型和值。数字、字符串、列表、函数、模块、类型都是对象。
# %% [7]
type(3)

# %% [8]
type("hi")

# %% [9]
type([1, 2, 3])

# print 后面没有圆括号：不是运行它，而是把这个函数本身交给 type。
# %% [10]
type(print)

# %% [11]
import sys
type(sys)

# %% [12]
type(int)

# 函数也能再起一个名字。
# %% [13]
show = print
show("hi")

# 理念二：名字是贴在对象上的标签
# b = a 没有复制列表，只是给同一个列表贴上第二张标签。
# %% [14]
a = [1, 2, 3]
b = a

# id 告诉你对象的身份编号。两个数一样，说明是同一个对象。
# %% [15]
print(id(a))
print(id(b))

# %% [16]
a is b

# 内容一样，但不是同一个对象。
# %% [17]
c = [1, 2, 3]
a is c

# 理念三：有的对象能改，有的不能改
# 列表能改：加了一个值，身份不变，还是原来的对象。
# %% [18]
print(id(b))
b.append(4)
print(id(b))

# %% [19]
a

# 整数不能改：y + 1 得到另一个对象，标签 y 挪过去，所以身份变了。
# %% [20]
y = 1
print(id(y))
y = y + 1
print(id(y))

# 理念四：看能做什么，不看是什么类型
# len 只问对象“你有多长”，答得上来就能量。
# %% [21]
len("abc")

# %% [22]
len([1, 2])

# 加号具体做什么，由两边的对象决定。
# %% [23]
"ab" + "cd"

# %% [24]
[1, 2] + [3]

# 整数没有长度，下面这一格会报错（TypeError），这是本集要演示的错误。
# %% [25]
# len(3)

# 深入一层：换标签，还是改对象
# b = b + [4] 造出一个新列表，再把标签 b 挪过去，a 不受影响。
# %% [26]
a = [1, 2, 3]
b = a
b = b + [4]

# %% [27]
print(a)
print(b)

# 列表里装的是指向对象的箭头：q 的两个位置指着同一个小列表。
# %% [28]
p = [1, 2]
q = [p, p]
q

# %% [29]
p.append(3)
q

# 深入一层：len 怎样问对象
# 前后各有两条下划线的方法叫特殊方法，len 靠它得到长度。
# %% [30]
"abc".__len__()

# %% [31]
[1, 2].__len__()

# 《Python 之禅》里的三句话
# %% [32]
import this

# 同一个模块只在第一次 import 时运行，再 import 一次什么也不显示。
# %% [33]
import this

# Readability counts：好名字一看就懂。
# %% [34]
a = 7 * 24
hours_per_week = 7 * 24

# In the face of ambiguity, refuse the temptation to guess：遇到有歧义的情况，不要去猜。
# Python 不猜你要 7 还是 34，下面这一格会报错（TypeError）。
# %% [35]
# 3 + "4"

# 常见坑一：b = a 不会复制
# 想要两份互不影响的列表，用 copy。
# %% [36]
a = [1, 2, 3]
b = a.copy()
b.append(4)

# %% [37]
print(a)
print(b)

# 常见坑二：改原来的对象，还是给一个新的
# 字符串不能改，upper 给出一个新的字符串，s 本身不变。
# %% [38]
s = "hello"
s.upper()

# %% [39]
s

# %% [40]
s = s.upper()
s

# append 直接改原来的列表，给出的是 None（表示“没有”的值）。
# %% [41]
a = [1, 2, 3]
r = a.append(4)

# %% [42]
print(r)
print(a)

