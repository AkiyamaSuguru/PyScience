# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 40 集：保证收尾一定执行：with 语句与上下文管理器

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 40 集：保证收尾一定执行：with
# 语句与上下文管理器
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 忘记收尾的麻烦
# 举个例子：有一个设置，保留几位小数。我们想临时改成 0 位，算完再改回来。
# %% [1]
settings = {"digits": 2}

def show(x):
    return round(x, settings["digits"])

old = settings["digits"]
settings["digits"] = 0
print(show(3.14159))
settings["digits"] = old
print(settings)

# 自己写一个
# 先从最简单的开始：一个只会打招呼的。写两个特殊方法：__enter__，进去；__exit__，
# 出来，它有三个参数，等一下讲。
# %% [2]
class Door:
    def __enter__(self):
        print("进门")
        return "钥匙"

    def __exit__(self, kind, error, tb):
        print("关门")

with Door() as key:
    print("屋里，拿着", key)
print("外面")

# 现在，写一个有用的：计时器。进去的时候，记下开始的时间；出来的时候，算出用了多久。
# %% [3]
import time

class Timer:
    def __enter__(self):
        self.start = time.perf_counter()
        return self

    def __exit__(self, kind, error, tb):
        self.seconds = time.perf_counter() - self.start
        print(f"用了 {self.seconds:.3f} 秒")

with Timer() as t:
    total = sum(range(10_000_000))

# 这里 __enter__ 交出的是自己，这也是最常见的做法，这样出来以后，还能用
# t.seconds 看到结果。
# %% [4]
print(t.seconds > 0)

# 用生成器，几行写完
# 写一个类，要好几行。标准库的 contextmanager，让我们用生成器来写：yield
# 前面，是进去做的事；yield 后面，是出来做的事。
# %% [5]
from contextlib import contextmanager

@contextmanager
def timer(name):
    start = time.perf_counter()
    try:
        yield
    finally:
        used = time.perf_counter() - start
        print(f"{name} 用了 {used:.3f} 秒")

with timer("求和"):
    total = sum(range(10_000_000))

# 用它来写开头的那个设置，只要几行，以后每次用，都是一行 with。
# %% [6]
@contextmanager
def digits(n):
    old = settings["digits"]
    settings["digits"] = n
    try:
        yield
    finally:
        settings["digits"] = old

with digits(0):
    print(show(3.14159))
print(settings)

# 现成的工具
# 标准库里，已经有很多上下文管理器。下一集要用的 open，打开文件，就是；这里先看一个
# suppress：忽略某一种错误。
# %% [7]
from contextlib import suppress

cart = {"苹果": 3}
with suppress(KeyError):
    del cart["香蕉"]
print(cart)

# 几个上下文管理器，还可以写在一行，用逗号隔开。进去，按从左到右；出来，正好反过来，后进的先出。
# %% [8]
@contextmanager
def room(name):
    print("进", name)
    try:
        yield
    finally:
        print("出", name)

with room("大厅"), room("书房"):
    print("看书")

# 深入一层：中间出错了
# 深入一层：看看中间出错的时候，__exit__ 收到了什么。三个参数：错误的类型，错误对象，
# 和回溯。
# %% [9]
class Watch:
    def __enter__(self):
        return self

    def __exit__(self, kind, error, tb):
        print("收到：", kind, error)
        return True

with Watch():
    1 / 0
    print("这一行不会运行")
print("外面照常继续")

# 四个常见坑
# 坑一：用 @contextmanager 的时候，忘了写 try 和 finally。
# 中间一出错，yield 那里就会冒出错误，后面的收尾，就不会运行了。
# %% [10]
@contextmanager
def bad():
    print("打开")
    yield
    print("关上")

try:
    with bad():
        1 / 0
except ZeroDivisionError:
    print("出错了，而且没有关上")

# 坑三：以为 with 会造一个新的作用域。不会。里面贴的名字，出来以后还在，
# 只是东西可能已经关上了，不能再用。
# %% [11]
with timer("小计算"):
    answer = 6 * 7
print(answer)

# 练一练
# 进去，打印标题；yield，停下；finally，保证“结束”一定会打印。
# %% [12]
@contextmanager
def section(title):
    print(f"===== {title} =====")
    try:
        yield
    finally:
        print("===== 结束 =====")

with section("成绩单"):
    print("小明 85")
    print("小红 92")
