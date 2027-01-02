# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 13 集：饼图、堆叠图、阶梯图和针状图

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 13 集：饼图、堆叠图、阶梯图和针状图
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 饼图
# 开头这几行，照旧。数据是一个月的开销，单位是元：房租 2250，吃饭 1500，交通 600，
# 娱乐 400，其他 250，加起来，正好 5000。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# %% [2]
names = ["房租", "吃饭", "交通", "娱乐", "其他"]
cost = [2250, 1500, 600, 400, 250]
print(sum(cost))

# 饼图，用 ax.pie，pie 是一种圆圆的馅饼，切成一块一块。给它几个数，
# 它自己算出每一块占多少，再换成角度。labels，是每一块的名字。
# %% [3]
fig, ax = plt.subplots()
ax.pie(cost, labels=names)
plt.show()

# 加两个参数就好。startangle=90，从 90 度开始，就是正上方；
# counterclock=False，counterclockwise 是逆时针，写
# False，就是顺时针。这样，最大的一块从正上方开始，往右排。
# %% [4]
fig, ax = plt.subplots()
pie = ax.pie(cost, startangle=90,
             counterclock=False)
ax.pie_label(pie, names, distance=1.15)
ax.pie_label(pie, "{frac:.0%}")
plt.show()

# 中间挖空，就成了环形图，空的地方，正好写总数。wedgeprops，wedge 是楔形，
# 就是切下来的一块，props 是属性；width 是 0.4，只留外面 0.4 宽的一圈。
# %% [5]
fig, ax = plt.subplots()
pie = ax.pie(cost, startangle=90,
             counterclock=False,
             wedgeprops={"width": 0.4})
ax.pie_label(pie, names, distance=1.2)
ax.text(0, 0, "共 5000 元", ha="center",
        va="center", fontsize=20)
plt.show()

# 饼图的短处
# 饼图有一个很大的短处：眼睛不擅长比角度。来看一组差得不多的数：五个产品的份额，
# 17、18、20、22、23。
# %% [6]
share = [17, 18, 20, 22, 23]
kinds = ["A", "B", "C", "D", "E"]
fig, axes = plt.subplots(1, 2, figsize=(10, 4),
                         layout="constrained")
axes[0].pie(share, labels=kinds)
bars = axes[1].barh(kinds, share)
axes[1].bar_label(bars, padding=3)
axes[1].invert_yaxis()
axes[1].margins(x=0.1)
plt.show()

# 堆叠面积图
# 总量在变，构成也在变，想一起看，用堆叠面积图。数据是四个季度，三种商品的销量。
# %% [7]
quarter = [1, 2, 3, 4]
tea = [30, 35, 42, 50]
coffee = [40, 42, 41, 43]
juice = [20, 35, 45, 25]

# ax.stackplot，stack 是堆叠。先给横坐标，再一组一组给销量，它自动往上堆；
# labels 是图例的名字。
# %% [8]
fig, ax = plt.subplots()
ax.stackplot(quarter, tea, coffee, juice,
             labels=["茶", "咖啡", "果汁"],
             alpha=0.8)
ax.set_xticks(quarter)
ax.set_xlabel("季度")
ax.set_ylabel("销量（箱）")
ax.legend(loc="upper left")
plt.show()

# 阶梯图
# 有些量，不是慢慢变，而是突然跳。比如停车费：第一个小时内 10 元；过了一小时，变成 15 元；
# 过了两小时，20 元。用折线去连，就错了：中间根本没有 12 块 5 这种价钱。
# %% [9]
hours = [0, 1, 2, 3, 4]
fee = [10, 15, 20, 25, 30]
fig, ax = plt.subplots()
ax.plot(hours, fee, linestyle="--",
        color="lightgray")
ax.step(hours, fee, where="post",
        linewidth=3)
ax.set_xlabel("停了几小时")
ax.set_ylabel("费用（元）")
plt.show()

# where 这个参数最要紧：它决定，每个数管的是哪一段。三种写法，放在一起看。
# %% [10]
fig, axes = plt.subplots(1, 3, figsize=(10, 3.5),
                         layout="constrained")
for ax, w in zip(axes, ["pre", "mid", "post"]):
    ax.step([1, 2, 3], [1, 3, 2], where=w)
    ax.plot([1, 2, 3], [1, 3, 2], marker="o",
            linestyle="none")
    ax.set_title(f'where="{w}"')
plt.show()

# 针状图和事件图
# ax.stem，stem 就是茎。掷 60 次骰子，数一数每个点数出现几次。
# np.bincount 是数个数：给回 0 出现几次，1 出现几次，一直往下；骰子没有 0，
# 所以用 [1:]，从第 1 个开始取。
# %% [11]
rng = np.random.default_rng(0)
dice = rng.integers(1, 7, 60)
times = np.bincount(dice)[1:]
print(times)
fig, ax = plt.subplots()
ax.stem([1, 2, 3, 4, 5, 6], times)
ax.set_xlabel("点数")
ax.set_ylabel("出现几次")
plt.show()

# 最后一个，ax.eventplot，event 是事件。它只画时刻：某件事，在什么时候发生，
# 就在那里画一条短竖线。比如两个窗口，在一个小时里，各来了几位客人。
# %% [12]
a = [3, 8, 9, 15, 22, 24, 40, 51]
b = [5, 18, 30, 31, 33, 47]
fig, ax = plt.subplots()
ax.eventplot([a, b],
             colors=["tab:blue", "tab:orange"])
ax.set_yticks([0, 1], ["窗口一", "窗口二"])
ax.set_xlabel("第几分钟")
plt.show()

# 练一练
# 第一题，和刚才的环形图一样，数据换掉，中间的字换掉。
# %% [13]
act = ["睡觉", "上班", "路上", "吃饭", "其他"]
h = [8, 9, 2, 2, 3]
fig, ax = plt.subplots()
pie = ax.pie(h, startangle=90,
             counterclock=False,
             wedgeprops={"width": 0.4})
ax.pie_label(pie, act, distance=1.2)
ax.text(0, 0, "24 小时", ha="center",
        va="center", fontsize=20)
plt.show()

# 第二题，要想好点怎么给。0 公里起 13 元，3 公里起 15 元，4 公里起 17 元，5
# 公里起 19 元，每个数管右边，用 "post"；最后再补一个点，6 公里，还是 19 元，
# 不然最后一段画不出来。
# %% [14]
km = [0, 3, 4, 5, 6]
money = [13, 15, 17, 19, 19]
fig, ax = plt.subplots()
ax.step(km, money, where="post",
        linewidth=3)
ax.set_xlabel("公里")
ax.set_ylabel("车费（元）")
plt.show()
