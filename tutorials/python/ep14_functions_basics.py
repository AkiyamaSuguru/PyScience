# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 14 集：函数（上）：把一段代码打包——定义、参数与返回值

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 14 集：函数（上）：
# 把一段代码打包——定义、参数与返回值
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 第一个函数
# 第 5 集见过 def，这里正式讲。写一个求平均分的函数，def 后面是名字；括号里是参数，
# 表示“用的时候再给我”；冒号后面缩进的，是函数要做的事；return 把结果交出来。
# %% [1]
def average(scores):
    """返回一组成绩的平均分。"""
    return sum(scores) / len(scores)

# 运行这一格，什么也没有输出。因为 def 只是造出一个函数，里面的代码还没有运行。真正运行，
# 要写名字加括号，这叫“调用”。
# %% [2]
average([85, 92, 78])

# 函数第一行的那个字符串，是写给人看的说明，help 会把它显示出来。好的说明，
# 要写清楚做什么、给什么、返回什么。
# %% [3]
help(average)

# return 有两个作用：一是交出结果，二是马上结束函数，后面的代码不再运行。这个函数，
# 如果列表是空的，就提前返回 None，不会出现除以 0。
# %% [4]
def average(scores):
    if len(scores) == 0:
        return None
    return sum(scores) / len(scores)

print(average([]))
print(average([60, 90]))

# 不写 return 会怎样？函数运行到最后，自动返回 None。这里 print
# 只是把结果显示在屏幕上，并没有交出来，所以 x 得到的是 None。
# %% [5]
def double(n):
    print(n * 2)

x = double(5)
print(x)

# 想返回几个值，就用逗号隔开，其实是返回一个元组，接的时候，用第 4 集的多重赋值拆开。
# %% [6]
def low_high(scores):
    return min(scores), max(scores)

print(low_high([85, 92, 78]))
low, high = low_high([85, 92, 78])
print(low, high)

# 传参数的三种方式
# 看一个有三个参数的函数。最普通的，是按位置传：第一个给 name，第二个给 score，
# 第三个给 full。
# %% [7]
def show(name, score, full):
    print(f"{name}：{score} / {full}")

show("小明", 85, 100)

# 如果少给了一个，会报 TypeError，而且说得很清楚：少了一个必须给的参数，名字叫
# full。
# %% [8]
# show("小明", 85)

# 参数一多，就容易记错顺序。所以可以写明名字：参数名，等号，值，这叫“关键字参数”。写了名字，
# 顺序就不重要了，别人读代码，也一眼就懂。
# %% [9]
show(score=85, full=100, name="小明")
show("小明", full=100, score=85)

# 大多数时候，满分都是 100，那就在定义的时候写一个默认值。调用时不给，就用 100；给了，
# 就用给的。
# %% [10]
def show(name, score, full=100):
    print(f"{name}：{score} / {full}")

show("小明", 85)
show("小红", 45, full=50)

# 有默认值的参数，必须放在后面。反过来写，Python 就不知道第一个值该给谁，直接报语法错误。
# %% [11]
# def show(full=100, name):
#     print(name)

# 现在你能看懂很多以前见过的写法了。print 也有默认参数：sep 是几样东西之间用什么隔开，
# 默认是空格；end 是最后加什么，默认是换行。
# %% [12]
print(2026, 12, 30, sep="-")
print("不换行", end="。")
print("接着写")

# 收集任意多个参数
# print 可以放任意多个东西，自己的函数怎么做到？在参数前面加一个星号，
# 它就会把多余的位置参数，收集成一个元组。
# %% [13]
def total(*args):
    print(args)
    return sum(args)

total(1, 2, 3)

# 两个星号，收集的是写了名字的参数，放进一个字典。字典第 4 集见过：名字对应值。细讲在第 23
# 集。
# %% [14]
def profile(**kwargs):
    print(kwargs)

profile(name="小明", score=85)

# 反过来，调用的时候也能用星号，把一个列表拆开，当成一个个参数传进去；两个星号，拆开一个字典。
# %% [15]
values = ["小明", 85]
show(*values)

options = {"name": "小红", "score": 45, "full": 50}
show(**options)

# 还有两个少见的符号，看文档时会遇到。单独一个斜杠，它前面的参数只能按位置传；单独一个星号，
# 它后面的参数必须写名字。
# %% [16]
def area(width, height, /, *, unit):
    print(width * height, unit)

area(3, 4, unit="平方米")

# 为什么要限制？只能按位置，以后改参数的名字，不会影响别人；必须写名字，是怕别人看不懂。比如
# divmod 的说明里就有这个斜杠。
# %% [17]
help(divmod)

# 深入一层：调用函数时发生了什么
# 看这个例子。外面的 data，和函数里的 items，是同一个列表的两个标签。
# %% [18]
def add_one(items):
    items.append(1)

data = [5]
add_one(data)
data

# 想亲眼看看那张局部名字表，可以在函数里调用 locals，它把当时的局部名字，和它们对应的对象，
# 都列出来。
# %% [19]
def average(scores):
    total = sum(scores)
    print(locals())
    return total / len(scores)

average([60, 90])

# 默认值又存在哪里？def 运行的那一刻，默认值就算好了，只算一次，存在函数对象的
# __defaults__ 属性里。
# %% [20]
def show(name, score, full=100):
    pass

show.__defaults__

# 三个常见坑
# 坑一，也是最有名的：默认值写成空列表。本来想：不给列表，就用一个新的空列表。第一次调用，
# 得到一个 1，没问题；第二次，竟然变成了两个 1！
# %% [21]
def add(item, box=[]):
    box.append(item)
    return box

print(add(1))
print(add(1))

# 因为那个空列表只造了一次，存在 __defaults__ 里，每次调用用的都是同一个。看，
# 它里面已经有两个 1 了。
# %% [22]
add.__defaults__

# 正确的写法：默认值写 None，在函数里面判断，如果是 None，再新造一个列表。这样每次调用，
# 都是新的。
# %% [23]
def add(item, box=None):
    if box is None:
        box = []
    box.append(item)
    return box

print(add(1))
print(add(1))

# 坑二：忘了写 return。明明算对了，外面却得到 None。看到 None 出来捣乱，
# 先检查函数有没有 return。
# %% [24]
def average(scores):
    result = sum(scores) / len(scores)

# average([60, 90]) + 5

# 坑三：把函数名当成调用。少写一对括号，不会报错，但得到的是函数本身，不是结果。
# %% [25]
average

# 练一练
# 一种写法是这样。两条分数线，写成有默认值的参数；一旦 return，函数就结束了，所以不需要
# elif。调用时想改分数线，就写明名字。
# %% [26]
def level(score, good=90, passed=60):
    """把分数变成等级。"""
    if score >= good:
        return "优秀"
    if score >= passed:
        return "及格"
    return "不及格"

print(level(85), level(85, good=80))
