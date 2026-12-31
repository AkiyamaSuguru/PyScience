# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 53 集：回望设计哲学（下）：Python 为什么慢、怎样演进、下一步学什么

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 53 集：回望设计哲学（下）：Python
# 为什么慢、怎样演进、下一步学什么
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# Python 为什么慢
# 先看一个例子：从 0 加到一百万。一种，自己写循环；一种，用内置的 sum。各做十次。
# %% [1]
import timeit

def loop(n):
    total = 0
    for i in range(n):
        total += i
    return total

print(timeit.timeit(lambda: loop(1_000_000), number=10))
print(timeit.timeit(lambda: sum(range(1_000_000)), number=10))

# 怎么办：先找到，再换办法
# 程序慢了，第一步，不是改代码，而是找到慢在哪里。3.15 新增了一个模块，profiling，
# 剖析，专门做这件事。写一个小程序，slow.py：里面有两个函数，各做三十次。
# 文件 `slow.py`：
# ```python
# def squares(n):
#     total = 0
#     for i in range(n):
#         total += i * i
#     return total
# def easy(n):
#     return sum(range(n))
# for k in range(30):
#     squares(300_000)
#     easy(300_000)
# ```
# 用 profiling.sampling 来运行它。它的办法很简单：每隔一千分之一秒，看一眼，
# 程序正走到哪一行。sample% 这一列，是看到这一行的次数，占全部的百分之几。
# 终端：
# ```text
# $ uv run python -m profiling.sampling run slow.py
# Profile Stats:
#        nsamples   sample%  tottime (ms)    cumul%  cumtime (ms)  filename:lineno(function)
#         581/581      79.3       581.000      79.3       581.000  slow.py:4(squares)
#           87/87      11.9        87.000      11.9        87.000  slow.py:9(easy)
# …
# ```
# 一句话记住
# 第 1 集，我们写下的第一行代码，是 print。最后一行，也用它来结束。
# %% [2]
print("谢谢你，一直看到这里！")
