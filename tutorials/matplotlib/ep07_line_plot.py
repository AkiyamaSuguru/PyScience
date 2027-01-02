# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 7 集：折线图：看变化

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 7 集：折线图：看变化
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 数据怎么给
# 开头这几行，照旧先运行。再准备两个城市一周的气温。days，用上一集的
# np.arange(1, 8)，就是 1 到 7。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# %% [2]
days = np.arange(1, 8)
beijing = [2, 4, 3, -1, -3, 0, 3]
kunming = [14, 16, 15, 15, 12, 13, 16]

# 最短的写法，只给一组数。这时候，它被当作纵坐标，也就是 y；横坐标没有给，就用第几个来代替，从
# 0 开始：0、1、2，一直到 6。
# %% [3]
fig, ax = plt.subplots()
ax.plot(beijing)
ax.set_title("只给 y")
plt.show()

# 可是我们的天数，是从 1 开始的。所以，最好两组都给：先横坐标，再纵坐标。
# %% [4]
fig, ax = plt.subplots()
ax.plot(days, beijing)
ax.set_title("给 x 和 y")
plt.show()

# 要画几条线，就写几次 ax.plot。同一个 ax 上，后画的不会擦掉先画的，颜色会自动换一种，
# 范围也会自动放大，把两条线都装下。每次画完，给回来的还是线这种对象，类型的名字叫 Line2D，
# 第 2 集就是拿着它改颜色的。
# %% [5]
fig, ax = plt.subplots()
ax.plot(days, beijing)
ax.plot(days, kunming)
plt.show()

# 线的样子
# 写在 ax.plot 的括号里就行。北京，红色的粗线；昆明，蓝色的虚线，"--"，两个短横，
# 就是虚线。
# %% [6]
fig, ax = plt.subplots()
ax.plot(days, beijing, color="tab:red",
        linewidth=4)
ax.plot(days, kunming, color="tab:blue",
        linestyle="--")
plt.show()

# 线型一共有四种常用的，来一张对照图。把四种写法和它们的名字，放进两个列表，用 for
# 一种一种取出来画；enumerate 是 Python 自带的，一边取，一边数第几个，从 0
# 数起，所以 i 是 0、1、2、3，s 是线型。
# %% [7]
styles = ["-", "--", "-.", ":"]
names = ["实线", "虚线", "点划线", "点线"]
fig, ax = plt.subplots()
for i, s in enumerate(styles):
    ax.plot([0, 1], [i, i], linestyle=s,
            linewidth=3)
ax.set_yticks([0, 1, 2, 3], names)
plt.show()

# 点的样子
# 标记的样子，也用一个符号来写。圆点，是字母 "o"；方块是 "s"，square 的开头；
# 上三角是 "^"；菱形是大写的 "D"，diamond 的开头；星号就是星星；"x" 是叉。
# %% [8]
marks = ["o", "s", "^", "D", "*", "x"]
fig, ax = plt.subplots()
for i, m in enumerate(marks):
    ax.plot(i, 1, marker=m, markersize=20)
ax.set_xticks(range(6), marks)
ax.set_yticks([])
plt.show()

# 标记里面和边上，还可以用不同的颜色。markerfacecolor，里面的颜色，写成
# "white"，就是空心的；markeredgewidth，是边的粗细。空心的点，
# 和线分得更清楚。
# %% [9]
fig, ax = plt.subplots()
ax.plot(days, beijing, marker="o",
        markersize=12, linewidth=3,
        markerfacecolor="white",
        markeredgewidth=3)
plt.show()

# 点很多的时候，全部画标记，会糊成一片。比如 200 个点的正弦曲线。markevery=20，
# mark 是标出，every 是每隔：每 20 个点，画一个标记。线还是用全部的点来连，
# 只是标记变少了。
# %% [10]
x = np.linspace(0, 2 * np.pi, 200)
fig, ax = plt.subplots()
ax.plot(x, np.sin(x), marker="o",
        markevery=20)
plt.show()

# 网上的代码里，还常见一种简写："o--"。它把三样写在一起：标记、线型，有时还有颜色。
# "o--"，是圆点加虚线；"rs-"，是红色、方块、实线，r 是 red。
# %% [11]
fig, ax = plt.subplots()
ax.plot(days, beijing, "o--")
ax.plot(days, kunming, "rs-")
plt.show()

# 图例；突出一条
# 两条线，哪条是北京？要用图例来说明。分两步：画线的时候，用 label 给它一个名字；
# 最后写一行 ax.legend()，把名字列出来。
# %% [12]
fig, ax = plt.subplots()
ax.plot(days, beijing, label="北京")
ax.plot(days, kunming, label="昆明")
ax.set_xlabel("一月的第几天")
ax.set_ylabel("气温（°C）")
ax.legend()
plt.show()

# 线再多一些呢？假设我们有一家店，另外还有四家，一共五家，每家有 12 个月的销售额。另外四家，
# 用上一集的随机数来造：size=(4, 12)，就是四行十二列，一行是一家店。
# %% [13]
months = np.arange(1, 13)
rng = np.random.default_rng(3)
others = rng.integers(40, 70, size=(4, 12))
ours = [42, 44, 43, 47, 50, 52,
        55, 54, 60, 63, 68, 74]

# 先照老办法，五条线都画上，颜色各不相同。for row in others：对数组用 for，
# 一次取出一行，也就是一家店。结果缠成一团，看不出想说什么。
# %% [14]
fig, ax = plt.subplots()
for row in others:
    ax.plot(months, row)
ax.plot(months, ours)
plt.show()

# 换一个想法：别的线，只当背景，用浅灰色，"lightgray"；我们自己的，用鲜明的颜色，
# 再画粗一些。这样，一眼就看到那条往上走的线。
# %% [15]
fig, ax = plt.subplots()
for row in others:
    ax.plot(months, row, color="lightgray")
ax.plot(months, ours, color="tab:red",
        linewidth=4, label="我们的店")
ax.set_xlabel("月份")
ax.set_ylabel("销售额（万元）")
ax.legend()
ax.grid(alpha=0.3)
plt.show()

# 点的顺序
# 比如，量身高和体重，八个人，是按报名先后记下来的。直接画成线，线就来回乱穿。
# %% [16]
height = np.array([172, 160, 181, 168,
                   175, 158, 178, 165])
weight = np.array([72, 50, 74, 55,
                   64, 56, 80, 62])
fig, ax = plt.subplots()
ax.plot(height, weight, marker="o")
plt.show()

# 先排序，再画。np.argsort(height)，arg 在这里指位置，sort 是排序：
# 它不给排好的数，而是给出次序：最小的在第几个，第二小的在第几个。把这个次序，放进方括号，
# 身高和体重就按同一个次序重新排好。
# %% [17]
order = np.argsort(height)
print(order)
fig, ax = plt.subplots()
ax.plot(height[order], weight[order],
        marker="o")
plt.show()

# 常见的坑
# 坑一：忘了写 label，就写 ax.legend()。图例是空的，还有一行警告：No
# artists with labels found，没有找到带名字的东西。回到画线的那一行，把
# label 补上。
# %% [18]
fig, ax = plt.subplots()
ax.plot(days, beijing)
ax.legend()
plt.show()

# 坑二：简写和完整的参数，写重了。"r--" 里已经有红色，后面又写 color="blue"。
# 不报错，只有警告，最后用的是后面写的蓝色。两种写法，只用一种。
# %% [19]
fig, ax = plt.subplots()
ax.plot(days, beijing, "r--", color="blue")
plt.show()

# 练一练
# 第一步，算平均值。水平线，就是两个点：横坐标是 1 和 12，纵坐标都是平均值。
# 平均值线只要两个点，就能画出来。"gray" 是灰色。
# %% [20]
avg = np.mean(ours)
fig, ax = plt.subplots()
ax.plot(months, ours, marker="o",
        markerfacecolor="white",
        label="销售额")
ax.plot([1, 12], [avg, avg], color="gray",
        linestyle="--", label="平均值")
ax.legend()
plt.show()
