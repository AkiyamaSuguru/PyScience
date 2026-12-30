# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 35 集：点号背后发生了什么：property、描述器与 __slots__

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 35 集：点号背后发生了什么：
# property、描述器与 __slots__
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# property：当场检查
# 先看问题。成绩写成 120，没有任何提示，后面算平均分，就全错了，而且很难找到是哪里写错的。
# %% [1]
class Student:
    def __init__(self, score):
        self.score = score

s = Student(85)
s.score = 120
s.score

# 来写。第一个方法叫 score，上面加 @property：读 s.score 的时候，运行它；
# 第二个也叫 score，上面写 @score.setter：赋值的时候，运行它。
# %% [2]
class Student:
    def __init__(self, score):
        self.score = score

    @property
    def score(self):
        return self._score

    @score.setter
    def score(self, value):
        if not 0 <= value <= 100:
            raise ValueError("成绩要在 0 到 100 之间")
        self._score = value

s = Student(85)
print(s.score)

# 试一下 120：当场报错，而且说得清清楚楚。连造对象的时候也会检查，因为 __init__
# 里的赋值，走的是同一条路。
# %% [3]
# s.score = 120

# 还可以做“算出来的属性”。矩形的面积，不用存，每次读的时候现算。只写读的部分，不写
# setter，它就是只读的。
# %% [4]
class Rect:
    def __init__(self, w, h):
        self.w = w
        self.h = h

    @property
    def area(self):
        return self.w * self.h

r = Rect(3, 4)
r.w = 10
r.area

# 类方法与静态方法
# 平常的方法，第一个参数是实例。有时候，想要的是“另一种造法”：比如，从一行文字造出学生。这时用
# @classmethod，类方法，它的第一个参数，是类自己，习惯上叫 cls。
# %% [5]
class Student:
    def __init__(self, name, score):
        self.name = name
        self.score = score

    @classmethod
    def from_line(cls, line):
        name, score = line.split(",")
        return cls(name, int(score))

    @staticmethod
    def is_valid(score):
        return 0 <= score <= 100

s = Student.from_line("小明,85")
print(s.name, s.score, Student.is_valid(120))

# 描述器：一套检查，到处用
# 描述器是一个类，有三个特殊方法。__set_name__：类造好的时候，Python
# 告诉它“你叫什么名字”；__get__：有人读，就运行它；__set__：有人赋值，就运行它。
# %% [6]
class Positive:
    def __set_name__(self, owner, name):
        self.key = "_" + name

    def __get__(self, obj, owner):
        return getattr(obj, self.key)

    def __set__(self, obj, value):
        if value <= 0:
            raise ValueError("必须大于 0")
        setattr(obj, self.key, value)

# 先把这两个函数，单独试一下：getattr(x, 名字)，和点号一样，只是名字写成字符串；
# setattr，就是赋值；还有 hasattr，问有没有这个属性。
# %% [7]
r2 = Rect(3, 4)
print(getattr(r2, "w"))
setattr(r2, "w", 30)
print(r2.w)
print(hasattr(r2, "w"), hasattr(r2, "color"))

# 回到描述器。用起来，每个属性只要一行。宽和高，都有了检查；别的类想用，也是一行。
# %% [8]
class Box:
    w = Positive()
    h = Positive()

    def __init__(self, w, h):
        self.w = w
        self.h = h

b = Box(3, 4)
# b.h = -1

# 深入一层：点号的完整顺序
# __getattr__，是最后的后备：前面都找不到，才会叫它。参数是要找的名字，一个字符串。
# %% [9]
class Any:
    x = 1

    def __getattr__(self, name):
        return f"没有 {name} 这个属性"

a = Any()
print(a.x)
print(a.color)

# 现在来揭开最后一个谜：self 是谁传进去的？从类里拿，是一个普通的函数；从实例拿，
# 变成了“绑定方法”。
# %% [10]
print(Rect.__init__)
print(r.__init__)

# 函数也是描述器！它有 __get__。从实例上取的时候，__get__ 把实例和函数，绑在一起，
# 做成一个新的对象，以后调用它，就自动把实例放在第一个。亲手做一遍，结果一样。
# %% [11]
def area2(self):
    return self.w * self.h * 2

m = area2.__get__(r)
m()

# __slots__：省内存
# 每个实例，都带着一个装属性的字典，所以可以随时添加新属性，很灵活，但是占地方。
# 如果要造几百万个小对象，可以写上 __slots__。
# %% [12]
class P1:
    def __init__(self, x, y):
        self.x = x
        self.y = y

class P2:
    __slots__ = ("x", "y")
    def __init__(self, x, y):
        self.x = x
        self.y = y

# 意思是：属性只有这几个，位置固定，不要字典了。来量一量。标准库的 tracemalloc，
# 能记录申请了多少内存。各造十万个，看总共用了多少字节。
# %% [13]
import tracemalloc

def memory(cls):
    tracemalloc.start()
    a = [cls(1, 2) for i in range(100_000)]
    size = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    return size

print(memory(P1))
print(memory(P2))

# 代价是：不能再随便加属性。名字写错，也会马上报错，这有时反而是好事。只有对象特别多的时候，
# 才值得用它。
# %% [14]
p = P2(1, 2)
# p.z = 3

# 四个常见坑
# 坑二：把 property 当方法调用，后面加了圆括号。r.area 已经是 40 了，
# 再加括号，就是在调用一个整数。
# %% [15]
# r.area()

# 练一练
# 两个 property：一个带 setter，做检查；一个只有读，每次现算。
# %% [16]
class Temp:
    def __init__(self, c):
        self.celsius = c

    @property
    def celsius(self):
        return self._c

    @celsius.setter
    def celsius(self, value):
        if value < -273.15:
            raise ValueError("低于绝对零度了")
        self._c = value

    @property
    def fahrenheit(self):
        return self._c * 1.8 + 32

t = Temp(25)
print(t.fahrenheit)
