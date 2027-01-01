# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 19 集：排序、排名与分箱

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 19 集：排序、排名与分箱
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 排序
# 这是六个人的成绩。注意，小明和小丽，总分都是 259，小军数学缺考。
# %% [1]
import pandas as pd
df = pd.DataFrame({
    "班级": ["一班", "二班", "一班", "二班", "一班", "二班"],
    "数学": [92, 85, 58, 78, 95, None],
    "总分": [259, 267, 199, 259, 260, 180],
}, index=["小明", "小红", "小刚", "小丽", "小华", "小军"])
df

# sort_values，sort 是“排序”，values 是“值”：按某一列的值，排所有的行。
# 默认从小到大，ascending=False，就是从大到小。第一个参数的全名是 by，“按照”，
# 平时省略不写。
# %% [2]
df.sort_values("总分", ascending=False)

# 两个人总分一样，谁在前面？可以再加一个条件：总分相同，就比数学。写成列表，先按第一个排，
# 第一个一样的，再按第二个排。
# %% [3]
df.sort_values(["总分", "数学"], ascending=[False, False])

# 每一列，可以有自己的方向。先按班级，从小到大，让同一个班的排在一起，再在班级里面，按总分，
# 从大到小。
# %% [4]
df.sort_values(["班级", "总分"], ascending=[True, False])

# 缺失的怎么排？不管从大到小，还是从小到大，缺失值默认都放在最后。想放到最前面，方便检查，写
# na_position="first"，position 是“位置”。
# %% [5]
df.sort_values("数学", na_position="first")

# 不按值，按行标签排，用 sort_index。中文的标签，是按字的编码排的，不是按拼音，
# 看起来会有点乱。它更常用在日期、编号这样的标签上。
# %% [6]
df.sort_index()

# 自己规定顺序
# 有些顺序，电脑不知道。这是一家店的客流，按星期排，结果是周一、周三、周二、周五，不对。
# %% [7]
w = pd.DataFrame({"星期": ["周三", "周一", "周五", "周二"],
                  "客流": [30, 50, 80, 40]})
w.sort_values("星期")

# 第 16 集讲过一种办法，把它变成有顺序的类别。还有一种，是 key= 参数，钥匙，
# 意思是“排序的依据”。先写一个字典，把每个星期，翻译成数字。
# %% [8]
order = {"周一": 1, "周二": 2, "周三": 3, "周五": 5}
w.sort_values("星期", key=lambda s: s.map(order))

# 直接取前几名
# 只想要前三名，不用先排序，再取开头。nlargest(3, "总分")，n 个最大的，一步到位。
# %% [9]
df.nlargest(3, "总分")

# 加上 keep="all"，把并列的，都留下。这样，前三名，就有四个人。
# %% [10]
df.nlargest(3, "总分", keep="all")

# 最小的几个，是 nsmallest，用法一样。比如找出最需要帮助的两个人。
# %% [11]
df.nsmallest(2, "总分")

# 排名次：rank
# 排序，是改变行的位置；排名，是不动位置，给每个人一个数字。用 rank，名次，同样写上
# ascending=False，分数最高的，是第一名。
# %% [12]
df["总分"].rank(ascending=False)

# 并列怎么算，由参数 method，方法，来决定，常用的有四种。把它们放在一张表里，比较一下。第
# 4 集讲过，用字典，把几列拼成一张表。
# %% [13]
t = df["总分"]
pd.DataFrame({
    "总分": t,
    "average": t.rank(ascending=False),
    "min": t.rank(ascending=False, method="min"),
    "dense": t.rank(ascending=False, method="dense"),
    "first": t.rank(ascending=False, method="first"),
}).sort_values("总分", ascending=False)

# 名次总是小数，因为可能有 3.5，也可能有缺失。缺考的人，没有名次，结果还是缺失。
# %% [14]
df["数学"].rank(ascending=False, method="min")

# 分箱：cut
# 分箱，就是把连续的数，分到几个箱子里。箱子的英文是 bin。pd.cut，cut 是“切”，
# 给它一列数，和切的位置：0、60、80、100。
# %% [15]
pd.cut(df["数学"], [0, 60, 80, 100])

# 问题来了：60 分，在哪一段？在 0 到 60 这一段，因为右边包含。如果这一段叫不及格，那
# 60 分就成了不及格，冤枉人了。
# %% [16]
x = pd.Series([59, 60, 80, 100])
pd.cut(x, [0, 60, 80, 100])

# 加上 right=False，右边不包含，左边包含，变成“左闭右开”。60，进了 60 到
# 80 这一段，对了。可是 100 分，变成了缺失，因为最后一段，也不包含右边的 100。
# %% [17]
pd.cut(x, [0, 60, 80, 100], right=False)

# 所以，最后一个切点，写大一点，101。再用 labels，给三段起名字。现在，59 不及格，
# 60 及格，80 和 100，都是优秀。
# %% [18]
pd.cut(x, [0, 60, 80, 101], right=False,
       labels=["不及格", "及格", "优秀"])

# 存到表里，再数一数，每一档几个人。优秀三个，及格一个，不及格一个，缺考的那一位，没有算进去。
# %% [19]
df["等级"] = pd.cut(df["数学"], [0, 60, 80, 101], right=False,
                  labels=["不及格", "及格", "优秀"])
df["等级"].value_counts()

# 按人数平分：qcut
# cut，按分数线分，每一档的人数，可能差很多。有时候想要的，是人数一样多：前三分之一，
# 中间三分之一，后三分之一。用 pd.qcut，q 是 quantile，上一集讲的分位数。
# %% [20]
pd.qcut(df["总分"], 3, labels=["低", "中", "高"])

# 给它的，不是切点，而是份数，3。六个人，每一档正好两个。
# %% [21]
q = pd.qcut(df["总分"], 3, labels=["低", "中", "高"])
q.value_counts()

# 常见的坑
# 坑一，排序以后，行标签是跟着走的。用 iloc[0]，取到的是排在第一的小红；用
# loc["小明"]，还是小明自己，位置变了也没关系。
# %% [22]
r = df.sort_values("总分", ascending=False)
print(r["总分"].iloc[0])
print(r["总分"].loc["小明"])

# 坑二，想把排好的名次，直接写回原来的表，不用担心顺序，因为赋值的时候，会按标签对齐，
# 每个人拿到的，都是自己的名次。
# %% [23]
df["名次"] = df["总分"].rank(ascending=False, method="min")
df[["总分", "名次"]]

# 坑三，很多人分数一样的时候，qcut 会报错。六个人，有四个都是 1 分，
# 没法分成人数相等的三份，报错说，切点重复了。
# %% [24]
y = pd.Series([1, 1, 1, 1, 5, 6])
# pd.qcut(y, 3)

# 按提示，加上 duplicates="drop"，把重复的切点去掉，三份，就变成了两份。
# %% [25]
pd.qcut(y, 3, duplicates="drop").value_counts()

# 练一练
# 第一题：两列，方向不同。缺考的小军，在二班的最后。
# %% [26]
r = df.sort_values(["班级", "数学"], ascending=[True, False])
r[["班级", "数学"]]

# 第二题：250 分正好，应该是 A，所以左边包含，写 right=False；标签从小到大写，
# C、B、A；最后的切点，写满分 300 再加 1。
# %% [27]
pd.cut(df["总分"], [0, 200, 250, 301], right=False,
       labels=["C", "B", "A"])
