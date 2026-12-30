# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 36 集：少写重复代码：dataclass、枚举与类型提示

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 36 集：少写重复代码：
# dataclass、枚举与类型提示
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# dataclass：十几行变四行
# 手写一个装数据的类，是这样的。名字和成绩，各写了好几遍；想多加一个年龄，三个方法都要改。
# %% [1]
class Student:
    def __init__(self, name, score):
        self.name = name
        self.score = score

    def __repr__(self):
        return f"Student(name={self.name!r}, score={self.score!r})"

    def __eq__(self, other):
        if not isinstance(other, Student):
            return NotImplemented
        return (self.name, self.score) == (other.name, other.score)

# 换成 @dataclass，只要写清楚有哪些属性，每个大概是什么类型，就完了。冒号后面的
# str 和 int，叫类型提示，等一下专门讲。
# %% [2]
from dataclasses import dataclass

@dataclass
class Student:
    name: str
    score: int

s = Student("小明", 85)
print(s)
print(s == Student("小明", 85))

# 它还是一个普通的类，可以照常写自己的方法，比如判断有没有及格。
# %% [3]
@dataclass
class Student:
    name: str
    score: int
    age: int = 18

    def passed(self):
        return self.score >= 60

s = Student("小红", 92)
print(s, s.passed())

# 排序、不能改、默认值
# 想比大小、想排序，就在装饰器后面加 order=True。比的办法，和第 20 集的元组一样：
# 按写的顺序，先比第一个，再比第二个。
# %% [4]
@dataclass(order=True)
class Record:
    score: int
    name: str

items = [Record(92, "小红"), Record(85, "小明"), Record(92, "小刚")]
for r in sorted(items):
    print(r)

# frozen=True，frozen 是“冻住了”的意思：造好以后，就不能改。一改就报错。
# %% [5]
@dataclass(frozen=True)
class Point:
    x: int
    y: int

p = Point(1, 2)
print({p, Point(1, 2), Point(3, 4)})
# p.x = 100

# 还有一个 slots=True，让每个对象更省内存，就是上一集的 __slots__，
# 不用自己写了。
# %% [6]
@dataclass(slots=True)
class Dot:
    x: int
    y: int

print(Dot(1, 2), Dot.__slots__)

# 默认值是列表的时候，要小心。直接写等号加方括号，dataclass 不让你写，马上报错。第
# 14 集和第 31 集的坑：大家共用一个列表，它替你挡住了。
# %% [7]
# @dataclass
# class Cart:
#     items: list = []

# 正确的写法：field，加上 default_factory=list，意思是“每次造对象，
# 都调用一次 list，造一个新的”。
# %% [8]
from dataclasses import field

@dataclass
class Cart:
    items: list = field(default_factory=list)

a = Cart()
b = Cart()
a.items.append("书")
print(a, b)

# 枚举：只有这几种选择
# 用枚举：继承 Enum，把每一种选择，写成一个名字，对应一个值。
# %% [9]
from enum import Enum

class Grade(Enum):
    A = "优"
    B = "良"
    C = "及格"

g = Grade.A
print(g, g.name, g.value)
print(list(Grade))

# 反过来，从值也能找到选项：圆括号里写值，方括号里写名字。每个选项，全程序只有一个，所以可以用
# is 来比。
# %% [10]
print(Grade("优"))
print(Grade["B"])
print(Grade("优") is Grade.A)
print(Grade.A == "优")

# 值是多少不重要的时候，用 auto()，Python 自动从 1 开始编号。没有这个选项，
# 会当场报错，这正是我们想要的。
# %% [11]
from enum import auto

class State(Enum):
    TODO = auto()
    DONE = auto()

print(list(State))
# State.DOEN

# 类型提示：写给谁看
# 现在讲冒号后面的东西：类型提示。它可以写在函数的参数上，用冒号；写在结果上，用一个箭头；
# 也可以写在变量上。
# %% [12]
def average(scores: list[int]) -> float:
    return sum(scores) / len(scores)

print(average([85, 92, 78]))
count: int = 3

# 最后一种，用一个例子来看：查一个人的成绩，可能有，也可能没有。箭头后面写 int | None，
# 就是提醒用的人：小心，结果可能是 None。
# %% [13]
def find(scores: dict[str, int], name: str) -> int | None:
    return scores.get(name)

print(find({"小明": 85}, "小明"))
print(find({"小明": 85}, "小红"))

# 关键的问题来了：写了 int，传一个字符串进去，会怎样？
# %% [14]
def double(n: int) -> int:
    return n * 2

print(double("你好"))
print(double.__annotations__)

# 太长的提示，可以起一个别名：用 type 语句，这是 3.12 新增的。
# %% [15]
type Scores = dict[str, int]

def best(s: Scores) -> str:
    return max(s, key=s.get)

best({"小明": 85, "小红": 92})

# 深入一层：dataclass 做了什么
# 深入一层：@dataclass 怎么知道，要有哪些属性？就是从类型提示里读的。
# 我们也能看到它读的东西：__annotations__。
# %% [16]
Point.__annotations__

# 所以有一点要记住：没有写类型提示的，它就看不见。这里的 y 没有冒号，成了普通的类属性，
# Pair 只认识 x。
# %% [17]
@dataclass
class Pair:
    x: int
    y = 0

print(Pair(1))
print(Pair.__annotations__)

# 四个常见坑
# 坑一：以为写了类型提示，就会自动检查。刚刚看到了，不会。真的需要拦住，就在
# __post_init__ 里检查，dataclass 造好对象以后，会自动运行它。
# %% [18]
@dataclass
class Score:
    value: int

    def __post_init__(self):
        if not 0 <= self.value <= 100:
            raise ValueError("要在 0 到 100 之间")

# Score(120)

# 坑二：frozen=True，只冻住第一层。属性不能换，可是属性里的列表，照样能改。和第 5
# 集装着列表的元组，是一回事。
# %% [19]
@dataclass(frozen=True)
class Group:
    names: list

g = Group(["小明"])
g.names.append("小红")
print(g)

# 坑三：有默认值的属性，写在了没有默认值的前面，会报错：没有默认值的参数，跟在了有默认值的后面。
# %% [20]
# @dataclass
# class Wrong:
#     age: int = 18
#     name: str

# 练一练
# 两种都可以。按别的办法排，用 key 更灵活。温差是算出来的，用上一集的 property。
# %% [21]
@dataclass(frozen=True)
class City:
    name: str
    high: float
    low: float

    @property
    def gap(self):
        return self.high - self.low

cities = [City("北京", 35, 24), City("上海", 38, 29)]
for c in sorted(cities, key=lambda c: c.high, reverse=True):
    print(c.name, c.high, c.gap)
