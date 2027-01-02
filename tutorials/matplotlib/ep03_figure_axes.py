# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 3 集：拆开一张图：Figure、Axes 和里面的零件

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 3 集：拆开一张图：
# Figure、Axes 和里面的零件
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 一张零件齐全的图
# 先准备数据：一月的某一周，两个城市每天的气温。beijing 是北京，kunming 是昆明。
# 北京有几天在零度以下，所以有负数。
# %% [1]
import matplotlib.pyplot as plt
plt.rcParams["font.size"] = 14
days = [1, 2, 3, 4, 5, 6, 7]
beijing = [-2, 0, 3, 1, -4, -3, 2]
kunming = [14, 16, 15, 12, 11, 13, 17]

# 画图的代码，大部分都见过了。新的有三处。label="Beijing"，label 是标签，
# 给这条线起一个名字；ax.legend()，legend 是图例，
# 就是说明哪条线是谁的那个小方框，它用的正是刚才起的名字；ax.grid()，grid 是网格，
# 加上淡淡的横线和竖线。
# %% [2]
fig, ax = plt.subplots()
ax.plot(days, beijing, marker="o",
        label="Beijing")
ax.plot(days, kunming, marker="o",
        label="Kunming")
ax.set_title("One week in January")
ax.set_xlabel("Day")
ax.set_ylabel("Temperature (°C)")
ax.legend()
ax.grid()
plt.show()

# Figure 和 Axes
# 给它们涂上颜色，就看得更清楚。set_facecolor，face color 是底色；
# "moccasin"，是一种浅橙色，"lightcyan"，是浅青色。
# %% [3]
fig, ax = plt.subplots()
fig.set_facecolor("moccasin")
ax.set_facecolor("lightcyan")
ax.plot(days, beijing, marker="o")
ax.set_title("fig and ax")
plt.show()

# 一张画布上，可以放一个坐标区，也可以放好几个。fig.axes，可以列出画布上所有的坐标区。
# 这里只有一个。
# %% [4]
fig.axes

# 反过来，从坐标区，也能找到它在哪张画布上。ax.figure，就是它所在的画布。is 是
# Python 的写法，问两边是不是同一个东西。回答是 True，是的。
# %% [5]
ax.figure is fig

# Axes 和 Axis
# 一个 Axes 里面，有两个 Axis：ax.xaxis，横轴；ax.yaxis，纵轴。用
# type 看一看它们的类型。
# %% [6]
print(type(ax))
print(type(ax.xaxis))

# 图的大小
# 默认的图，宽 6.4，高 4.8，单位是英寸。1 英寸，等于 2.54 厘米。
# 想要一张又宽又扁的图，就在 plt.subplots 的括号里写 figsize，fig 是图，
# size 是大小。括号里两个数，先宽，后高。
# %% [7]
fig, ax = plt.subplots(figsize=(9, 3))
ax.plot(days, beijing, marker="o")
plt.show()

# 同样的数据，放在宽图里，起伏看上去就平缓；放在窄图里，起伏看上去就陡。所以比较两张图的时候，
# 要先看大小是不是一样。横轴的刻度也变少了，还写出了 2.5，这是 Matplotlib
# 按地方大小自己挑的，第 15 集讲怎样改。
# %% [8]
fig, ax = plt.subplots(figsize=(3, 4))
ax.plot(days, beijing, marker="o")
plt.show()

# 两张图并排
# 一张画布，放两个坐标区，怎么写？plt.subplots(1, 2)：第一个数，是几行；
# 第二个数，是几列。一行两列，就是左右并排。这时候得到的，不再是一个坐标区，而是两个，
# 所以名字用复数，axes。
# %% [9]
fig, axes = plt.subplots(1, 2, figsize=(9, 4))
axes[0].plot(days, beijing)
axes[1].plot(days, kunming)
axes[0].set_title("Beijing")
axes[1].set_title("Kunming")
axes[1].set_ylabel("Temperature (°C)")
plt.show()

# 解决的办法，是在建画布的时候，多写一个 layout="constrained"。layout
# 是布局，constrained 的意思是“有约束的”：让 Matplotlib 自己算好间距，
# 谁也不压着谁。
# %% [10]
fig, axes = plt.subplots(1, 2, figsize=(9, 4),
                         layout="constrained")
axes[0].plot(days, beijing)
axes[1].plot(days, kunming)
axes[0].set_title("Beijing")
axes[1].set_title("Kunming")
axes[1].set_ylabel("Temperature (°C)")
fig.suptitle("One week in January")
plt.show()

# 更长的写法
# 最后看一种更长的写法，别人的代码里经常见到。plt.figure()，只建一张空画布；
# fig.add_subplot()，add 是添加，往画布上添一个坐标区。
# %% [11]
fig = plt.figure(figsize=(6, 4))
ax = fig.add_subplot()
ax.plot(days, kunming, marker="o")
plt.show()

# 常见的坑
# 坑一：有好几个坐标区，却忘了写是哪一个。axes.plot，报错：
# 'numpy.ndarray' object has no attribute 'plot'。
# 意思是，axes 现在是一个装着好几个坐标区的数组，数组可以先当成列表来理解，它自己不会画图。
# 写成 axes[0].plot，就好了。
# %% [12]
fig, axes = plt.subplots(1, 2)
# axes.plot(days, beijing)

# 坑二：把标题设到了别的地方。fig 没有 set_title 这个方法，它的总标题叫
# suptitle。记住：属于整张画布的，找 fig；属于某一块图的，找 ax。
# %% [13]
# fig.set_title("One week")

# 练一练
# 上下排列，就是两行一列，所以写 plt.subplots(2, 1)。axes[0]
# 是上面那个，axes[1] 是下面那个。总标题，用 fig.suptitle。
# %% [14]
fig, axes = plt.subplots(2, 1, figsize=(6, 6),
                         layout="constrained")
axes[0].plot(days, beijing, marker="o")
axes[1].plot(days, kunming, marker="o")
axes[0].set_title("Beijing")
axes[1].set_title("Kunming")
fig.suptitle("One week in January")
plt.show()
