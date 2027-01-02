# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 10 集：直方图：看一组数怎样分布

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 10 集：直方图：看一组数怎样分布
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 亲手数一遍
# 开头这几行，照旧。先看十个数，它们在 1 和 6 之间。直方图做的第一件事，是分段：把 1 到
# 6，切成五段；第二件事，是数数：每一段里，落进了几个。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# %% [2]
few = [1, 2, 2, 3, 3, 3, 4, 5, 5, 6]

# 让 Matplotlib 来数。ax.hist，hist 是 histogram 的缩写，
# 直方图。bins，bin 是装东西的格子，这里就是分段；给它一个列表，就是每一段的界线：
# 六条界线，围出五段。结果和手数的一样：1、2、3、1、3。
# %% [3]
fig, ax = plt.subplots()
ax.hist(few, bins=[1, 2, 3, 4, 5, 6],
        edgecolor="white")
plt.show()

# 画 500 个身高
# 现在来看 500 个身高。和第 6 集一样，用随机数造：平均 170，标准差 6。画图，
# 只要一行。
# %% [4]
rng = np.random.default_rng(0)
heights = rng.normal(170, 6, 500)
fig, ax = plt.subplots()
ax.hist(heights, edgecolor="white")
ax.set_xlabel("身高（厘米）")
ax.set_ylabel("人数")
plt.show()

# 没有写 bins，默认是分成 10 段。所以横轴上的界线，不是整数，读起来不方便。自己来定更好：
# 从 145 到 190，每 5 厘米一段。用 np.arange(145, 195, 5)，
# 终点不含 195，正好到 190。
# %% [5]
edges = np.arange(145, 195, 5)
fig, ax = plt.subplots()
counts, edges, bars = ax.hist(
    heights, bins=edges, edgecolor="white")
ax.set_xticks(edges)
plt.show()
print(counts)

# 分几段合适
# 分几段，是直方图里最要紧的选择。同样的 500 个数，分 4 段、20 段、200 段，
# 画在一起看。
# %% [6]
fig, axes = plt.subplots(1, 3, figsize=(10, 3.5),
                         layout="constrained")
for ax, n in zip(axes, [4, 20, 200]):
    ax.hist(heights, bins=n)
    ax.set_title(f"bins={n}")
plt.show()

# 次数和密度
# 让它来算，再验证一下面积。np.sum(d * 5)，每根柱子的高乘以宽，全部加起来：正好是
# 1。
# %% [7]
fig, ax = plt.subplots()
d, edges, bars = ax.hist(heights, bins=edges,
                         density=True,
                         edgecolor="white")
ax.set_ylabel("密度")
plt.show()
print(d[4], np.sum(d * 5))

# 比较两组
# 两个班的考试成绩：甲班 40 人，乙班 120 人。先造数据：甲班平均 72，乙班平均 78。
# %% [8]
a = rng.normal(72, 8, 40)
b = rng.normal(78, 6, 120)
edges = np.arange(45, 105, 5)

# 画在一起，有两件事要做。第一，两组用同样的分段，所以都写 bins=edges，
# 不然柱子宽窄不同，没法比；第二，用 alpha 变透明，不然后画的会盖住先画的。
# %% [9]
fig, axes = plt.subplots(1, 2, figsize=(10, 4),
                         layout="constrained")
for ax, dens in zip(axes, [False, True]):
    ax.hist(a, bins=edges, alpha=0.6,
            density=dens, label="甲班")
    ax.hist(b, bins=edges, alpha=0.6,
            density=dens, label="乙班")
    ax.legend()
axes[0].set_title("人数")
axes[1].set_title("密度")
plt.show()

# 三组以上，叠在一起就太乱了。可以只画轮廓：histtype="step"，type 是种类，
# step 是台阶，只描外面的线。
# %% [10]
fig, ax = plt.subplots()
ax.hist(a, bins=edges, density=True,
        histtype="step", linewidth=3,
        label="甲班")
ax.hist(b, bins=edges, density=True,
        histtype="step", linewidth=3,
        label="乙班")
ax.legend()
plt.show()

# 还有一种情况：别人给你的，是已经数好的个数。这时候不能再用 hist，它会再数一遍；用
# ax.stairs，stairs 是楼梯：给它个数和界线，直接画。
# %% [11]
fig, ax = plt.subplots()
ax.stairs([2, 9, 14, 6],
          [60, 70, 80, 90, 100],
          fill=True)
ax.set_xlabel("分数")
ax.set_ylabel("人数")
plt.show()

# 平均数、中位数和累积图
# 换一组不对称的数：在车站等车的分钟数。rng.exponential(5, 1000)，
# 造的是指数分布：大多数很短，少数很长，平均是 5。很多“等多久”的数据，都是这个样子。
# %% [12]
wait = rng.exponential(5, 1000)
print(np.mean(wait), np.median(wait))

# ax.axvline，v 是 vertical，竖直的：画一条竖线，从底到顶，只要给横坐标。
# 平均数，用红色；中位数，用黑色虚线。
# %% [13]
fig, ax = plt.subplots()
ax.hist(wait, bins=40, color="lightgray")
ax.axvline(np.mean(wait), color="tab:red",
           linewidth=3, label="平均数")
ax.axvline(np.median(wait), color="black",
           linestyle="--", linewidth=3,
           label="中位数")
ax.set_xlabel("等车（分钟）")
ax.legend()
plt.show()

# 最后一种画法，连分段都不用，叫累积分布图。ax.ecdf，四个字母是：
# 经验的、累积的、分布、函数。它回答的问题是：小于等于这个数的，占多少？旧代码里，也有人写
# ax.hist(..., cumulative=True)，意思差不多：柱子一根一根累加起来。
# %% [14]
fig, ax = plt.subplots()
ax.ecdf(wait)
ax.axhline(0.5, color="gray", linestyle="--")
ax.set_xlabel("等车（分钟）")
ax.set_ylabel("占的比例")
ax.grid(alpha=0.3)
plt.show()

# 常见的坑
# 坑三：自己定的界线，没有盖住全部的数。界线外面的数，直接被丢掉，没有任何提醒。检查的办法：
# 把个数加起来，看是不是等于总数。
# %% [15]
c, e = np.histogram(heights, bins=[160, 170, 180])
print(c.sum(), len(heights))

# 练一练
# 两次 integers，相加。界线：1.5、2.5，一直到 12.5，这样，2
# 就在第一段的正中间。np.arange(1.5, 13.5)，每次加 1，正好到 12.5。
# %% [16]
s = (rng.integers(1, 7, 2000)
     + rng.integers(1, 7, 2000))
fig, ax = plt.subplots()
ax.hist(s, bins=np.arange(1.5, 13.5),
        edgecolor="white")
ax.set_xticks(range(2, 13))
ax.set_xlabel("两个骰子的点数之和")
plt.show()
