# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 32 集：一个类怎样借用另一个类：继承、查找顺序（MRO）与 super

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 32 集：一个类怎样借用另一个类：
# 继承、查找顺序（MRO）与 super
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 继承：借用已有的代码
# 先写一个“人”：有名字，会自我介绍。
# %% [1]
class Person:
    def __init__(self, name):
        self.name = name

    def introduce(self):
        return f"我叫{self.name}"

    def hello(self):
        return "你好！" + self.introduce()

# 学生也是人。在圆括号里写上 Person，Student 就有了 Person 的一切。
# pass 表示：里面什么都不用加。
# %% [2]
class Student(Person):
    pass

s = Student("小明")
print(s.introduce())

# 子类的实例，也算是父类的实例：学生，也是人。反过来不行：人，不一定是学生。
# %% [3]
print(isinstance(s, Student), isinstance(s, Person))
print(isinstance(Person("小红"), Student))
print(issubclass(Student, Person))

# 第 3 集说过，True 也算整数，原因就在这里：bool 是 int 的子类。
# %% [4]
issubclass(bool, int)

# 重写与 super
# 学生的自我介绍，想多说一句学校。在子类里，写一个同名的方法，就会先找到它，父类的那个就用不到了。
# 这叫“重写”。
# %% [5]
class Student(Person):
    def __init__(self, name, school):
        super().__init__(name)
        self.school = school

    def introduce(self):
        return super().introduce() + f"，在{self.school}上学"

s = Student("小明", "第一小学")
print(s.introduce())

# 还有一个有意思的地方：hello 是父类写的，里面调用了 self.introduce()，
# 可是说出来的，是学生的版本。
# %% [6]
print(s.hello())

# 查找链：MRO
# 找方法的顺序，是固定的一条链，可以直接打印出来。它叫 MRO，方法解析顺序：从左到右，找到就停。
# %% [7]
Student.__mro__

# super 找的是链上的下一个
# 在每个类的 __init__ 里，都打印一句自己的名字，再调用 super()，把事情传下去。
# A 在最上面，不用再传了。
# %% [8]
class A:
    def __init__(self):
        print("A")

class B(A):
    def __init__(self):
        print("B")
        super().__init__()

# C 和 B 写法一样，D 同时继承它们俩。造一个 D，猜一猜：B 的 super()，会找到谁？
# %% [9]
class C(A):
    def __init__(self):
        print("C")
        super().__init__()

class D(B, C):
    def __init__(self):
        print("D")
        super().__init__()

d = D()

# 同一个 B，单独造一个 B 的实例，它的 super() 就找到 A，因为这时候的链，是
# B、A。链由“实例是什么类型”决定，不是由代码写在哪里决定。
# %% [10]
b = B()
print([c.__name__ for c in B.__mro__])
print([c.__name__ for c in D.__mro__])

# 继承，还是组合
# 那汽车和发动机呢？汽车不是一个发动机，而是有一个发动机。这时候，把发动机作为汽车的一个属性，
# 叫“组合”。
# %% [11]
class Engine:
    def start(self):
        return "发动机启动"

class Car:
    def __init__(self):
        self.engine = Engine()

    def drive(self):
        return self.engine.start() + "，出发"

print(Car().drive())

# 深入一层：链是怎么排的
# 如果规则互相打架呢？圆括号里先写 A，再写 B，规则二要求 A 在前；可是 B 是 A 的子类，
# 规则一要求 B 在前。
# %% [12]
# class E(A, B):
#     pass

# 四个常见坑
# 坑一：子类写了 __init__，忘了调用 super().__init__()。
# 父类的那些属性，就没有贴上；错误要等到用的时候，才冒出来。
# %% [13]
class Teacher(Person):
    def __init__(self, subject):
        self.subject = subject

# Teacher("数学").introduce()

# 坑四：用 type(x) == Person 来判断类型。学生也是人，可是这样写，学生就不算了。
# 要用 isinstance，它会沿着链去看。
# %% [14]
print(type(s) == Person)
print(isinstance(s, Person))

# 练一练
# 只要写一遍，放在父类里。它调用 self.area()，可是父类自己并没有 area：
# 留给子类去填。
# %% [15]
import math

class Shape:
    def __init__(self, name):
        self.name = name

    def describe(self):
        print(f"{self.name}，面积 {self.area():.4g}")

# 两个子类，各写各的 area。实例是正方形，就用正方形的算法；是圆，就用圆的。
# %% [16]
class Square(Shape):
    def __init__(self, a):
        super().__init__("正方形")
        self.a = a

    def area(self):
        return self.a ** 2

class Circle(Shape):
    def __init__(self, r):
        super().__init__("圆")
        self.r = r

    def area(self):
        return math.pi * self.r ** 2

for s in [Square(3), Circle(1)]:
    s.describe()
