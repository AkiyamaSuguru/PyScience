# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 38 集：类本身也是对象：type 与元类入门

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 38 集：类本身也是对象：type 与元类入门
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 一层一层往上问
# 先造一个学生，问他：你是什么类型？是 Student。再问 Student：你是什么类型？是
# type。再问 type：你呢？还是 type！
# %% [1]
class Student:
    pass

s = Student()
print(type(s))
print(type(Student))
print(type(type))

# 平时用的 int、str、list，也是 type 造的。所以它们和你自己写的类，地位完全一样。
# %% [2]
print(type(int), type(str), type(list))

# 既然是对象，类就能做对象能做的一切：贴别的名字，放进列表，当参数传，从函数里交出来。
# %% [3]
S = Student
kinds = [int, float, S]
print([k.__name__ for k in kinds])
print([k() for k in [int, str, list]])

# class 语句做了什么
# class 语句，看起来像在“声明”什么。其实它是会运行的代码，在里面写 print，
# 马上就会打印。
# %% [4]
print("开始")

class Cat:
    print("类体正在运行")
    legs = 4
    print("legs 现在是", legs)

print("结束")

# 那我们能不能跳过 class，直接调用 type？可以！三个参数：名字，父类的元组，和一个字典。
# %% [5]
def speak(self):
    return f"我有 {self.legs} 条腿"

Dog = type("Dog", (), {"legs": 4, "speak": speak})
print(Dog)
print(Dog().speak())

# __new__ 与 __init__
# 第 31 集说：造对象的时候，先造一个空白的，再由 __init__ 贴上属性。
# 造那个空白对象的，就是 __new__。
# %% [6]
class Show:
    def __new__(cls, x):
        print("__new__：造出对象")
        return super().__new__(cls)

    def __init__(self, x):
        print("__init__：贴上属性")
        self.x = x

s = Show(3)

# 平时几乎不用写 __new__。只有一种情况常见：继承一个不能改的类型，比如字符串。因为不能改，
# 所以内容必须在造的那一刻就定好，等到 __init__，已经晚了。
# %% [7]
class Upper(str):
    def __new__(cls, text):
        return super().__new__(cls, text.upper())

name = Upper("python")
print(name, len(name))

# 深入一层：元类
# 深入一层：既然类是 type 造的，那能不能写一个自己的 type，在造类的时候，做点别的事？
# 可以。继承 type，就得到一个“元类”：造类的类。
# %% [8]
class Meta(type):
    def __new__(mcs, name, bases, ns):
        print("正在造类：", name)
        return super().__new__(mcs, name, bases, ns)

class Animal(metaclass=Meta):
    pass

class Bird(Animal):
    pass

# 上一集的抽象基类，背后就有一个元类，叫 ABCMeta：造类的时候，它把还没写的抽象方法，
# 都记了下来。
# %% [9]
from abc import ABC

print(type(ABC))

# 更简单的替代：__init_subclass__
# 最常见的需求是：有人写了子类，我想自动知道。比如，自动登记所有的导出格式。不用元类，写一个
# __init_subclass__ 就行：每次有人继承，它就自动运行。
# %% [10]
class Exporter:
    registry = {}

    def __init_subclass__(cls):
        super().__init_subclass__()
        Exporter.registry[cls.__name__] = cls

class Csv(Exporter):
    pass

class Text(Exporter):
    pass

print(Exporter.registry)

# 四个常见坑
# 坑一：__new__ 忘了 return。它没有交出对象，__init__ 就不会运行，
# 你拿到的，是一个 None。
# %% [11]
class Lost:
    def __new__(cls):
        super().__new__(cls)

print(Lost())

# 坑三：以为类体里的代码，每次造对象都会运行。只有定义类的时候，运行一次。所以写在类体里的
# random.random()，所有的实例都是同一个数。
# %% [12]
import random

class Dice:
    n = random.randint(1, 6)

print(len({Dice().n for i in range(100)}))

# 练一练
# 两个函数，第一个参数照样叫 self；放进字典，键用特殊方法的名字；交给 type，就造好了。
# %% [13]
def init(self, x, y):
    self.x = x
    self.y = y

def show(self):
    return f"Point({self.x}, {self.y})"

Point = type("Point", (), {"__init__": init, "__repr__": show})
Point(1, 2)
