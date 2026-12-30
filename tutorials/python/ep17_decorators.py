# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 17 集：装饰器：不改函数本身，给它加上新功能

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 17 集：装饰器：不改函数本身，给它加上新功能
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 从需要出发
# 假设有一个函数，运行比较慢，想知道它用了多少秒。第 11 集讲过，perf_counter
# 前后各读一次，相减就行。
# %% [1]
import time

def slow_sum(n):
    total = 0
    for i in range(n):
        total += i
    return total

start = time.perf_counter()
slow_sum(1_000_000)
print(time.perf_counter() - start)

# 手写一个装饰器
# 写出来是这样，先看整体：外层的 timer，接收一个函数，叫 func；里面定义一个新函数，叫
# wrapper，意思是“包装”；最后把这个新函数交出去。注意，没有写括号。
# %% [2]
def timer(func):
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"用了 {time.perf_counter() - start:.4f} 秒")
        return result
    return wrapper

# 来用一用。把 slow_sum 交给 timer，得到一个新函数，再用原来的名字接住它。
# 以后调用 slow_sum，用的就是带计时的那一个。
# %% [3]
slow_sum = timer(slow_sum)
print(slow_sum(1_000_000))

# 换成 @ 的写法
# “造出函数，再包装，再用原来的名字接住”，这件事太常用了，所以 Python
# 给了一个简单的写法：在 def 的上面，写 @ 和装饰器的名字。
# %% [4]
@timer
def count_to(n):
    x = 0
    while x < n:
        x += 1
    return x

print(count_to(1_000_000))

# wraps：名字和说明不要丢
# 还有一个小毛病。问它叫什么名字，得到的是 wrapper，因为它现在确实就是那个
# wrapper。用 help 看说明，也找不到原来写的了。
# %% [5]
count_to.__name__

# 标准库的 functools 里，有现成的办法：wraps。写在 wrapper 上面，
# 它会把原来函数的名字、说明，都抄到新函数上。它自己也是一个装饰器，而且带着参数。
# %% [6]
from functools import wraps

def timer(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"用了 {time.perf_counter() - start:.4f} 秒")
        return result
    return wrapper

# 重新装饰一次，名字和说明都回来了。以后写装饰器，都加上这一行，这是固定的写法。
# %% [7]
@timer
def count_to(n):
    """从 0 数到 n。"""
    x = 0
    while x < n:
        x += 1
    return x

print(count_to.__name__)
print(count_to.__doc__)

# 带参数的装饰器
# 写出来是这样，三层看着多，一层一层拆开就简单了。最外层接收次数，交出一个装饰器；中间这一层，
# 才是真正的装饰器，接收函数；最里面，是包装好的新函数。
# %% [8]
def repeat(times):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for i in range(times):
                func(*args, **kwargs)
        return wrapper
    return decorator

# 所以 @repeat(3) 分两步：先运行 repeat(3)，得到一个装饰器；再用这个装饰器，
# 去包装 hello。
# %% [9]
@repeat(3)
def hello(name):
    print(f"你好，{name}")

hello("小明")

# 叠在一起用
# 一个函数，可以加好几个装饰器，从下往上，一个一个包。最靠近 def 的，最先包上。
# %% [10]
@timer
@repeat(2)
def hello(name):
    print(f"你好，{name}")

hello("小红")

# 深入一层：lru_cache 为什么快
# 深入一层，看一个标准库里现成的装饰器。先写一个递归：斐波那契数，每一项等于前两项的和。
# 一共调用了多少次？加一个计数器看看。
# %% [11]
calls = 0

def fib(n):
    global calls
    calls += 1
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

print(fib(25), calls)

# 解决办法很简单：算过的，就记下来，下次直接用。加上一行 @lru_cache，
# 它在里面准备一个字典，参数是键，结果是值；调用时先查字典，有就直接交出，没有才去算。
# %% [12]
from functools import lru_cache

@lru_cache
def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

# 现在连第 100 项，也是一瞬间。cache_info 告诉我们：misses
# 是没有查到、真正去算的次数，101 次，从 0 到 100，每一项只算一次；hits
# 是直接查到的次数。
# %% [13]
print(fib(25))
print(fib(100))
print(fib.cache_info())

# 四个常见坑
# 坑一：忘了把里层函数交出去。少了最后的 return wrapper，装饰器就交出 None，
# 名字贴到了 None 上，一调用就报错。
# %% [14]
def broken(func):
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

# %% [15]
@broken
def hi():
    print("你好")

# hi()

# 坑三：装饰器在什么时候运行？是在 def 的时候，不是调用的时候。看，还没有调用 add，
# 这句话就已经打印出来了。
# %% [16]
def show(func):
    print("正在包装", func.__name__)
    return func

@show
def add(a, b):
    return a + b

# 坑四：lru_cache 的参数，不能是列表。因为参数要当字典的键，而能改的对象，不能当键。
# 报错里说的 unhashable，第 24 集会讲清楚。改成元组就可以了。
# %% [17]
@lru_cache
def total(items):
    return sum(items)

print(total((1, 2, 3)))
# total([1, 2, 3])

# 练一练
# 答案和 timer 几乎一样，只是把计时，换成了打印。调试的时候，给怀疑有问题的函数加上它，
# 就能看到每次传进来的是什么。
# %% [18]
def log(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(func.__name__, args)
        result = func(*args, **kwargs)
        print("结果", result)
        return result
    return wrapper

@log
def add(a, b):
    return a + b

x = add(3, 5)
