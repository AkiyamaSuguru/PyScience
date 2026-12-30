# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 16 集：函数（下）：函数也能当数据用——高阶函数、lambda 与递归

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 16 集：函数（下）：
# 函数也能当数据用——高阶函数、lambda 与递归
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 函数也是对象
# 第 3 集说过，每个值都是对象，函数也不例外：它有身份，有类型，也有自己的属性。
# __name__ 是它的名字，__doc__ 是它的说明，就是上上集写的文档字符串。
# %% [1]
def shout(text):
    """变成大写，再加一个感叹号。"""
    return text.upper() + "!"

print(type(shout))
print(shout.__name__)
print(shout.__doc__)

# 既然是对象，就可以给它再贴一个标签。注意这里不写括号：写括号是调用，不写括号，说的是函数本身。
# f 和 len，指的是同一个函数。
# %% [2]
f = len
print(f("abc"))
print(f is len)

# 函数还能放进列表，再用 for 一个一个取出来调用。三个函数，用在同一个字符串上。
# %% [3]
text = "Python"
for func in [len, shout, sorted]:
    print(func(text))

# 把函数当参数：sorted 与 key
# 最常用的高阶函数，就是 sorted。先看普通的用法：从小到大排好，返回一个新列表，
# 原来的列表没有变。
# %% [4]
scores = [85, 92, 78]
print(sorted(scores))
print(sorted(scores, reverse=True))
print(scores)

# 现在来了更实际的数据：每个学生，是一个名字和一个成绩，放在元组里。直接排序，
# 会先按名字的字符编号排，不是我们想要的。
# %% [5]
records = [("小明", 85), ("小红", 92), ("小刚", 78)]
sorted(records)

# 怎么告诉它，“请按成绩排”？key 参数，接收一个函数。排序之前，先对每个元素调用这个函数，
# 再按得到的结果来比较。
# %% [6]
def get_score(record):
    return record[1]

sorted(records, key=get_score)

# max 和 min 也有 key。找最高分的学生，返回的是整个元组，不只是分数。
# %% [7]
print(max(records, key=get_score))
print(min(records, key=get_score))

# lambda：一行的小函数
# get_score 这么短，只用一次，还要专门起个名字，有点麻烦。lambda
# 可以当场写一个小函数：lambda 后面是参数，冒号后面是一个表达式，它的值就是返回值。
# %% [8]
sorted(records, key=lambda r: r[1])

# 换一个条件，只要改冒号后面的部分。按名字的长度排，按成绩从高到低排，在前面加一个负号就行。
# %% [9]
words = ["banana", "fig", "cherry", "kiwi"]
print(sorted(words, key=len))
print(sorted(records, key=lambda r: -r[1]))

# 深入一层：递归
# 写成代码，几乎就是照抄这句话。最重要的是这两行，停止条件：到 1 就不再调用自己。否则，
# 就把问题交给“小一号的自己”。
# %% [10]
def factorial(n):
    if n == 1:
        return 1
    return n * factorial(n - 1)

factorial(4)

# 也可以让程序自己讲出来。进入时打印一行，算完时再打印一行，前面的空格，按层数增加。先一层层进去，
# 再一层层出来。
# %% [11]
def factorial(n, depth=0):
    space = "    " * depth
    print(f"{space}进入 n={n}")
    result = 1 if n == 1 else n * factorial(n - 1, depth + 1)
    print(f"{space}交出 {result}")
    return result

x = factorial(3)

# 递归真正有用的地方
# 阶乘其实用循环也能写。递归真正擅长的，是层层嵌套的东西。比如这个列表，里面有列表，里面还有列表，
# 不知道有多少层。
# %% [12]
nested = [1, [2, [3, 4]], 5]
len(nested)

# 想把所有的数加起来，用普通的 for 循环，不好写，因为不知道要套几层。用递归来想：遇到数字，
# 直接加上；遇到列表，就交给“同样的自己”去加。
# %% [13]
def deep_sum(items):
    total = 0
    for x in items:
        if isinstance(x, list):
            total += deep_sum(x)
        else:
            total += x
    return total

deep_sum(nested)

# 三个常见坑
# 坑一：忘了停止条件。它会一直调用下去，盘子越堆越高，最后报 RecursionError：
# 超过了最大的递归深度。
# %% [14]
def forever(n):
    return forever(n + 1)

# forever(0)

# 这个上限，默认是 1000 层，可以用 sys.getrecursionlimit 查看。
# 它是一种保护，免得把内存用光。
# %% [15]
import sys
sys.getrecursionlimit()

# 坑二：层数很深的问题，也用递归。比如从 1 加到 5000，每个数一层，就超过上限了。
# 这种一条线走到底的，用循环更好：又快，又不占层数。
# %% [16]
total = 0
for i in range(1, 5001):
    total += i
total

# 坑三：key 后面写成了调用。多了一对括号，就变成“马上运行”，少了参数，直接报错。记住：
# 交出函数，不写括号。
# %% [17]
# sorted(records, key=get_score())

# 练一练
# 答案是这样。sorted 负责排好，enumerate 负责编号，从 1 开始，
# 再用元组拆成名字和成绩。
# %% [18]
best = sorted(records, key=lambda r: r[1], reverse=True)
for i, (name, score) in enumerate(best, start=1):
    print(i, name, score)
