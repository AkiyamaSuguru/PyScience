# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 45 集：一行代码是怎样被执行的：字节码与解释器

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 45 集：一行代码是怎样被执行的：字节码与解释器
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 第一步：语法树
# ast 是标准库的模块，名字是“抽象语法树”的缩写。parse 把代码读成一棵树，dump
# 把树写成文字。mode="eval" 的意思是：这是一个表达式，不是一整段程序。
# %% [1]
import ast

tree = ast.parse("1 + 2 * 3", mode="eval")
print(ast.dump(tree, indent=2))

# 加上括号，树就变了：这一次，乘法在最外面，加法在里面，先算。括号自己不会出现在树上，
# 因为它的任务，已经完成了。
# %% [2]
print(ast.dump(ast.parse("(1 + 2) * 3", mode="eval"), indent=2))

# 第二步：字节码
# compile，把代码编译成字节码。三个参数：代码，来自哪里，还有模式。得到的，
# 是一个“代码对象”，内置函数 exec，可以运行它。
# %% [3]
code = compile("x = 3 + 5\nprint(x)", "demo", "exec")
print(type(code))
exec(code)

# 字节码长什么样？用 dis 看一个函数。这就是它的全部：四条指令。
# %% [4]
import dis

def add(a, b):
    return a + b

dis.dis(add)

# 函数随身带着什么
# 字节码放在哪里？函数对象有一个属性，叫 __code__，就是刚才那种代码对象。
# 里面还记着局部的名字，和用到的常量：co_varnames 和 co_consts。
# %% [5]
def price(n):
    total = n * 3.5
    return total

print(price.__code__.co_varnames)
print(3.5 in price.__code__.co_consts)

# 字节码还会存成文件。导入一个模块以后，旁边会多出一个文件夹 __pycache__，里面的
# .pyc，就是编译好的字节码，下次导入，不用再编译。
# %% [6]
from pathlib import Path

Path("tiny.py").write_text("x = 1", encoding="utf-8")
import tiny
print([p.name for p in Path("__pycache__").glob("tiny*")])

# 栈帧：正在运行的那一层
# sys._getframe，拿到正在运行的栈帧，前面的下划线表示，这是内部用的。co_name
# 是函数的名字，f_lineno 是走到第几行，f_back，是调用它的那一层。
# %% [7]
import sys

def inner():
    me = sys._getframe()
    print(me.f_code.co_name, "第", me.f_lineno, "行")
    print(me.f_back.f_code.co_name, "第", me.f_back.f_lineno, "行")

def outer():
    inner()

outer()

# 深入一层：越用越快
# 我们把 add 调用一百次，再看一次，加上 adaptive=True，看换过以后的样子。
# %% [8]
for i in range(100):
    add(i, 1)

dis.dis(add, adaptive=True)

# 还有一种，更早就做了。2 * 3，两边都是写死的数，编译的时候，就直接算成 6，运行时，只是把
# 6 放到栈上，根本没有乘法。这叫“常量折叠”。
# %% [9]
def six():
    x = 2 * 3
    return x

dis.dis(six)

# 练一练
# 没有乘法！2 乘 3，在编译的时候就算成了 6。只剩一条加法：BINARY_OP，加号。
# %% [10]
def f(x):
    return x + 2 * 3

dis.dis(f)
