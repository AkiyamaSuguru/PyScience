# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 40 集：回望设计哲学（下）：pandas 的位置与下一步

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 40 集：回望设计哲学（下）：pandas
# 的位置与下一步
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 和别的工具的关系
# 数据库的语言，是 SQL。你会发现，很多想法，是相通的。同一个问题：每个城市，一共卖了多少？
# 先存进一个临时的数据库，:memory:，意思是，只放在内存里，不写文件。
# %% [1]
import sqlite3
import pandas as pd
t = pd.DataFrame({"城市": ["北京", "上海", "北京", "广州"],
                  "金额": [10, 20, 30, 40]})
con = sqlite3.connect(":memory:")
t.to_sql("sale", con, index=False)

# SQL 的写法：SELECT，要哪些列；SUM，求和；AS，起个名字；FROM，从哪张表；
# GROUP BY，按什么分组。
# %% [2]
sql = """
SELECT 城市, SUM(金额) AS 合计
FROM sale
GROUP BY 城市
"""
pd.read_sql(sql, con)

# 再看 pandas 的写法，按城市分组，取金额，求和，groupby，连名字都一样。学会了一个，
# 另一个，就不难了。
# %% [3]
t.groupby("城市", as_index=False).agg(合计=("金额", "sum"))

# pandas 3 改了什么
# 第一，文字，有了自己的类型，str。以前，文字列显示 object。所以，旧代码里，
# 如果用“是不是 object”，来判断文字列，就不灵了。
# %% [4]
name = pd.Series(["小明", "小红"])
print(name.dtype)
print(name.dtype == object)

# 第三，时间的精度，默认从纳秒，变成了微秒。方括号里的 us，就是微秒，一微秒，是一百万分之一秒。
# 平时没有影响，可是，如果有人把时间，直接转成整数，结果会小一千倍。
# %% [5]
print(pd.to_datetime(["2026-01-01"]).dtype)

# 第四，多了一种新写法，pd.col，第 8 集和第 9 集用过。用列名，直接写公式，比
# lambda，更容易读。
# %% [6]
t.assign(税=pd.col("金额") * 0.1)

# 还有一些旧名字，被去掉了，写了就报错。看三个，最常见的。fillna，不能再写 method，
# 直接用 ffill，用前一个值填。
# %% [7]
# pd.Series([1, None, 3]).fillna(method="ffill")

# 时间的频率，M，要写成 ME，month end，月末。这一次，报错信息，直接告诉了你，
# 应该写什么。
# %% [8]
# pd.date_range("2026-01-01", periods=3, freq="M")

# append，也没有了，用 pd.concat，第 24 集讲过。所以，看到报错，不要慌，
# 先读最后一行，它常常就是答案。
# %% [9]
# t.append(t)

# 怎样读官方文档
# 这个系列，讲了最常用的工具，可是，pandas 还有很多，没有讲到。以后，要靠你自己查。
# 最快的办法，就在笔记本里：名字后面，加一个问号，不要写括号，运行，就会显示说明。
# %% [10]
# t.nlargest?  # 笔记本专用命令，在 Jupyter 里运行

# 来看一段真的。每个函数的说明，都存在 __doc__ 里，是一段文字。取出，从
# Parameters 开始的一段。
# %% [11]
text = pd.DataFrame.nlargest.__doc__
start = text.index("Parameters")
print(text[start:start + 141])

# 练一练
# 第一题：applymap，改成 map；method 等于 bfill，改成直接调用
# bfill()，用后一个值填；大写的 H，改成小写的 h，小时。
# %% [12]
print(t.map(str).iloc[0].tolist())
print(pd.Series([None, 2, 3]).bfill().tolist())
print(pd.date_range("2026-01-01", periods=2, freq="h"))

# 第二题：文档说，第一个参数，是几行，第二个，是按哪一列。
# %% [13]
t.nlargest(2, "金额")
