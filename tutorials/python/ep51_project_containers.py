# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 51 集：实战三：从零实现简化版的列表和字典

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 51 集：实战三：从零实现简化版的列表和字典
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 规定：只能用一样东西
# 先立一个规矩：不能用 append，不能用任何现成的本领。我们只有一排固定大小的格子，每一格，
# 能放一个对象，用 [None] * 4 来代表：四个空格。
# %% [1]
mem = [None] * 4
mem[0] = "a"
mem

# MyList：满了就搬家
# 先写最核心的部分。三样东西：一共有几格，容量；用了几格，长度；还有那一排格子。
# %% [2]
class Box:
    def __init__(self):
        self.cap = 4
        self.n = 0
        self.mem = [None] * self.cap

    def append(self, x):
        if self.n == self.cap:
            self.grow()
        self.mem[self.n] = x
        self.n += 1

    def grow(self):
        self.cap *= 2
        new = [None] * self.cap
        for i in range(self.n):
            new[i] = self.mem[i]
        self.mem = new

# 试一下：添加 9 个，每次打印长度和容量。在第 5 个和第 9 个的时候，容量翻倍了。
# %% [3]
b = Box()
for i in range(9):
    b.append(i)
    print(b.n, b.cap, end="   ")
print()
print(b.mem)

# 像真的一样用
# 现在它只会添加。要用方括号、len、for，就要加上特殊方法，第 34 集讲过。我们继承刚才的
# Box，接着往下写。
# %% [4]
class MyList(Box):
    def __len__(self):
        return self.n

    def __getitem__(self, i):
        if not 0 <= i < self.n:
            raise IndexError("超出范围")
        return self.mem[i]

    def __setitem__(self, i, x):
        if not 0 <= i < self.n:
            raise IndexError("超出范围")
        self.mem[i] = x

    def __iter__(self):
        for i in range(self.n):
            yield self.mem[i]

    def __repr__(self):
        return f"MyList({list(self)})"

# 用一用，和真的列表一样！for，in，sum，都能用，我们并没有写 __contains__，
# in 会自己用 __iter__，一个一个去找。
# %% [5]
a = MyList()
for x in [10, 20, 30, 40, 50]:
    a.append(x)
a[0] = 11
print(a, len(a), a[4])
print(30 in a, sum(a), [x * 2 for x in a])

# MyDict：算出在哪一格
# 最重要的一个方法，是 find：给一个键，找到它的格子。先用哈希值，除以格数，取余数；
# 只要这一格有人，而且不是要找的键，就看下一格，到了末尾，就绕回开头。
# %% [6]
class Slots:
    def __init__(self):
        self.size = 8
        self.used = 0
        self.slots = [None] * self.size

    def find(self, key):
        i = hash(key) % self.size
        while self.slots[i] is not None and self.slots[i][0] != key:
            i = (i + 1) % self.size
        return i

    def grow(self):
        old = self.slots
        self.size *= 2
        self.used = 0
        self.slots = [None] * self.size
        for item in old:
            if item is not None:
                self[item[0]] = item[1]

# 还是用继承，接着写。赋值：找到格子，如果是空的，说明是新的键，用掉的格子加一，然后把键和值，
# 一起放进去；用掉的格子，超过三分之二，就换大的。
# %% [7]
class MyDict(Slots):
    def __setitem__(self, key, value):
        i = self.find(key)
        if self.slots[i] is None:
            self.used += 1
        self.slots[i] = (key, value)
        if self.used > self.size * 2 // 3:
            self.grow()

    def __getitem__(self, key):
        item = self.slots[self.find(key)]
        if item is None:
            raise KeyError(key)
        return item[1]

    def __len__(self):
        return self.used

    def __iter__(self):
        return (item[0] for item in self.slots if item is not None)

    def __contains__(self, key):
        return self.slots[self.find(key)] is not None

# 放进和第 24 集一样的五个键，看里面的格子：和当时手画的，一模一样！19 因为冲突，放在了
# 4 号格。
# %% [8]
d = MyDict()
for k, v in [(3, "a"), (10, "b"), (19, "c"), (14, "d"), (8, "e")]:
    d[k] = v
print(d.slots)
print(d[19], 19 in d, 21 in d, len(d))

# 再放第 6 个，超过了三分之二，就换成了 16 格，每个键，都重新找了位置。
# %% [9]
d[5] = "f"
print(d.size)
print([i for i, item in enumerate(d.slots) if item is not None])
print(sorted(d))

# 文字当键，也没有问题，因为文字也能算哈希值。用它来数一数字：和内置的字典，写法一样，只是没有
# get。
# %% [10]
c = MyDict()
for ch in "知之为知之不知为不知":
    c[ch] = c[ch] + 1 if ch in c else 1
print([(ch, c[ch]) for ch in "知之为不"])

# 和内置的对答案
# 先把四个类，存进一个文件。笔记本有一个现成的列表，叫 In，装着每一格的代码：In[2]，
# 就是编号为 2 的那一格。取出那四格，连起来，写进 mytypes.py。你的编号可能不一样，
# 看方括号里的数字；也可以自己复制。
# %% [11]
# from pathlib import Path
#
# parts = [In[2], In[4], In[6], In[7]]
# n = Path("mytypes.py").write_text("\n\n\n".join(parts), encoding="utf-8")

# 再写测试：一千个数，添加进去，和内置的列表一样；一千个键，放进字典，每个都能找到，长度也对；
# 没有的键，要报错。
# 文件 `test_mytypes.py`：
# ```python
# import pytest
# from mytypes import MyDict, MyList
# def test_list():
#     mine, real = MyList(), []
#     for i in range(1000):
#         mine.append(i * i)
#         real.append(i * i)
#     assert list(mine) == real
# def test_dict():
#     mine = MyDict()
#     for i in range(1000):
#         mine[f"键{i}"] = i
#     assert len(mine) == 1000
#     assert all(mine[f"键{i}"] == i for i in range(1000))
# def test_missing():
#     with pytest.raises(KeyError):
#         MyDict()["没有"]
# ```
# 运行：三个都通过。我们写的，是对的！
# 终端：
# ```text
# $ uv run pytest -q test_mytypes.py
# ...                                                              [100%]
# 3 passed in 0.01s
# ```
# 比一比速度
# 最后，和内置的比速度：各添加十万个。timeit 的第一个参数，也可以是一个函数，它来调用。
# %% [12]
import timeit

def fill(kind):
    box = kind()
    for i in range(100_000):
        box.append(i)

def fill_dict(kind):
    box = kind()
    for i in range(100_000):
        box[i] = i

for f, kind in [(fill, MyList), (fill, list), (fill_dict, MyDict), (fill_dict, dict)]:
    print(f"{kind.__name__:>7} {timeit.timeit(lambda: f(kind), number=1):.4f} 秒")

# 三个常见坑
# 坑一：字典里删掉一个键，不能直接把格子清空。看，把 3 号格清空，再找 19：先看 3 号格，
# 是空的，就以为没有了！可是 19，明明还在 4 号格。
# %% [13]
d = MyDict()
d[3] = "a"
d[19] = "c"
d.slots[3] = None
print(19 in d, d.slots[4])

# 练一练
# 先检查是不是空的；长度减一，取出那一格，再把它清成 None，免得一直留着这个对象，第 46
# 集讲过。
# %% [14]
class MyList2(MyList):
    def pop(self):
        if self.n == 0:
            raise IndexError("空的")
        self.n -= 1
        x = self.mem[self.n]
        self.mem[self.n] = None
        return x

a = MyList2()
a.append(1)
a.append(2)
print(a.pop(), a)
