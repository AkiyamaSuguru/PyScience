# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 29 集：for 循环背后发生了什么：可迭代对象与迭代器

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 29 集：for 循环背后发生了什么：
# 可迭代对象与迭代器
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 手动走一遍
# for 循环写起来只有一行，其实它在背后，反复做同一件事：要下一个，要下一个，再要下一个。
# 我们来手动做一遍。
# %% [1]
scores = [85, 92, 78]
for s in scores:
    print(s)

# 第一步，iter，向列表要一个“迭代器”。可以把它想成一个书签：它自己不装数据，
# 只记着“现在走到哪里了”。
# %% [2]
it = iter(scores)
it

# 第二步，next，要下一个。第一次，得到 85；再要一次，92；再要一次，78。每要一次，
# 书签就往前走一步。
# %% [3]
print(next(it))
print(next(it))
print(next(it))

# 再要一次呢？没有了，它就抛出一个 StopIteration，意思是“停止迭代”。这不是出错，
# 而是一个信号：取完了。
# %% [4]
# next(it)

# 可迭代对象，和迭代器
# 看代码：从同一个列表，拿两个迭代器，a 走了两步，b 才走一步，互不影响。
# %% [5]
a = iter(scores)
b = iter(scores)
print(next(a), next(a))
print(next(b))

# 但是迭代器自己，只能走一遍。走完了，就停在末尾，不会自己回到开头。对迭代器再用 iter，
# 拿到的还是它自己。
# %% [6]
it = iter(scores)
print(list(it))
print(list(it))
print(iter(it) is it)

# 常用工具：编号与配对
# enumerate，加编号，第 9 集用过。zip，把两个列表，像拉链一样，按位置配成一对一对。
# %% [7]
names = ["小明", "小红", "小刚"]
for name, s in zip(names, scores):
    print(name, s)

# 配好的一对，是一个元组，正好可以解包。直接交给 dict，就是一个字典：上一集用推导式写的，
# 这里更短。
# %% [8]
dict(zip(names, scores))

# 要注意的是：两边长度不一样，zip 不会报错，走到短的那个取完，就停下，多出来的悄悄丢掉。加上
# strict=True，长度不一样就会报错。
# %% [9]
print(list(zip([1, 2, 3], [10, 20])))

# %% [10]
# list(zip([1, 2, 3], [10, 20], strict=True))

# 常用工具：加工、筛选、判断
# map，把一个函数，用在每一个元素上。第一个参数是函数，第二个是要加工的东西。比如把一串文字，
# 都变成整数。
# %% [11]
m = map(int, ["85", "92", "78"])
print(m)
print(list(m))

# filter，只留下让函数交出真的那些。这两个，用推导式也能写，而且常常更清楚，所以看得懂就行，
# 自己写的时候，优先用推导式。
# %% [12]
print(list(filter(lambda s: s >= 80, scores)))
print([s for s in scores if s >= 80])

# any 和 all，回答是或者不是。any：只要有一个是真的；all：必须全部是真的。
# %% [13]
print(any(s >= 90 for s in scores))
print(all(s >= 60 for s in scores))

# reversed，倒着一个个交给你；sorted，排好再给。原来的列表，都没有变。
# %% [14]
for s in reversed(scores):
    print(s, end=" ")
print()
print(sorted(scores), scores)

# 深入一层：自己写一个 for
# 深入一层：不用 for，只用 while，自己写出同样的效果。先拿到迭代器，然后一直要下一个。
# next 可以有第二个参数：取完的时候，不抛信号，而是交出这个值。
# %% [15]
it = iter(scores)
while True:
    s = next(it, None)
    if s is None:
        break
    print(s)

# 四个常见坑
# 坑一，就是开头的问题：map 交出的是迭代器，第一次求和，已经走到末尾了；第二次再求，
# 什么也取不到，和就是 0。要用好几次，就先用 list 存下来。
# %% [16]
m = map(int, ["85", "92"])
print(sum(m))
print(sum(m))

# 坑三：用 in 检查迭代器，也会让它往前走。先问 2 在不在，走到了 2；再问 1 在不在，
# 已经走过去了，得到 False。
# %% [17]
it = iter([1, 2, 3])
print(2 in it)
print(1 in it)
print(list(it))

# 练一练
# zip 配成对，sorted 按第二个排，enumerate 加名次，从 1 开始，最后用
# all 判断。
# %% [18]
names = ["小明", "小红", "小刚"]
scores = [85, 92, 58]
pairs = sorted(zip(names, scores, strict=True), key=lambda p: -p[1])
for i, (name, s) in enumerate(pairs, start=1):
    print(i, name, s)
print(all(s >= 60 for s in scores))
