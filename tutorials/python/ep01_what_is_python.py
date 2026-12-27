# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 1 集：Python 是什么：从一行代码到运行结果

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
最后一格演示报错，所以写成了注释，想看报错就把它复制进笔记本运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 1 集：Python 是什么——从一行代码到运行结果
# 按 Shift+Enter 逐格运行。所有输出都来自 Python 3.15.3。
# 第一段代码
# print 是一个函数，括号里是交给它的材料（参数），它把参数显示出来。引号里的文字叫字符串。
# %% [1]
print("Hello, PyScience")

# 一个格的最后一行算出的值，笔记本会自动显示（左边带编号）。
# %% [2]
1 + 2

# print 是主动打印，左边没有编号。
# %% [3]
print(1 + 2)

# 自动显示只管最后一行：下面只显示 12。星号 * 是乘法。
# %% [4]
1 + 2
3 * 4

# type 告诉你一个值是什么类型：int 是整数，str 是字符串。
# %% [5]
type(1 + 2)

# %% [6]
type("Hello, PyScience")

# 用 print 打印类型，会显示成 <class 'int'>，class 在这里就是“类型”的意思。
# %% [7]
print(type(1 + 2))

# 等号：把右边算出的结果起个名字。这一格什么也不显示。
# %% [8]
a = 1 + 2

# %% [9]
a

# %% [10]
print(a * 10)

# import：把模块拿进来
# import 把名叫 sys 的模块拿进来；点号从 sys 里取出 version。括号里的构建信息因电脑而异。
# %% [11]
import sys
sys.version

# 深入一层：看字节码
# dis.dis 打印一串代码编译后的字节码。指令名随 Python 版本变化，这里是 3.15.3 的结果。
# %% [12]
import dis
dis.dis("a = 1 + 2")

# %% [13]
dis.dis("b = a + 2")

# 常见坑一：按运行顺序算
# 先运行下面两格；再把第一格改成 x = 100 但不运行，直接运行第二格，会看到仍然打印 1。
# %% [14]
x = 1

# %% [15]
print(x)

# 常见坑二：区分大小写
# 下面这一格会报错（NameError：名字 Print 没有定义），这是本集要演示的错误。
# %% [16]
# Print("hi")

