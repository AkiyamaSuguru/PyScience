# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 20 集：用自己的函数：map、apply 与 pipe

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 20 集：用自己的函数：map、apply 与
# pipe
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# map：一格一格
# 先建一张成绩表，三个人，三科。
# %% [1]
import pandas as pd
df = pd.DataFrame({
    "语文": [88, 92, 75],
    "数学": [92, 85, 58],
    "英语": [79, 90, 66],
}, index=["小明", "小红", "小刚"])
df

# 再写函数。x，是一个分数。90 以上，返回优秀；60 以上，返回及格；剩下的，返回不及格。
# 先拿一个数，试一试。
# %% [2]
def level(x):
    if x >= 90:
        return "优秀"
    if x >= 60:
        return "及格"
    return "不及格"

level(92)

# 用到一整列。第 14 集的 map，接收的是字典，它也可以接收函数。数学那一列，每一格，
# 都经过一次 level。
# %% [3]
df["数学"].map(level)

# 整张表，也有 map。九个格子，每一个都变成了等级。
# %% [4]
df.map(level)

# 旧教程里写的 applymap，就是它原来的名字，在 pandas 3 里已经去掉了，会报错。
# %% [5]
# df.applymap(level)

# 函数很短，可以直接写 lambda，第 9 集讲过。每一格加 5 分。不过，这样的加法，直接写
# df + 5 就行，又短又快。
# %% [6]
df.map(lambda x: x + 5)

# apply：一列，或一行
# map 一次只看见一格，没办法比较几个数。想算每一科，最高分和最低分差多少，函数就要看见一整列。
# 这时候用 apply。
# %% [7]
def spread(s):
    return s.max() - s.min()

df.apply(spread)

# 它到底每次拿到了什么？写一个函数，把拿到的东西打印出来。type(s).__name__，
# 是它的类型的名字，s.name，是这一列的名字。
# %% [8]
def look(s):
    print(type(s).__name__, s.name, s.tolist())
    return s.sum()

df.apply(look)

# 写上 axis=1，再看。这回，每次拿到的是一行，name 是姓名，里面是这个人的三科成绩。
# %% [9]
df.apply(look, axis=1)

# 按行处理，最适合“要同时看几列，才能决定”的规则。比如给每个人写一句评语：row.name
# 是姓名，row.idxmax() 是分数最高的科目。
# %% [10]
def note(row):
    return f"{row.name}最好的一科是{row.idxmax()}"

df.apply(note, axis=1)

# 返回的是什么，决定结果的样子
# 如果每次返回一个 Series，结果就拼成一张表。这个函数，返回两个数，并给它们起了名字：
# 最低、最高。
# %% [11]
def two(s):
    return pd.Series({"最低": s.min(), "最高": s.max()})

df.apply(two)

# 函数还需要别的参数，怎么传？写在 apply 的后面。这里的 n=5，会原样交给函数。
# %% [12]
def over(s, n):
    return (s > s.mean() + n).sum()

df.apply(over, n=5)

# 比速度：什么时候不用
# apply 很灵活，可是很慢。用一万行的数据，比一比。先造数据，用 NumPy 的随机数。
# %% [13]
import numpy as np
rng = np.random.default_rng(0)
big = pd.DataFrame({
    "a": rng.integers(0, 100, 10000),
    "b": rng.integers(0, 100, 10000),
})
big.head(3)

# 任务是，两列相加。第一种，用 apply，一行一行地加。%timeit，是笔记本的计时命令，
# 反复运行很多次，给出平均的时间。
# %% [14]
# %timeit big.apply(lambda r: r["a"] + r["b"], axis=1)  # 笔记本专用命令，在 Jupyter 里运行

# 第二种，整列直接相加。
# %% [15]
# %timeit big["a"] + big["b"]  # 笔记本专用命令，在 Jupyter 里运行

# pipe：把步骤串起来
# 最后一个，pipe，管道。处理数据，常常有好几个步骤，每一步，写成一个函数，接收一张表，
# 返回一张新表。
# %% [16]
def add_total(d):
    return d.assign(总分=d.sum(axis=1))

def top(d, n):
    return d.nlargest(n, "总分")

# 直接套着写，要从里往外读，步骤一多，就看不清了。用 pipe，从左往右，一步接一步：先加总分，
# 再取前两名。
# %% [17]
top(add_total(df), 2)

# %% [18]
df.pipe(add_total).pipe(top, 2)

# 步骤多的时候，用圆括号把整句包起来，就可以一步写一行。自己的函数，和 pandas 的方法，
# 可以混着写。
# %% [19]
(df
 .pipe(add_total)
 .sort_values("总分", ascending=False)
 .pipe(top, 1))

# 常见的坑
# 坑一，该用 map 的时候，用了 apply。level 里的 if，只能判断一个数，
# apply 却给了它一整列，就会报错：一列真假，没法当成一个真假。
# %% [20]
# df.apply(level)

# 坑二，缺失值，会被悄悄地分错类。缺失值和谁比较，都是假，所以一路走到最后，变成了“不及格”，
# 其实是没有成绩。
# %% [21]
s = pd.Series([95, None])
s.map(level)

# 加上 na_action="ignore"，遇到缺失，就跳过，保持缺失。
# %% [22]
s.map(level, na_action="ignore")

# 坑三，忘记写 return。函数没有返回值，结果就全是 None，以后看到一整列 None，
# 先检查这里。
# %% [23]
def bad(x):
    x + 5

df["数学"].map(bad)

# 练一练
# 第一题：每次拿到一行，所以是 axis=1；比较以后，加起来，就是个数。
# %% [24]
df.apply(lambda r: (r >= 85).sum(), axis=1)

# 第二题：整张表直接比较，再横着加。更短，也更快，结果一样。
# %% [25]
(df >= 85).sum(axis=1)
