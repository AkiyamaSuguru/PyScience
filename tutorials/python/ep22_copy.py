# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 22 集：复制的三种程度：赋值、浅拷贝与深拷贝

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 22 集：复制的三种程度：赋值、浅拷贝与深拷贝
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 第一种：赋值，没有复制
# 先准备一张分类的购物清单：外面是一个列表，里面有两个小列表，一个是吃的，一个是用的。
# %% [1]
a = [["牛奶", "鸡蛋"], ["毛巾"]]
len(a)

# 写 b = a，第 2 集就讲过：没有造出新的列表，只是给同一个列表，又贴了一个标签。所以从
# b 改，a 看到的也变了。
# %% [2]
b = a
b.append(["笔"])
print(a)
print(a is b)

# 第二种：浅拷贝，复制一层
# 想要两份互不影响，就要真的复制。列表的 copy 方法，造一个新的外层列表。在新的外层添加，
# 原来的不受影响。
# %% [3]
a = [["牛奶", "鸡蛋"], ["毛巾"]]
b = a.copy()
b.append(["笔"])
print(a)
print(b)

# 看起来没问题了。可是，改里面的小列表试试：给 b 的第一类加上面包，a 里竟然也有了面包！
# %% [4]
b[0].append("面包")
print(a)
print(b)

# 用 is 一层一层检查：外层，是两个不同的对象；里面的小列表，是同一个。
# %% [5]
print(a is b)
print(a[0] is b[0])

# 浅拷贝有好几种写法，结果一样：copy 方法，取全部的切片，用 list 再造一个，还有标准库
# copy 模块里的 copy 函数，它对各种对象都能用。
# %% [6]
import copy

for c in [a.copy(), a[:], list(a), copy.copy(a)]:
    print(c == a, c is a, c[0] is a[0])

# 第三种：深拷贝，复制到底
# 想要里里外外都是新的，用 copy 模块的 deepcopy，深拷贝。现在怎么改 b，a
# 都不会变。
# %% [7]
a = [["牛奶", "鸡蛋"], ["毛巾"]]
b = copy.deepcopy(a)
b[0].append("面包")
print(a)
print(a[0] is b[0])

# 放在一起比一比
# 写一个小函数，自己验证。参数 make 是一个函数，负责“怎么得到 b”，第 16 集讲过，
# 函数可以当参数；三种做法，分别传进去；打印出来的，是原来的 a。
# %% [8]
def test(make):
    a = [[1], [2]]
    b = make(a)
    b.append([3])
    b[0].append(9)
    return a

print(test(lambda a: a))
print(test(copy.copy))
print(test(copy.deepcopy))

# 为什么不能改的，不用复制
# 这一点值得多想一下。下面的列表，里面全是整数，浅拷贝以后，两边的格子也指向同样的整数，
# 会不会有问题？
# %% [9]
a = [1, 2, 3]
b = a.copy()
b[0] = 100
print(a, b)

# deepcopy 也知道这个道理。一个全是整数的元组，深拷贝以后，得到的还是原来那一个，
# 因为没有必要造一个一模一样、又不能改的东西。
# %% [10]
t = (1, 2, 3)
print(copy.deepcopy(t) is t)
t = (1, [2, 3])
print(copy.deepcopy(t) is t)

# 深入一层：自己装着自己
# 深入一层：看一个奇怪的列表。把列表自己，添加到它自己里面！打印的时候，Python
# 用三个点表示：这里又是它自己。
# %% [11]
a = [1, 2]
a.append(a)
print(a)
print(a[2] is a)

# deepcopy 的办法是：准备一个小本子，记下“这个对象，已经复制过了，新的在这里”。
# 再遇到同一个，就直接用新的那一个，不再走进去。
# %% [12]
b = copy.deepcopy(a)
print(b)
print(b[2] is b, b is a)

# 验证一下：同一个小列表，放进去两次；深拷贝以后，新的两格，仍然是同一个小列表。
# %% [13]
inner = [0]
a = [inner, inner]
b = copy.deepcopy(a)
print(b[0] is b[1], b[0] is a[0])

# 怎么选
# 为什么不干脆都用深拷贝？因为它慢，还占内存。测一下：一千个小列表，每个装一百个数。深拷贝，
# 慢了很多倍。
# %% [14]
import timeit

ready = """import copy
data = []
for i in range(1000):
    data.append(list(range(100)))"""
print(timeit.timeit("data.copy()", ready, number=10))
print(timeit.timeit("copy.deepcopy(data)", ready, number=10))

# 三个常见坑
# 坑三：给函数传列表，忘了它是共用的。第 14 集讲过，参数只是贴标签。不想让函数改掉你的数据，
# 可以传一份副本进去，或者在函数里面，先复制再改。
# %% [15]
def add_total(scores):
    scores = scores.copy()
    scores.append(sum(scores))
    return scores

mine = [85, 92]
print(add_total(mine), mine)

# 练一练
# 第一个改动，换掉的是 y 自己的格子，x 不变，还是 1；第二个改动，改的是共用的小列表，
# 两边都多了 4。
# %% [16]
x = [1, [2, 3]]
y = x.copy()
y[0] = 10
y[1].append(4)
print(x)
print(y)
