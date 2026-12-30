# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 19 集：列表（下）：列表在内存里怎么存，为什么有的操作快有的慢

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 19 集：列表（下）：列表在内存里怎么存，
# 为什么有的操作快有的慢
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 实测：末尾和开头
# 先认识一个计时工具：标准库的 timeit。第一个参数，是要测的代码，写成字符串；第二个，
# 是测之前先做的准备，不算进时间里；number 是运行多少次。它交出一共用了多少秒。
# %% [1]
import timeit

ready = "big = list(range(100_000))"
print(timeit.timeit("big.pop()", ready, number=1000))
print(timeit.timeit("big.pop(0)", ready, number=1000))

# 再换一个大小试试：列表变成原来的十倍，一百万个。从末尾删，时间差不多；从开头删，慢了大约十倍，
# 甚至更多。
# %% [2]
ready = "big = list(range(1_000_000))"
print(timeit.timeit("big.pop()", ready, number=1000))
print(timeit.timeit("big.pop(0)", ready, number=1000))

# 一点数学：大 O 记号
# in 也是 O(n)。要从头开始，一个一个比较。找开头的 5，马上就找到；找末尾的 99999，
# 要比较十万次。
# %% [3]
ready = "big = list(range(100_000))"
print(timeit.timeit("5 in big", ready, number=1000))
print(timeit.timeit("99_999 in big", ready, number=1000))

# 深入一层：预留空间
# 深入一层：在末尾添加，真的永远不用挪吗？边添加，边看大小：每次加一个，打印列表占多少字节。
# %% [4]
import sys

nums = []
print(0, sys.getsizeof(nums))
for i in range(1, 21):
    nums.append(i)
    if i in (1, 4, 5, 9, 17):
        print(i, sys.getsizeof(nums))

# 验证一下：添加十万个和一百万个，个数是十倍，总时间也大约是十倍，说明平均每一个的时间，没有变。
# %% [5]
code = """nums = []
for i in range(n):
    nums.append(i)"""
print(timeit.timeit(code, "n = 100_000", number=5))
print(timeit.timeit(code, "n = 1_000_000", number=5))

# 排序：什么叫稳定
# 最后看排序。这里有四个学生，小红和小刚的成绩一样，都是 92。按成绩排好以后，
# 小红还是在小刚前面，和原来的先后一样。
# %% [6]
records = [("小明", 85), ("小红", 92), ("小刚", 92), ("小丽", 78)]
sorted(records, key=lambda r: r[1])

# 试一下：同样十万个数，打乱的，和已经排好的，相差十几倍以上。random.shuffle
# 的作用，是把列表打乱。
# %% [7]
ready = """import random
data = list(range(100_000))
random.shuffle(data)"""
print(timeit.timeit("sorted(data)", ready, number=10))
print(timeit.timeit("sorted(data)", "data = list(range(100_000))", number=10))
