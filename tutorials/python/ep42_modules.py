# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 42 集：把代码拆成多个文件：模块、包、import 与虚拟环境

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 42 集：把代码拆成多个文件：
# 模块、包、import 与虚拟环境
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 写一个自己的模块
# 模块，就是一个 .py 文件，里面放着函数、类、变量。写新文件，可以在 JupyterLab
# 的左边，新建一个文本文件；这里用上一集的 write_text，一步写好。
# %% [1]
from pathlib import Path

Path("grades.py").write_text('''
print("grades 正在运行")

pass_line = 60

def average(scores):
    return sum(scores) / len(scores)
''', encoding="utf-8")

# 导入：写 import，加上文件名，不写 .py。用里面的东西，前面写模块的名字，加一个点。
# %% [2]
import grades

print(grades.average([80, 90]))
print(grades.pass_line)

# 导入进来的 grades，是一个模块对象，里面的名字，也放在一个字典里，和第 31
# 集的实例一样。
# %% [3]
print(type(grades))
print([k for k in grades.__dict__ if not k.startswith("__")])

# 还有两种写法。from … import …，只把其中一个名字，拿到自己这里，用的时候，
# 不用写前缀；as，起一个短名字。
# %% [4]
from grades import average
import grades as g

print(average([1, 2, 3]))
print(g.pass_line)

# import 做了什么
# 缓存，就是一个字典，叫 sys.modules：名字是键，模块对象是值。
# %% [5]
import sys

print("grades" in sys.modules)
print(sys.modules["grades"] is grades)

# 所以，改了文件，再导入，拿到的还是旧的。我们给文件加一个新函数，再导入一次：没有！
# %% [6]
with open("grades.py", "a", encoding="utf-8") as f:
    f.write('''
def level(score):
    return "及格" if score >= pass_line else "不及格"
''')

import grades
print(hasattr(grades, "level"))

# 怎么办？最可靠的办法：重启内核，从头运行。临时用一下，可以用 importlib.reload，
# 让它重新运行一遍。
# %% [7]
import importlib

importlib.reload(grades)
print(grades.level(59))

# __name__：是谁在运行我
# 办法是看 __name__，每个模块都有这个名字。被导入的时候，它是模块的名字；直接运行的时候，
# 它是一个特别的值：__main__。
# %% [8]
Path("hello.py").write_text('''
print("我叫", __name__)

if __name__ == "__main__":
    print("我是被直接运行的")
''', encoding="utf-8")

import hello

# 在终端里，直接运行它：这次，名字变成了 __main__，下面那句，也运行了。
# 终端：
# ```text
# $ python hello.py
# 我叫 __main__
# 我是被直接运行的
# ```
# 几个文件，放成一个包
# 文件多了，就放进文件夹。装着模块的文件夹，叫“包”。里面放一个 __init__.py，
# 导入这个包的时候，先运行它，可以是空的。
# %% [9]
folder = Path("school")
folder.mkdir(exist_ok=True)
(folder / "__init__.py").write_text("", encoding="utf-8")
(folder / "tools.py").write_text('''
def total(scores):
    return sum(scores)
''', encoding="utf-8")

from school.tools import total
print(total([80, 90]))

# 包也是一个模块对象，只是它对应一个文件夹。
# %% [10]
import school

print(type(school))
print(school.tools.total([1, 2]))

# 去哪里找：sys.path 与虚拟环境
# 写 import grades，Python 去哪里找这个文件？一个列表，叫 sys.path，
# 里面是一个个文件夹，从前往后找，找到就停。
# %% [11]
for p in sys.path:
    print(repr(p))

# 注意它的路径里，有一个 .venv。这就是第 1 集用 uv 建的虚拟环境：一个文件夹，
# 里面有自己的 site-packages。sys.prefix，告诉你现在用的是哪一个。
# %% [12]
print(sys.prefix)
print(sys.prefix != sys.base_prefix)

# 深入一层：lazy import
# 深入一层：程序一开始，就要导入好多模块，可是有的，这次运行根本用不到，白白花了时间。3.15
# 新增了一种写法：在 import 前面，加一个 lazy，懒。
# %% [13]
lazy import wave

print("wave" in sys.modules)
wave.open
print("wave" in sys.modules)

# 它和第 30 集的生成器，是同一个想法：要用的时候，才去做。要注意，它只能写在模块的最外层，
# 写在函数里会报错。
# %% [14]
# def f():
#     lazy import wave

# 四个常见坑
# 坑一：给自己的文件，起了和标准库一样的名字，比如 random.py。在终端里，用
# Python 直接运行一个文件的时候，这个文件所在的文件夹，会排在 sys.path 的最前面，
# 所以先找到的是你的，标准库的被挡住了。
# %% [15]
Path("random.py").write_text("print('我是假的 random')", encoding="utf-8")
Path("dice.py").write_text('''
import random
print(random.randint(1, 6))
''', encoding="utf-8")

# 终端：
# ```text
# $ python dice.py
# 我是假的 random
# Traceback (most recent call last):
#   File "/home/me/pyscience-python/dice.py", line 3, in <module>
#     print(random.randint(1, 6))
#           ^^^^^^^^^^^^^^
# AttributeError: module 'random' has no attribute 'randint' (consider renaming
#     '/home/me/pyscience-python/random.py' since it has the same name as the standard library
#     module named 'random' and prevents importing that standard library module)
# ```
# 报错里，Python 还好心提醒：你的文件，和标准库重名了，所以挡住了真正的那个。改个名字，
# 或者用 unlink 把它删掉，就好了。
# %% [16]
Path("random.py").unlink()

# 终端：
# ```text
# $ python dice.py
# 4
# ```
# 练一练
# 两个函数，写在上面；演示的部分，放进 if __name__ == "__main__"。
# 导入的时候，果然没有打印演示。
# %% [17]
Path("stats.py").write_text('''
def highest(scores):
    return max(scores)

def spread(scores):
    return max(scores) - min(scores)

if __name__ == "__main__":
    print("演示：", spread([1, 5, 9]))
''', encoding="utf-8")

import stats
print(stats.highest([85, 92, 78]), stats.spread([85, 92, 78]))
