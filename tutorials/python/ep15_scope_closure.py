# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 15 集：函数（中）：名字在哪里找——作用域与闭包

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 15 集：函数（中）：
# 名字在哪里找——作用域与闭包
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 里面和外面
# 外面有一个 x，是 10。函数里面也写 x 等于 99，里面打印出来是 99，可是外面的 x，
# 还是 10。
# %% [1]
x = 10

def change():
    x = 99
    print("里面", x)

change()
print("外面", x)

# 但是，如果函数里面没有这个名字，就会到外面去找。这里的 rate，函数里没有，用的就是外面的。
# %% [2]
rate = 0.1

def tax(price):
    return price * rate

tax(200)

# 查找顺序：LEGB
# 四层的英文首字母，合起来是 LEGB。用一个例子走一遍。打印 a，局部就有；打印 b，局部没有，
# 到外层函数找到；打印 c，一直找到全局；print 自己，是在最外面的内置里找到的。
# %% [3]
c = "全局的 c"

def outer():
    b = "外层的 b"
    def inner():
        a = "局部的 a"
        print(a, b, c)
    inner()

outer()

# 来做一个小测验。这段代码里有三个 x，会打印出什么？先暂停，自己想一想。答案是“外层”：
# inner 自己没有 x，往外一层就找到了，不会再去看全局。
# %% [4]
x = "全局"

def outer():
    x = "外层"
    def inner():
        print(x)
    inner()

outer()

# 内置的名字，放在一个叫 builtins 的模块里，一共一百多个。dir
# 可以列出一个模块里的所有名字。
# %% [5]
import builtins

print(len(dir(builtins)))
print("print" in dir(builtins))

# 写一个函数，会新建一层，if、for 这些不会。所以循环结束以后，循环变量还在，第 9 集见过。
# %% [6]
if True:
    message = "我还在"
print(message)

# 为什么一赋值就报错
# 现在来看开头的问题。想在函数里给计数加 1，结果报错：UnboundLocalError，
# 局部变量还没有值，就被使用了。
# %% [7]
count = 0

def add():
    count = count + 1

# add()

# 而且这件事，在函数运行之前就定好了。用第 1 集见过的 dis，看看编译出来的指令：读
# count 的那一条，名字里带着 FAST，意思是“从局部表里取”；读 rate 的，写的是
# GLOBAL。
# %% [8]
import dis
dis.dis(add)

# %% [9]
dis.dis(tax)

# global 与 nonlocal
# 如果真的要改全局变量，就在函数里先声明：global count，意思是，这个名字，
# 用全局的那一个。
# %% [10]
count = 0

def add():
    global count
    count = count + 1

add()
add()
print(count)

# 那么在里层函数里，想改外层函数的名字呢？全局里没有它，global 用不上，要用
# nonlocal，意思是“不是我局部的，是外面那一层的”。
# %% [11]
def outer():
    n = 0
    def inner():
        nonlocal n
        n = n + 1
    inner()
    inner()
    return n

outer()

# 深入一层：闭包，带着背包的函数
# 深入一层：把里层的函数，当成结果返回出去，会怎么样？make_counter 里面造了一个
# add，注意，返回的时候没有写括号，返回的是函数本身。
# %% [12]
def make_counter():
    n = 0
    def add():
        nonlocal n
        n = n + 1
        return n
    return add

c1 = make_counter()
print(c1(), c1(), c1())

# 背包可以打开看。__closure__ 是一个元组，里面一格装一个名字；
# cell_contents 就是那一格里的内容：现在是 3。
# %% [13]
print(len(c1.__closure__))
print(c1.__closure__[0].cell_contents)

# 再造一个计数器 c2，它从 1 开始，和 c1 互不影响，因为每次调用
# make_counter，都会有一个新的 n，各背各的。
# %% [14]
c2 = make_counter()
print(c2())
print(c1())

# 再看一个实用的例子：造“判断是否及格”的函数。及格线由外层的参数决定，于是同一段代码，
# 可以造出两个标准不同的函数，每个都记得自己的及格线。
# %% [15]
def make_checker(line):
    def check(score):
        return score >= line
    return check

check60 = make_checker(60)
check80 = make_checker(80)
print(check60(75), check80(75))

# 三个常见坑
# 坑一：把内置函数的名字，拿来当变量名。给 list 赋值以后，全局里就有了一个 list，
# 查找的时候先找到全局，就轮不到内置了。再想用 list 转换，就报错。
# %% [16]
list = [1, 2]
# list("abc")

# 解决办法，是用 del 删掉全局里的那个名字，内置的 list 一直都在，又能找到了。
# %% [17]
del list
list("abc")

# 坑二：在循环里造函数。想造三个函数，分别返回 0、1、2，结果三个都是 2！
# %% [18]
funcs = []
for i in range(3):
    def f():
        return i
    funcs.append(f)

print(funcs[0](), funcs[1](), funcs[2]())

# 解决办法，用上一集讲的默认值：默认值在 def 运行的时候就算好，正好把当时的值存下来。
# %% [19]
funcs = []
for i in range(3):
    def f(i=i):
        return i
    funcs.append(f)

print(funcs[0](), funcs[1](), funcs[2]())

# 坑三：以为修改也要写 global。往外面的列表里 append，不需要声明，
# 因为名字没有换到别的对象上，只是对象自己变了，结果外面的列表，确实多了两项。
# %% [20]
log = []

def write(text):
    log.append(text)

write("开始")
write("结束")
log
