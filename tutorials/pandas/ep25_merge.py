# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 25 集：合并（上）：按共同的列连起来

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 25 集：合并（上）：按共同的列连起来
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 键，和合并在做什么
# 先建两张表。学生名单，四个人。
# %% [1]
import pandas as pd
stu = pd.DataFrame({
    "学号": [1, 2, 3, 4],
    "姓名": ["小明", "小红", "小刚", "小丽"],
})
stu

# 分数表，四条记录。2 号有两条，数学和语文，3 号、4 号没有考，还有一个 5 号，
# 名单里找不到这个人。
# %% [2]
sco = pd.DataFrame({
    "学号": [1, 2, 2, 5],
    "科目": ["数学", "数学", "语文", "数学"],
    "分数": [92, 85, 90, 70],
})
sco

# merge，左边是 stu，圆括号里是 sco，on="学号"，就是按学号来配。
# %% [3]
stu.merge(sco, on="学号")

# 四种方式：留下谁
# how="left"，左连接：左边的名单，一个都不能少。小刚和小丽，没有成绩，就填上缺失值。
# %% [4]
stu.merge(sco, on="学号", how="left")

# how="right"，右连接，正好相反，右边的成绩，一条不少。5 号没有姓名，空着。
# %% [5]
stu.merge(sco, on="学号", how="right")

# how="outer"，外连接，两边的，全都要，对不上的地方，空着。
# %% [6]
stu.merge(sco, on="学号", how="outer")

# 数一数行数：内连接 3 行，左连接 5 行，右连接 4 行，外连接 6 行。合并以后，
# 先看行数对不对，是最基本的检查。
# %% [7]
for h in ["inner", "left", "right", "outer"]:
    print(h, len(stu.merge(sco, on="学号", how=h)))

# 列名不同，列名重复
# 第一种情况，两边的键，名字不一样，左边叫“学号”，右边叫“编号”。用 left_on 和
# right_on，分别说明。
# %% [8]
s2 = sco.rename(columns={"学号": "编号"})
stu.merge(s2, left_on="学号", right_on="编号")

# 第二种情况，除了键，还有别的同名的列。期中、期末两张表，都有“分数”，pandas 自动加上了
# _x 和 _y，左边的是 x，右边的是 y。
# %% [9]
a = pd.DataFrame({"姓名": ["小明", "小红"], "分数": [92, 85]})
b = pd.DataFrame({"姓名": ["小明", "小红"], "分数": [88, 90]})
a.merge(b, on="姓名")

# 过几天，谁还记得 x 是哪一个？用 suffixes，后缀，自己写清楚。
# %% [10]
a.merge(b, on="姓名", suffixes=("_期中", "_期末"))

# 想知道每一行，是从哪边来的，加上 indicator=True，indicator 是“指示”，
# 多出一列 _merge。both，两边都有；left_only，只有左边有；
# right_only，只有右边有。
# %% [11]
stu.merge(sco, on="学号", how="outer", indicator=True)

# 例子：订单配上价格
# 小店有两张表。订单，记着商品和数量；价目表，记着每种商品的单价。
# %% [12]
order = pd.DataFrame({"订单": [101, 102, 103, 104],
                      "商品": ["苹果", "牛奶", "苹果", "鸡蛋"],
                      "数量": [10, 2, 4, 1]})
price = pd.DataFrame({"商品": ["苹果", "牛奶", "面包"],
                      "单价": [5, 12, 8]})
order

# 要算每一笔的金额。订单是主表，一笔都不能丢，所以用左连接，再加一列，数量乘单价，用第 8 集的
# pd.col。
# %% [13]
r = order.merge(price, on="商品", how="left")
r = r.assign(金额=pd.col("数量") * pd.col("单价"))
r

# 所以，合并以后，顺手查一下，有没有没配上的。这里就查出了鸡蛋。
# %% [14]
r[r["单价"].isna()]

# 三张表，怎么合并？一次合并两张，连着写就行。给订单加上顾客号，再来一张顾客表，想把姓名也带进来。
# %% [15]
order["顾客号"] = [1, 2, 1, 3]
cust = pd.DataFrame({"顾客号": [1, 2, 3],
                     "姓名": ["小明", "小红", "小刚"]})
(order
 .merge(price, on="商品", how="left")
 .merge(cust, on="顾客号", how="left"))

# 如果只是查一列，第 14 集的 map，也能做：把价目表，变成“商品对单价”的一列，交给
# map。
# %% [16]
order["商品"].map(price.set_index("商品")["单价"])

# 常见的坑
# 坑一，键的类型不一样。一边的学号是数字，另一边的是文字，报错，提醒你，整数和文字，没法配对。
# 先用 astype，统一类型。
# %% [17]
t = pd.DataFrame({"学号": ["1", "2"], "城市": ["北京", "上海"]})
# stu.merge(t, on="学号")

# 坑三，不写 on。不写的时候，它拿所有同名的列，一起当键。期中、期末的例子，姓名和分数都要相等，
# 结果一行也没有。所以，on 一定要写出来。
# %% [18]
a.merge(b)

# 练一练
# 第一题：左连接，加上 indicator，再挑出“只有左边有”的。小刚和小丽。
# %% [19]
m = stu.merge(sco, on="学号", how="left", indicator=True)
m.loc[m["_merge"] == "left_only", "姓名"]

# 第二题：先分组，求每个学号的平均分，一人一行，再用名单，左连接。
# %% [20]
avg = sco.groupby("学号", as_index=False)["分数"].mean()
stu.merge(avg, on="学号", how="left")
