# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 37 集：把“该有哪些方法”写成约定：抽象基类与 Protocol

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 37 集：把“该有哪些方法”写成约定：
# 抽象基类与 Protocol
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 鸭子类型：好处和风险
# 先看鸭子类型。这个函数，把所有图形的面积加起来，它不问是什么类型，只要有 area 方法。
# %% [1]
class Square:
    def __init__(self, a):
        self.a = a

    def area(self):
        return self.a ** 2

def total(shapes):
    return sum(s.area() for s in shapes)

total([Square(2), Square(3)])

# 好处很明显：谁写的图形都能用，不用事先商量，不用继承谁。风险也很明显：少写了方法，只有真的用到，
# 才会发现。
# %% [2]
class Circle:
    def __init__(self, r):
        self.r = r

c = Circle(1)
print("造好了，没有报错")
# total([Square(2), c])

# 抽象基类：靠继承来约定
# 第一种办法：写一个“抽象基类”。抽象的意思是：它自己不完整，只说“应该有什么”，
# 不能直接拿来造对象。继承 ABC，在必须写的方法上面，加 @abstractmethod。
# %% [3]
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self):
        """算出面积。"""

    def describe(self):
        print(f"面积是 {self.area():.2f}")

# 现在，忘了写 area 会怎样？造对象的那一刻，就报错了！而且说得很清楚：缺了 area
# 这个方法。
# %% [4]
class Circle(Shape):
    def __init__(self, r):
        self.r = r

# Circle(1)

# 补上以后，一切正常，describe 也跟着能用了。
# %% [5]
import math

class Circle(Shape):
    def __init__(self, r):
        self.r = r

    def area(self):
        return math.pi * self.r ** 2

Circle(1).describe()

# Protocol：方法对得上就行
# 抽象基类有一个要求：必须继承它。可是，如果图形是别人写的，你改不了他的代码呢？第二种办法，
# Protocol，协议：只写清楚要有什么方法，不要求继承。
# %% [6]
from typing import Protocol, runtime_checkable

@runtime_checkable
class HasArea(Protocol):
    def area(self) -> float: ...

print(isinstance(Square(2), HasArea))
print(isinstance(3, HasArea))

# 它最主要的用处，是写在类型提示里：“给我一堆有 area 的东西”。上一集说过，
# 运行的时候不检查，但是编辑器和检查工具会看，写错了，它们会提醒你。
# %% [7]
def total(shapes: list[HasArea]) -> float:
    return sum(s.area() for s in shapes)

total([Square(2), Circle(1)])

# 标准库里现成的约定
# 很多约定，标准库已经写好了，在 collections.abc 里。先问几个熟悉的类型。元组，
# 是不是序列？字典，是不是映射？列表，能不能当键？
# %% [8]
from collections.abc import Hashable, Iterable, Mapping, Sequence

print(isinstance((1, 2), Sequence))
print(isinstance({}, Mapping), isinstance(frozendict(), Mapping))
print(isinstance([], Hashable))
print(isinstance(range(3), Iterable))

# 它们还有一个很实用的好处：继承 Sequence，只要写 __len__ 和
# __getitem__ 两个，index、count、in、倒着循环，它全部送给你。
# %% [9]
class Classroom(Sequence):
    def __init__(self, names):
        self._names = list(names)

    def __len__(self):
        return len(self._names)

    def __getitem__(self, i):
        return self._names[i]

room = Classroom(["小明", "小红", "小明"])
print(room.index("小红"), room.count("小明"))
print(list(reversed(room)))

# 深入一层：两种想法
# isinstance 检查 Iterable 的时候，看的是什么？看类里有没有
# __iter__。第 34 集那种只写了 __getitem__ 的教室，for 能用，
# 可是这里会说 False。
# %% [10]
class Old:
    def __getitem__(self, i):
        return [10, 20][i]

print(list(Old()))
print(isinstance(Old(), Iterable))

# 四个常见坑
# 坑一：以为 isinstance 会检查得很细。它只看有没有这个名字的方法，参数对不对，
# 交出来的是不是数，它都不管。
# %% [11]
class Odd:
    def area(self, a, b, c):
        return "不是数字"

isinstance(Odd(), HasArea)

# 坑二：没有加 @runtime_checkable，就拿协议去做 isinstance，会报错。
# 因为协议本来是给检查工具看的，要在运行时用，得先说一声。
# %% [12]
class HasName(Protocol):
    def name(self) -> str: ...

# isinstance(3, HasName)

# 坑三：写了 @abstractmethod，却忘了继承 ABC。这时候，什么检查都不会发生。
# %% [13]
class Fake:
    @abstractmethod
    def area(self):
        pass

print(Fake())

# 练一练
# 公共的部分，export，写在父类里；不同的部分，convert，留给子类。这样，
# 以后加第三种格式，只要写几行。
# %% [14]
class Exporter(ABC):
    @abstractmethod
    def convert(self, items):
        """把列表变成一段文字。"""

    def export(self, items):
        print("结果：" + self.convert(items))

class CommaExporter(Exporter):
    def convert(self, items):
        return ",".join(items)

class LineExporter(Exporter):
    def convert(self, items):
        return "\n".join(items)

CommaExporter().export(["a", "b"])
LineExporter().export(["a", "b"])
