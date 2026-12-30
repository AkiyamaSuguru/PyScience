# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 33 集：让自己的类型支持打印、比较和 +、*：特殊方法（上）

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 33 集：让自己的类型支持打印、比较和 +、*：
# 特殊方法（上）
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 显示得清楚
# 我们用一个二维的向量：两个数，x 和 y。先只写 __init__，看看会显示什么。
# %% [1]
class Vec:
    def __init__(self, x, y):
        self.x = x
        self.y = y

v = Vec(1, 2)
print(v)

# 加一个 __repr__ 方法，交出一个字符串。这是 representation，
# “表示”的缩写。习惯上，写成能直接复制回去、再造一个的样子。
# %% [2]
class Vec:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Vec({self.x!r}, {self.y!r})"

v = Vec(1, 2)
v

# 还有一个 __str__，给 print 用。分工是这样的：__repr__ 写给程序员看，
# 要准确；__str__ 写给使用的人看，要好读。没写 __str__，print 就用
# __repr__。
# %% [3]
text = "a\nb"
print(repr(text))
print(str(text))

# 自己的类，也可以两个都写。一天里的时间：__str__，写成 9:05 这样，给人看；
# __repr__，写成能复制回去的样子。
# %% [4]
class Clock:
    def __init__(self, h, m):
        self.h = h
        self.m = m

    def __str__(self):
        return f"{self.h}:{self.m:02d}"

    def __repr__(self):
        return f"Clock({self.h}, {self.m})"

c = Clock(9, 5)
print(c)
print([c])

# 还有一个，叫 __format__。第 11 集的 f-string，花括号里可以写冒号，
# 后面跟着格式，这个格式，就是交给 __format__ 的一个字符串。
# %% [5]
class Clock2(Clock):
    def __format__(self, spec):
        if spec == "zh":
            return f"{self.h} 点 {self.m} 分"
        return str(self)

t = Clock2(9, 5)
print(f"{t}")
print(f"{t:zh}")

# 加号和乘号
# 现在加起来试试：报错了。不支持加号。
# %% [6]
# Vec(1, 2) + Vec(3, 4)

# 加号背后，是 __add__ 方法。a + b，Python 会变成 a.__add__(b)。
# 整数也是这样的，我们可以亲手调一次。
# %% [7]
print(1 + 2)
print((1).__add__(2))

# 给向量也写上。other，是加号右边的那个。x 加 x，y 加 y，造一个新的向量，交出去。
# %% [8]
class Vec2(Vec):
    def __add__(self, other):
        return Vec2(self.x + other.x, self.y + other.y)

    def __mul__(self, k):
        return Vec2(self.x * k, self.y * k)

print(Vec2(1, 2) + Vec2(3, 4))
print(Vec2(1, 2) * 3)

# 还有一个问题：3 乘向量，会怎样？报错了。因为 Python 先问左边的 3：你会乘向量吗？
# 整数当然不会。
# %% [9]
# 3 * Vec2(1, 2)

# 这时候，Python 会再给右边一次机会，找它的 __rmul__，r 表示 right，右边。
# 我们写上，就行了。
# %% [10]
class Vec3(Vec2):
    def __repr__(self):
        return f"{type(self).__name__}({self.x!r}, {self.y!r})"

    def __rmul__(self, k):
        return Vec3(self.x * k, self.y * k)

3 * Vec3(1, 2)

# 只有一个数参加的运算，也一样。前面写负号，找 __neg__；求绝对值，找 __abs__，
# 对向量来说，就是它的长度。
# %% [11]
class Vec4(Vec3):
    def __neg__(self):
        return Vec4(-self.x, -self.y)

    def __abs__(self):
        return (self.x ** 2 + self.y ** 2) ** 0.5

v = Vec4(3, 4)
print(-v)
print(abs(v))

# 还有加等于，v += w。它先找 __iadd__，就地修改；没有写，就退回去，先用
# __add__ 造一个新的，再贴上名字。我们没有写 __iadd__，照样能用。
# %% [12]
w = v
v += Vec4(1, 1)
print(v)
print(w)

# 相等、大小、放进集合
# 两个内容一样的向量，相等吗？False！默认的等号，比的是“是不是同一个对象”，和 is 一样。
# %% [13]
Vec(1, 2) == Vec(1, 2)

# 想按内容比，就写 __eq__，eq 是 equal，相等。先看看对方是不是向量，不是的话，
# 交出 NotImplemented，意思是“这个我不会比”；是的话，再比两个数。
# %% [14]
class Vec:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __eq__(self, other):
        if not isinstance(other, Vec):
            return NotImplemented
        return (self.x, self.y) == (other.x, other.y)

print(Vec(1, 2) == Vec(1, 2))
print(Vec(1, 2) == "你好")

# 可是，写了 __eq__ 以后，放进集合，却报错了：不可哈希！
# %% [15]
# {Vec(1, 2)}

# 补上 __hash__：用来比较的是哪几样，就把哪几样装进元组，交给 hash。这样内容一样，
# 哈希值就一样。
# %% [16]
class HVec(Vec):
    def __hash__(self):
        return hash((self.x, self.y))

len({HVec(1, 2), HVec(1, 2), HVec(3, 4)})

# 比大小呢？< 对应 __lt__，less than，小于。有了它，sorted
# 就能排你的对象了，因为排序的时候，只用到小于号。
# %% [17]
class Student:
    def __init__(self, name, score):
        self.name = name
        self.score = score

    def __lt__(self, other):
        return self.score < other.score

group = [Student("小明", 85), Student("小红", 92), Student("小刚", 78)]
[s.name for s in sorted(group)]

# 不等号，一般不用自己写：写了 __eq__，Python 就把它的结果反过来，当作不等于。
# %% [18]
print(Vec(1, 2) != Vec(1, 2))
print(Vec(1, 2) != Vec(9, 9))

# 那大于、小于等于这些，一共六种比较，都要写吗？标准库有个类装饰器，叫
# total_ordering，写好 __eq__ 和 __lt__，剩下的它帮你补上。
# %% [19]
from functools import total_ordering

@total_ordering
class Version:
    def __init__(self, n):
        self.n = n
    def __eq__(self, other):
        return self.n == other.n
    def __lt__(self, other):
        return self.n < other.n

print(Version(3) >= Version(2), Version(3) <= Version(2))

# 为什么判断 None 要用 is
# 第 8 集留过一个问题：判断 None，为什么用 is，不用两个等号？现在可以亲手做一个例子了：
# 这个类，对谁都说“相等”。
# %% [20]
class Yes:
    def __eq__(self, other):
        return True

y = Yes()
print(y == None)
print(y is None)

# 四个常见坑
# 坑一：__repr__ 里用了 print，却没有 return。它必须交出一个字符串，交出
# None 就会报错。
# %% [21]
class Bad:
    def __repr__(self):
        print("Bad")

# repr(Bad())

# 坑三：给会变的对象，写了 __hash__。放进集合以后，内容一改，哈希值就变了，明明在里面，
# 却再也找不到。
# %% [22]
v = HVec(1, 2)
box = {v}
v.x = 100
v in box

# 练一练
# 0 加 Money：左边的 0 不会，就来问右边的 __radd__。如果对方是 0，
# 就交出自己；以后每一步，都是 Money 加 Money。
# %% [23]
class Money:
    def __init__(self, n):
        self.n = n

    def __repr__(self):
        return f"Money({self.n})"

    def __add__(self, other):
        return Money(self.n + other.n)

    def __radd__(self, other):
        if other == 0:
            return self
        return NotImplemented

sum([Money(5), Money(7), Money(8)])
