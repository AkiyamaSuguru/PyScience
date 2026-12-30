# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 34 集：让自己的类型支持 len、索引、for 和调用：特殊方法（下）

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 34 集：让自己的类型支持
# len、索引、for 和调用：特殊方法（下）
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 像列表一样
# 写一个“教室”，里面装着学生的名字。名字存在一个列表里，前面加下划线，表示内部用。
# 先只写两个方法。
# %% [1]
class Classroom:
    def __init__(self, names):
        self._names = list(names)

    def __len__(self):
        return len(self._names)

    def __getitem__(self, i):
        return self._names[i]

room = Classroom(["小明", "小红", "小刚", "小丽"])

# 现在，len 能用了，方括号能用了，连负数位置、切片，也能用。
# %% [2]
print(len(room))
print(room[0], room[-1])
print(room[1:3])

# 更惊喜的是：我们没写 for 要的东西，for 却能用！in 能用，sorted 能用，
# 倒着取的 reversed，也能用。
# %% [3]
for name in room:
    print(name)
print("小红" in room)
print(sorted(room))
print(list(reversed(room)))

# 那能不能改呢？现在不行：报错说，这个对象不支持按位置赋值。
# %% [4]
# room[0] = "小华"

# 想让它能改，就再写两个：__setitem__，管赋值；__delitem__，管 del。
# 用上一集之前学的继承，在原来的基础上添。
# %% [5]
class Room2(Classroom):
    def __setitem__(self, i, value):
        self._names[i] = value

    def __delitem__(self, i):
        del self._names[i]

r = Room2(["小明", "小红", "小刚"])
r[0] = "小华"
del r[2]
print(list(r))

# 还有 in。刚才没有写，也能用，是一个个比过去的。想自己决定“怎样算在里面”，就写
# __contains__。这里，只要名字里有这个字，就算在。
# %% [6]
class Room3(Classroom):
    def __contains__(self, word):
        return any(word in name for name in self._names)

r = Room3(["小明", "小红", "小刚"])
print("红" in r, "丽" in r)

# 放进 for：自己写一个迭代器
# __iter__，要交出一个迭代器，这里就是它自己；__next__，交出下一个；没有了，
# 就抛出 StopIteration。
# %% [7]
class Countdown:
    def __init__(self, n):
        self.n = n

    def __iter__(self):
        return self

    def __next__(self):
        if self.n == 0:
            raise StopIteration
        self.n -= 1
        return self.n + 1

list(Countdown(3))

# 写成这样，有十几行。换成第 30 集的生成器呢？把 __iter__ 写成生成器函数，三行就够：
# 有 yield，Python 自动帮你准备好 __next__ 和 StopIteration。
# %% [8]
class Countdown:
    def __init__(self, n):
        self.n = n

    def __iter__(self):
        for i in range(self.n, 0, -1):
            yield i

c = Countdown(3)
print(list(c))
print(list(c))

# 像函数一样，和真假
# 写上 __call__，对象后面就能加圆括号了，像调用函数一样。这个计数器，每调用一次，就加一，
# 而且自己记着数到几了。
# %% [9]
class Counter:
    def __init__(self):
        self.count = 0

    def __call__(self):
        self.count += 1
        return self.count

c = Counter()
print(c(), c(), c())
print(c.count)

# 哪些东西能调用？用 callable 问一问。函数能，类能，整数不能，写了 __call__
# 的对象也能。
# %% [10]
print(callable(len), callable(int), callable(3), callable(c))

# 最后是真假。写 __bool__，交出 True 或者 False，if 就听它的。没有写，
# 但有 __len__，那么长度是 0 就算假：我们的教室，已经自动有这个本领了。
# %% [11]
print(bool(Classroom([])))
print(bool(Classroom(["小明"])))

# 自己写一个 __bool__ 试试：钱包，余额大于 0，才算真。于是 if 后面，
# 直接写钱包就行。
# %% [12]
class Wallet:
    def __init__(self, money):
        self.money = money

    def __bool__(self):
        return self.money > 0

for w in [Wallet(50), Wallet(0)]:
    if w:
        print("可以买")
    else:
        print("没钱了")

# 深入一层：背后依次找谁
# 还有一个细节：特殊方法，要写在类里才有用。贴在实例上的，len() 不会去看，它直接去类里找，
# 这样又快，又不会搞混。
# %% [13]
class Empty:
    pass

e = Empty()
e.__len__ = lambda: 5
# len(e)

# 四个常见坑
# 坑二：以为 __getitem__ 收到的，一定是整数。别人写切片的时候，收到的是 slice
# 对象，如果你自己拿它做加减，就会报错。
# %% [14]
class Show:
    def __getitem__(self, i):
        return i

print(Show()[3])
print(Show()[1:5])
print(Show()["名字"])

# 坑三：__len__ 必须交出一个不小于 0 的整数，交出负数或者小数，都会报错。
# %% [15]
class Neg:
    def __len__(self):
        return -1

# len(Neg())

# 练一练
# 前两个，转交给列表；__call__ 里，第 i 个系数，乘以 x 的 i 次方，用第 9
# 集的 enumerate 和第 28 集的写法，加起来。1 加 4 加 12，等于 17。
# %% [16]
class Poly:
    def __init__(self, coefs):
        self._c = list(coefs)

    def __len__(self):
        return len(self._c)

    def __getitem__(self, i):
        return self._c[i]

    def __call__(self, x):
        return sum(c * x ** i for i, c in enumerate(self._c))

p = Poly([1, 2, 3])
print(len(p), p[2], p(2))
