# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 50 集：实战二：《Python 之禅》词频统计

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 50 集：实战二：《Python 之禅》词频统计
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 打开标准库的源码
# 标准库的模块，也是普通的 .py 文件，可以打开来看。导入一个模块以后，__file__，
# 就是它的文件在哪里。import this，会顺便打印整篇《Python 之禅》，
# 这里我们先看最后一行。
# %% [1]
import this

print(this.__file__)

# 把这个文件读出来，一共 28 行。前面一大段，是一个很长的字符串，叫 s。
# %% [2]
from pathlib import Path

code = Path(this.__file__).read_text(encoding="utf-8")
lines = code.splitlines()
print(len(lines))
print(lines[0])
print(lines[2])
print(lines[3])

# 怎么还原？答案，就在这个文件的最后几行里。
# %% [3]
print("\n".join(lines[22:]))

# 逐行读懂
# 65 和 97，是什么？就是大写 A 和小写 a 的编号。所以外面的循环，一次处理大写，
# 一次处理小写。
# %% [4]
print(ord("A"), ord("a"))
print(chr(65), chr(66), chr(65 + 25))

# 自己把密文还原
# 读懂了，就自己写一遍。这次用字典推导式，更短：键和值，和刚才一模一样。
# %% [5]
table = {chr(i + c): chr((i + 13) % 26 + c)
         for c in (65, 97) for i in range(26)}
print(len(table), table["A"], table["n"])

zen = "".join(table.get(ch, ch) for ch in this.s)
print(zen[:98])

# 标准库里，已经有人把这张表做好了，叫 codecs。我们的结果，和它一样，说明写对了。
# %% [6]
import codecs

print(zen == codecs.decode(this.s, "rot13"))

# 拆出单词
# 现在开始统计。第一个想法：全部变成小写，用 split 拆开，看看拆得怎么样。
# %% [7]
words = zen.lower().split()
print(len(words))
print(words[8:16])

# 换成正则表达式：“一个或者更多的字母”，算一个词，标点和空格，自然就把它们隔开了。
# 中间的撇号也算进来，这样 it's 不会被拆成两半。
# %% [8]
import re

words = re.findall(r"[a-z']+", zen.lower())
print(len(words))
print(words[8:16])

# 数次数
# 先用普通的字典，数一遍，第 23 集的写法：原来有几次，没有就算 0，再加 1。
# %% [9]
count = {}
for w in words:
    count[w] = count.get(w, 0) + 1

print(len(count), count["better"], count["is"])

# 一共 143 个词，但是不同的，只有 85 个。再用 Counter，一行就够，结果和自己数的，
# 完全一样。most_common(10)，出现最多的十个。
# %% [10]
from collections import Counter

c = Counter(words)
print(c == count)
c.most_common(10)

# 画一张条形图
# 不用任何别的库，用文字，就能画条形图：一个方块，代表一次，出现几次，就重复几个。{w:>8}，
# 单词占 8 格，靠右，这样后面的方块就对齐了。
# %% [11]
for w, n in c.most_common(10):
    print(f"{w:>8} {"█" * n} {n}")

# 像 is、the、a 这样的词，哪里都有，没有什么意思。可以准备一个集合，把它们去掉，剩下的，
# 才是这篇文章真正关心的。
# %% [12]
skip = {"is", "than", "the", "a", "to", "of",
        "it", "that", "be", "in", "and"}
c2 = Counter(w for w in words if w not in skip)
for w, n in c2.most_common(6):
    print(f"{w:>14} {"█" * n} {n}")

# 深入一层：读得懂的标准库
# 深入一层：想看任何一个标准库函数的源码，不用自己去找文件。标准库的 inspect，
# getsource，直接交出源码。看一个短的：第 38 集用过的 randint，它是
# random 模块里，Random 这个类的方法。
# %% [13]
import inspect
import random

print(inspect.getsource(random.Random.randint))

# 三个常见坑
# 坑二：把生成器用了两遍。第一遍数得好好的，第二遍什么都没有，因为它已经走到头了。要用两遍，
# 就先放进列表。
# %% [14]
gen = (w for w in words)
print(len(Counter(gen)))
print(len(Counter(gen)))

# 练一练
# 先变成集合；按长度从大到小，一样长的，按字母顺序；取前五个。
# %% [15]
sorted(set(words), key=lambda w: (-len(w), w))[:5]
