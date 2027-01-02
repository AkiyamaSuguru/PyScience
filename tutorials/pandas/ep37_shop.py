# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 37 集：实战二：小店三个月的销售分析

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 37 集：实战二：小店三个月的销售分析
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 准备三张表
# 第一张，商品表，四种商品，写着售价，和成本。
# %% [1]
import numpy as np
import pandas as pd
goods = pd.DataFrame({
    "商品": ["苹果", "牛奶", "面包", "咖啡"],
    "售价": [6, 12, 8, 20],
    "成本": [4, 9, 4, 11],
})
goods

# 第二张，顾客表，四十位顾客，编号从 1 到 40。每个人的城市，用随机数，从三个城市里挑。
# 种子是 3，所以，你运行出来的，和我的一样。
# %% [2]
rng = np.random.default_rng(3)
cust = pd.DataFrame({
    "顾客号": range(1, 41),
    "城市": rng.choice(["北京", "上海", "广州"], 40),
})
cust["城市"].value_counts()

# 第三张，订单表，三百笔。日期，从三个月里挑。为了像真的一样，让周末被挑中的机会，是平日的两倍：
# weight，是权重，周末写 2，平日写 1；p，是每一天被挑中的概率，所有权重，除以它们的和，
# 加起来正好是 1。
# %% [3]
days = pd.date_range("2026-01-01", "2026-03-31")
weight = np.where(days.day_of_week >= 5, 2, 1)
order = pd.DataFrame({
    "日期": rng.choice(days, 300, p=weight / weight.sum()),
    "顾客号": rng.integers(1, 41, 300),
    "商品": rng.choice(goods["商品"], 300, p=[0.4, 0.3, 0.2, 0.1]),
    "数量": rng.integers(1, 6, 300),
}).sort_values("日期", ignore_index=True)
order.head(3)

# 合并，并核对
# 订单表里，没有价格，也没有城市。所以，用左连接，把商品表和顾客表，依次接上来，第 25 集讲过。
# 再加上第 26 集的 validate，写上“多对一”：很多笔订单，对应一种商品，
# 如果商品表里有重复，就会报错。
# %% [4]
t = (order
     .merge(goods, on="商品", how="left",
            validate="many_to_one")
     .merge(cust, on="顾客号", how="left",
            validate="many_to_one"))
print(len(order), len(t), t.isna().sum().sum())

# 再算两列：销售额，等于数量乘售价；利润，等于数量，乘以售价减成本。
# %% [5]
t["销售额"] = t["数量"] * t["售价"]
t["利润"] = t["数量"] * (t["售价"] - t["成本"])
t.head(3)

# 三个月，一共卖了 8420 元，赚了 3048 元。用另一条路，再算一遍总额：直接把售价，
# 查到订单上，第 25 集的 map 写法。两个数一样，合并就放心了。
# %% [6]
print(t["销售额"].sum(), t["利润"].sum())
price = order["商品"].map(goods.set_index("商品")["售价"])
print((order["数量"] * price).sum())

# 问题一：哪种商品最赚钱
# 顺便，把件数、销售额，也算出来，放在一起比较。再加一列，利润率，等于利润除以销售额：卖一块钱，
# 能赚几毛。
# %% [7]
q1 = t.groupby("商品").agg(
    件数=("数量", "sum"),
    销售额=("销售额", "sum"),
    利润=("利润", "sum"),
)
q1["利润率"] = (q1["利润"] / q1["销售额"]).round(2)
q1.sort_values("利润", ascending=False)

# 问题二：哪个城市增长最快
# “增长”，要比较两个时间。所以，行是城市，列是月份，中间是销售额，用透视表。月份，用
# .dt.month 取出来，直接放在 columns 上。
# %% [8]
m = t.pivot_table(index="城市", columns=t["日期"].dt.month,
                  values="销售额", aggfunc="sum")
m["三月比一月"] = (m[3] / m[1] - 1).round(2)
m.sort_values("三月比一月", ascending=False)

# 问题三：周末更好卖吗
# 所以分两步。第一步，先算出每一天的销售额，用重采样，没有订单的那天，就是 0。第二步，
# 再分成平日，和周末，求平均。
# %% [9]
day = t.set_index("日期")["销售额"].resample("D").sum()
kind = np.where(day.index.day_of_week >= 5, "周末", "平日")
day.groupby(kind).agg(["size", "sum", "mean"]).round(1)

# 那么，是周末的人更多，还是每个人买得更多？再看每一笔订单，平均多少钱。平日 28.8，周末
# 27.2，差不多。所以，是来的人多了，不是每个人买得多了。
# %% [10]
is_weekend = t["日期"].dt.day_of_week >= 5
t.groupby(is_weekend)["销售额"].agg(["size", "mean"]).round(1)

# 问题四：顾客分几档
# 先算出，每位顾客，一共花了多少。再用 pd.cut，按金额分成三档，第 19 集讲过。200
# 以下，普通；200 到 400，常客；400 以上，大客户。float("inf")，是无穷大，
# 意思是，上面不封顶。
# %% [11]
c = t.groupby("顾客号")["销售额"].sum()
level = pd.cut(c, [0, 200, 400, float("inf")],
               labels=["普通", "常客", "大客户"])
q4 = c.groupby(level).agg(人数="size", 总额="sum")
q4["占比"] = (q4["总额"] / q4["总额"].sum()).round(2)
q4

# 问题五：一页图
# 最后，把四个结论，画在一页上。plt.subplots(2, 2)，两行两列，四个空位；字体，
# 换成你电脑上有的中文字体，第 33 集讲过；axes[0, 0]，是第一行，第一列。
# %% [12]
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = "Noto Sans CJK SC"
plt.rcParams["font.size"] = 14
fig, axes = plt.subplots(2, 2, figsize=(13, 8))
q1[["销售额", "利润"]].plot.bar(ax=axes[0, 0], rot=0,
                             title="销售额最高的，不是最赚钱的")
m[[1, 2, 3]].T.plot(ax=axes[0, 1], title="三个城市，每月销售额")
day.groupby(kind).mean().plot.bar(ax=axes[1, 0], rot=0,
                                  title="周末每天的销售额，是平日的两倍")
q4["占比"].plot.bar(ax=axes[1, 1], rot=0,
                  title="5 位大客户，占四分之一")
fig.tight_layout()

# 练一练
# 第一题：做一张透视表，行是城市，列是商品，中间是利润，再用 idxmax(axis=1)，
# 横着看，每一行里，最大的是哪一列。
# %% [13]
p = t.pivot_table(index="城市", columns="商品",
                  values="利润", aggfunc="sum")
print(p)
print(p.idxmax(axis=1))

# 第二题：按周重采样，求和，再找最大的。名字，是这一周结束的星期日，3 月 1 号。
# %% [14]
week = t.resample("W", on="日期")["销售额"].sum()
print(week.idxmax(), week.max())
