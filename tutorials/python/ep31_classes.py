# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 31 集：自己定义一种数据类型：类与对象

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 31 集：自己定义一种数据类型：类与对象
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 为什么需要类
# 先不用类，用学过的办法，记录一个学生。数据放在字典里，算平均分的函数，写在另一个地方。
# %% [1]
stu = {"name": "小明", "scores": [85, 92, 78]}

def average(stu):
    return sum(stu["scores"]) / len(stu["scores"])

average(stu)

# 写第一个类
# 来写。class 后面是名字，习惯上每个单词的第一个字母大写；下面缩进的，是属于它的函数，
# 这样的函数叫“方法”。
# %% [2]
class Student:
    def __init__(self, name, scores):
        self.name = name
        self.scores = scores

    def average(self):
        return sum(self.scores) / len(self.scores)

# 用起来：像调用函数一样，写类的名字，加圆括号，就造出一个对象。用点号，拿到它的名字，也用点号，
# 让它算平均分。
# %% [3]
s1 = Student("小明", [85, 92, 78])
print(s1.name)
print(s1.average())

# 造出来的这个对象，叫 Student 的一个“实例”。类像一张图纸，
# 实例是按图纸造出来的一座座房子。一张图纸，可以造很多座，各有各的数据。
# %% [4]
s2 = Student("小红", [90, 95, 91])
print(s2.name, s2.average())
print(type(s1))
print(isinstance(s2, Student))

# self 的真相
# 不只是 __init__，每个方法的第一个参数，都是 self。我们来做一个实验：
# 左边是平常的写法；右边，从类里拿出这个函数，亲手把 s1 传进去。
# %% [5]
print(s1.average())
print(Student.average(s1))

# 实例属性与类属性
# 贴在每个对象自己身上的，叫实例属性，像 name，各有各的。如果有一样东西，所有实例都一样，
# 就写在类里面，叫“类属性”。
# %% [6]
class Student:
    school = "第一小学"

    def __init__(self, name, scores):
        self.name = name
        self.scores = scores

    def average(self):
        return sum(self.scores) / len(self.scores)

# 两个学生，都能看到学校。改类里的那一份，大家看到的都变了：因为本来就只有一份。
# %% [7]
s1 = Student("小明", [85, 92, 78])
s2 = Student("小红", [90, 95, 91])
print(s1.school, s2.school)
Student.school = "第二小学"
print(s1.school, s2.school)

# 那如果给 s1.school 赋值呢？赋值不会去改类里的，而是在 s1 自己身上，贴一个新的。
# 从此 s1 用自己的，s2 还是用类里的。
# %% [8]
s1.school = "实验小学"
print(s1.school)
print(s2.school)

# 深入一层：属性放在哪里
# 深入一层：对象的属性，到底存在哪里？打开 __dict__ 看一看：就是一个字典！名字是键，
# 对象是值。
# %% [9]
s1.__dict__

# 类自己也有一个字典，里面放着方法和类属性。有几个名字是 Python 自动加上的，
# 我们只挑出不带双下划线的来看。
# %% [10]
[k for k in Student.__dict__ if not k.startswith("__")]

# 因为属性就在字典里，所以还可以临时加一个。方便，也危险：名字写错了，Python 不会提醒，
# 只会默默多出一个新属性。
# %% [11]
s2.nmae = "小丽"
s2.__dict__

# 最后一个问题：类自己，是什么？它也是一个对象，有编号，有类型，可以贴名字，可以当参数传。理念一，
# 走到了这里：连“类型”本身，也是对象。第 38 集，会走到它的尽头。
# %% [12]
print(type(Student))

# 四个常见坑
# 坑一：方法忘了写 self。报错说：这个函数不接受参数，可是你给了一个。多出来的那一个，
# 就是自动传进去的对象。
# %% [13]
class Cat:
    def speak():
        return "喵"

# Cat().speak()

# 坑二：把列表放在类属性上。所有实例，用的是同一个列表，一个往里加，大家都看到了。和第 14
# 集的默认参数，是同一个道理。
# %% [14]
class Bag:
    items = []

a = Bag()
b = Bag()
a.items.append("书")
print(b.items)

# 正确的写法：在 __init__ 里造，每个实例都有自己的一个。
# %% [15]
class Bag:
    def __init__(self):
        self.items = []

a = Bag()
b = Bag()
a.items.append("书")
print(b.items)

# 坑三：属性和方法同名。实例自己的字典先被找到，方法就被挡住了，再调用，就报错说：浮点数不能调用。
# %% [16]
s2.average = 92.0
# s2.average()

# 练一练
# balance 是余额，不需要从外面传，在 __init__ 里直接设成 0；存钱，加上去；
# 取钱，先判断够不够。
# %% [17]
class Account:
    def __init__(self, owner):
        self.owner = owner
        self.balance = 0

    def deposit(self, money):
        self.balance += money

    def withdraw(self, money):
        if money > self.balance:
            print("余额不足")
        else:
            self.balance -= money

# 试一试：存 100，取 30，再取 500。最后一次不够，没有取成，余额还是 70。
# %% [18]
a = Account("小明")
a.deposit(100)
a.withdraw(30)
a.withdraw(500)
print(a.balance)
