# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 6 集：数据类型：每一列里装的是什么

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 6 集：数据类型：每一列里装的是什么
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 类型不对，会出什么错
# 来看一张商品表。单价用引号包着，而且鸡蛋写的是“缺货”；库存里，面包没有数；进货日，写成了文字。
# %% [1]
import pandas as pd
df = pd.DataFrame({
    "商品": ["苹果", "牛奶", "面包", "鸡蛋"],
    "单价": ["5.5", "12", "8", "缺货"],
    "库存": [30, 12, None, 48],
    "打折": [True, False, False, True],
    "进货日": ["2026-03-01", "2026-03-02", "2026-03-02", "2026-03-04"],
})
df

# 所以要看 dtypes。单价是 str，文字。文字相加，是把它们接在一起。
# %% [2]
df.dtypes

# 这就是片头的结果：5.5、12、8、缺货，接成了一长串。乘 2 呢？就是重复两遍：12 变成了
# 1212。
# %% [3]
print(df["单价"].sum())
print(df["单价"] * 2)

# 三种转换方法
# 第一种，astype，意思是“当作某种类型”。括号里写想要的类型。整列都规规矩矩的时候，用它。
# 比如把真假变成 1 和 0。
# %% [4]
df["打折"].astype(int)

# 可是单价里有“缺货”，astype(float) 遇到它就报错：文字“缺货”，没法变成小数。
# %% [5]
# df["单价"].astype(float)

# 第二种，pd.to_numeric，专门把文字变成数字。多写一个
# errors="coerce"，coerce 是“强制”的意思：能变的变成数字，变不了的，
# 就变成 NaN。
# %% [6]
pd.to_numeric(df["单价"], errors="coerce")

# 第三种，pd.to_datetime，把文字变成日期。看类型，变成了
# datetime64[us]，us 是微秒，表示时间能精确到微秒。变成日期以后，才能算隔了几天，
# 第 29 集会细讲。
# %% [7]
pd.to_datetime(df["进货日"])

# 整数和缺失值
# 再看库存这一列。30、12、48，本来都是整数，可是类型是 float64，显示成了 30.0。
# %% [8]
df["库存"]

# 想保住整数，pandas 准备了另一种整数：Int64，第一个字母是大写的 I。
# 它旁边多存了一份记录，写明哪个格子是空的。空的格子，显示成 <NA>，它的名字叫 pd.NA，
# 是 not available，没有。30 和 12，还是整数。
# %% [9]
df["库存"].astype("Int64")

# 让 pandas 自己挑类型：convert_dtypes
# 可空的类型，不用一列一列地写。convert_dtypes()，意思是“转换类型”：
# 它看一遍每一列的内容，自己挑一个能装缺失的、最合适的类型。
# %% [10]
df.convert_dtypes().dtypes

# 把整张表改好
# 现在，把整张表一次改好。用第 2 集学过的 assign：等号左边是列名，和原来一样，
# 就会换掉原来的列；右边是转换好的新列。
# %% [11]
goods = df.assign(
    单价=pd.to_numeric(df["单价"], errors="coerce"),
    库存=df["库存"].astype("Int64"),
    进货日=pd.to_datetime(df["进货日"]),
)
goods.dtypes

# 再看类型：单价是小数，库存是整数，进货日是日期。这时候求平均单价，结果才是对的，8.5。
# %% [12]
print(goods["单价"].mean())

# object：什么都能装
# 如果一列里，又有数字，又有文字，会怎样？类型是 object。它的每个格子里，放的是一个
# Python 对象，各管各的。
# %% [13]
mixed = pd.Series([1, "a", 2.5])
mixed

# 按类型挑列
# 列很多的时候，可以按类型挑。select_dtypes，意思是“选择类型”。
# include="number"，只要数字列，整数、小数都算。
# %% [14]
goods.select_dtypes(include="number")

# 反过来，exclude 是“排除”，不要某种类型。这样就剩下了文字、真假和日期。
# %% [15]
goods.select_dtypes(exclude="number")

# 不报错，却不对的坑
# 坑一，小数变整数，是直接去掉小数部分，不是四舍五入。1.9 变成了 1。想四舍五入，先用
# round()，再转换。
# %% [16]
price = pd.Series([1.9, 2.4])
print(price.astype(int))
print(price.round().astype(int))

# 还有一个细节：正好在两个整数中间的，round() 取偶数的那一个。0.5 变成 0，1.5
# 变成 2，2.5 也变成 2，不是 3。这和数学课上的四舍五入，不完全一样。
# %% [17]
print(pd.Series([0.5, 1.5, 2.5]).round().tolist())

# 坑二，文字“False”，变成真假，得到的却是 True。因为规则是：只要不是空的文字，就算
# True。想转对，就直接比较：等于“True”的才是真。
# %% [18]
flag = pd.Series(["True", "False"])
print(flag.astype(bool))
print(flag == "True")

# 坑三，学号 001，变成数字就成了 1，前面的 0 丢了，再也找不回来。学号、邮编、手机号，
# 不用来加减，就应该当文字存。
# %% [19]
pd.Series(["001", "002"]).astype(int)

# 坑四，换成太小的类型，数会变样。200 放不进 int8，结果成了负 56。没有特别的需要，
# 用默认的 int64 就好。
# %% [20]
pd.Series([200, 100]).astype("int8")

# 练一练
# 轮到你了。有一列文字：“12”、“7”、“无”、“30”。第一题：把它变成数字，
# 变不了的记成缺失。第二题：有几个变不了？先暂停，自己写一写。
# %% [21]
x = pd.Series(["12", "7", "无", "30"])

# 第一题：to_numeric，加上 coerce。
# %% [22]
y = pd.to_numeric(x, errors="coerce")
y

# 第二题：isna()，问每个格子“是不是缺失”，得到真假；再用第 3 集的办法，sum()
# 一加，就是个数。答案是 1 个。
# %% [23]
print(y.isna().sum())
