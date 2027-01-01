# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 16 集：分类数据：category

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 16 集：分类数据：category
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 片头
# 衣服的尺码，S、M、L，从小到大排一下。结果排出来，是 L、M、S，大号排在了最前面。
# 终端：
# ```text
# L
# M
# S
# ```
# 问题：排序不对
# 先建一张衣服的销量表。
# %% [1]
import pandas as pd
df = pd.DataFrame({
    "商品": ["T恤", "外套", "裤子", "毛衣", "衬衫"],
    "尺码": ["M", "S", "L", "M", "S"],
    "销量": [30, 12, 25, 18, 20],
})
df

# 按尺码排一下顺序，用 sort_values("尺码")，意思是按这一列的值，从小到大，
# 排所有的行，第 19 集会细讲。结果，L 在最前，S 在最后。
# %% [2]
df.sort_values("尺码")

# category 里面是什么
# 把尺码这一列，用 astype("category")，换成类别。类型变成了 category，
# 最后一行，列出了一共有哪几种：L、M、S。
# %% [3]
c = df["尺码"].astype("category")
c

# 亲眼看一下。.cat，和上一集的 .str 一样，是“当作类别来处理”的意思。
# cat.categories，就是对照表。
# %% [4]
c.cat.categories

# cat.codes，就是那一列编号。1、2、0、1、2，和图上一模一样。类型是 int8，
# 每个编号，只占一个字节。
# %% [5]
c.cat.codes

# 以前学过的操作，照样能用，比如比较、筛选、数个数，写法和文字列一样。
# %% [6]
c.value_counts()

# 给类别规定顺序
# 现在来规定顺序。用 pd.Categorical，它用来造一列类别数据，写三样东西：第一个，
# 是原来的数据；categories=，按从小到大的顺序，写出所有的类别；
# ordered=True，说明这个顺序是有意义的。
# %% [7]
df["尺码"] = pd.Categorical(df["尺码"],
                          categories=["S", "M", "L"],
                          ordered=True)
df["尺码"]

# 再排一次，S、S、M、M、L，对了。
# %% [8]
df.sort_values("尺码")

# 还能比较大小。挑出 M 码以及更大的，写“大于等于 M”。
# %% [9]
df[df["尺码"] >= "M"]

# 也能问最小和最大的，分别是 S 和 L。
# %% [10]
print(df["尺码"].min())
print(df["尺码"].max())

# 顺便说一句，编号也变了。因为对照表的顺序，变成了 S、M、L，所以 M 是 1，S 是 0，L
# 是 2。
# %% [11]
df["尺码"].cat.codes

# 省内存，什么时候用
# category 的第二个好处，是省内存。造一列比较长的数据：四个城市，重复两万五千遍，
# 一共十万行。列表乘以一个数，就是重复多少遍。
# %% [12]
city = pd.Series(["北京", "上海", "广州", "深圳"] * 25000)
print(len(city))

# memory_usage(deep=True)，量一量占了多少内存，单位是字节。deep，
# 是“深入”，文字本身占的地方，也要算进去。文字列，约 140 万字节；换成类别，约 10
# 万字节，只有十四分之一。
# %% [13]
print(city.memory_usage(deep=True))
c2 = city.astype("category")
print(c2.memory_usage(deep=True))

# 那么，是不是所有文字列，都应该换成类别？不是。试一下，十万个各不相同的学号。
# %% [14]
no = pd.Series(range(100000)).astype(str)
print(no.memory_usage(deep=True))
print(no.astype("category").memory_usage(deep=True))

# 增加、删去、重新设定类别
# 类别是一份固定的名单。想把第 0 行，改成 XL，会怎么样？报错了：不能放进一个新的类别，
# 要先把它加到名单里。
# %% [15]
# df.loc[0, "尺码"] = "XL"

# 真的需要 XL，就先用 add_categories，把它加进名单，再赋值。新加的，排在最后，
# 也就是最大的。
# %% [16]
df["尺码"] = df["尺码"].cat.add_categories("XL")
df.loc[0, "尺码"] = "XL"
df["尺码"]

# 反过来，名单里有，数据里却没有的呢？只挑出 S 码的衣服，再数一数。M、L、XL，都还在，
# 只是个数为 0。
# %% [17]
small = df[df["尺码"] == "S"]
small["尺码"].value_counts()

# 不想要，就用 remove_unused_categories()，remove 是去掉，
# unused 是没有用到的。只剩下 S 了。
# %% [18]
s = small["尺码"].cat.remove_unused_categories()
s.value_counts()

# 还有一个，是整份名单重新设定，set_categories。新名单里没有 XL，原来写着 XL
# 的那一格，就变成了缺失值，要小心。
# %% [19]
df["尺码"].cat.set_categories(["S", "M", "L"])

# 常见的坑
# 坑一，类别写漏了，或者写错了。数据里有 L，名单里却没有写，这一格，就变成了缺失值，3.1
# 还会给出一个警告，说以后会直接报错。所以建好以后，用 isna().sum() 查一查。
# %% [20]
x = pd.Categorical(["S", "L", "M"], categories=["S", "M"])
x

# 坑二，没有规定顺序，就不能比较大小。报错说，没有顺序的类别，只能比较相等不相等。
# %% [21]
# c >= "M"

# 坑三，两列类别，名单不同，不能直接比较。两家店的尺码，名单不一样，用双等号比，就报错。
# %% [22]
a = pd.Series(["S", "M"]).astype("category")
b = pd.Series(["S", "L"]).astype("category")
# a == b

# 解决的办法，是让两列用同一份名单，或者先都换回文字，再比较。
# %% [23]
a.astype(str) == b.astype(str)

# 练一练
# 第一题：先规定顺序，差、一般、好；再用 sort_values，加上
# ascending=False，ascending 是“从小到大”，写 False，
# 就是从大到小。
# %% [24]
r = pd.Series(pd.Categorical(["好", "差", "一般", "好"],
                             categories=["差", "一般", "好"],
                             ordered=True))
r.sort_values(ascending=False)
