# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 33 集：画图：一行代码看数据

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 33 集：画图：一行代码看数据
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 先问问题，再选图
# 先准备数据，六个人的成绩，姓名做标签。
# %% [1]
import pandas as pd
df = pd.DataFrame({
    "语文": [88, 92, 75, 80, 95, 68],
    "数学": [92, 85, 58, 78, 96, 72],
    "班级": ["一班", "二班", "一班", "三班", "二班", "三班"],
}, index=["小明", "小红", "小刚", "小丽", "小华", "小军"])
df

# 画之前，先解决一个问题：中文。Matplotlib 默认的字体里，没有汉字，画出来，
# 就是一个个小方块。所以先导入它，习惯上，简写成 plt，再用 rcParams，
# 它是所有的默认设置，把字体，换成有汉字的；顺便把字号，调大一点。
# %% [2]
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = "Noto Sans CJK SC"
plt.rcParams["font.size"] = 14
days = pd.date_range("2026-01-29", periods=8)
s = pd.Series([100, 120, 90, 110, 130, 80, 95, 105],
              index=days, name="销售额")
ax = s.plot(title="每日销售额")

# 不知道装了哪些？这一行，列出所有字体的名字，挑一个中文的就行。这里只看名字里带 CJK SC
# 的前三个，CJK，是中日韩，SC，是简体中文。
# %% [3]
from matplotlib import font_manager
names = font_manager.get_font_names()
print(sorted(x for x in names if "CJK SC" in x)[:3])

# 还有一个小问题，有的中文字体，负号也会变成方块，加上这一行，就好了。
# %% [4]
plt.rcParams["axes.unicode_minus"] = False

# 折线图与柱状图
# 一张表，有几列，就画几条线，还自动加上图例，说明哪条线是哪一列。把原来的数，和上一集的三天平均，
# 画在一起，忽高忽低的，是原来的数；平缓的，是三天平均。
# %% [5]
t = pd.DataFrame({"销售额": s,
                  "3天平均": s.rolling(3).mean()})
ax = t.plot(style=["o--", "-"])

# 柱状图，plot.bar，用来比大小。rot=0，rot 是 rotation，旋转，
# 让名字横着写，默认是竖着的。看结果：横轴，还是标签，也就是姓名；每个人，两根柱子，一科一根。
# %% [6]
ax = df[["语文", "数学"]].plot.bar(rot=0)

# 分组以后的结果，也可以直接画，每班的数学平均分，算完，后面接着写 plot.barh，h 是
# horizontal，水平的，横着的柱子，名字长的时候，用横的更清楚。
# %% [7]
ax = df.groupby("班级")["数学"].mean().plot.barh()

# 直方图、散点图、箱线图
# 第三种，直方图，plot.hist，看一列数，分布在哪里。它先把分数，分成一段一段的，再数一数，
# 每一段有几个人。bins，就是分段的界线，这里，每 10 分一段。
# %% [8]
ax = df["数学"].plot.hist(bins=[50, 60, 70, 80, 90, 100],
                        edgecolor="white")

# 第四种，散点图，plot.scatter，看两列数，有没有关系。x 写一列，y 写一列，一个点，
# 就是一个人：横着看，是语文，竖着看，是数学。点大致从左下，到右上，说明语文高的人，数学往往也高。
# %% [9]
ax = df.plot.scatter(x="语文", y="数学", s=60)

# 第五种，箱线图，plot.box，比较几列数的范围。盒子中间的横线，是中位数；盒子的下边，
# 和上边，是四分之一，和四分之三的位置，中间一半的人，都在盒子里；两头伸出去的线，
# 到最小值和最大值为止。
# %% [10]
ax = df[["语文", "数学"]].plot.box()

# 改标题、并排、保存
# 图画好了，还要改一改，别人才看得懂。画图的时候，就能写的：title，标题；figsize，
# 图的大小，宽和高，单位是英寸；grid=True，加上网格线。
# %% [11]
ax = df["数学"].plot.bar(
    title="六个人的数学成绩", figsize=(8, 4),
    grid=True, rot=0)
ax.set_ylabel("分数")
ax.figure.savefig("数学成绩.png", dpi=150)

# 想把两张图，并排放在一起，先用 plt.subplots(1, 2)，准备好一行两列的空位；
# 画的时候，用 ax=，告诉它，画在第几个空位里，第一个是 0，第二个是 1。两张图，就并排了。
# %% [12]
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
df["语文"].plot.bar(ax=axes[0], title="语文", rot=0)
df["数学"].plot.bar(ax=axes[1], title="数学", rot=0)

# 还有更省事的写法，subplots=True，一列一张小图，自动排好。两列的单位不同，
# 不能画在一起的时候，特别好用。
# %% [13]
ax = t.plot(subplots=True, figsize=(8, 5))

# 常见的坑
# 坑一，单位差得太远的两列，画在一起。人数，几十；销售额，几万。结果，人数这条线，贴在最下面，
# 像是一条直线，什么都看不出来。这时候，就用刚才的，subplots=True，分开画。
# %% [14]
shop = pd.DataFrame({"人数": [30, 45, 28, 52],
                     "销售额": [21000, 33000, 19000, 40000]},
                    index=["周一", "周二", "周三", "周四"])
ax = shop.plot()

# 坑二，数据太多，图挤成一团。六十天，六十根柱子，又细又密，哪一天是多少，很难看出来。
# %% [15]
long = pd.Series(range(60),
                 index=pd.date_range("2026-01-01", periods=60))
ax = long.plot.bar()

# 办法是，先汇总，再画，用第 31 集的重采样，变成每周一个。再用 strftime，
# 把标签写成“月-日”，更短，更好认。现在，就清清楚楚了。
# %% [16]
week = long.resample("W").sum()
week.index = week.index.strftime("%m-%d")
ax = week.plot.bar(rot=0)

# 坑三，忘了看横轴是什么。折线图和柱状图，横轴都是标签，不是某一列。如果标签是 0、1、2，
# 画出来就没有意义，先用 set_index，把该放横轴的那一列，设成标签，或者写明 x。这样，
# 横轴就是 1 月、2 月、3 月，一眼看出，3 月花得最多。
# %% [17]
book = pd.DataFrame({"月份": ["1月", "2月", "3月"],
                     "花费": [300, 260, 410]})
ax = book.plot.bar(x="月份", y="花费", rot=0)

# 练一练
# 第一题，比大小，用柱状图。二班最高。
# %% [18]
ax = df.groupby("班级")["语文"].mean().plot.bar(rot=0)

# 第二题，看分布，用直方图，每 10 分一段，从 60 到 100。80 以上的，有四个人。
# %% [19]
ax = df["语文"].plot.hist(bins=[60, 70, 80, 90, 100],
                        edgecolor="white")

# 第三题，看变化，用折线图，先用 cumsum 累加，再画。一路往上，越陡的地方，那天卖得越多。
# %% [20]
ax = s.cumsum().plot(title="累计销售额")
