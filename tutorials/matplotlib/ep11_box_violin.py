# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 11 集：箱线图与小提琴图：比较几组数

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 11 集：箱线图与小提琴图：比较几组数
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 亲手算一个箱子
# 开头这几行，照旧。九个数，已经从小到大排好。正中间的那个，第 5 个，是 8，这就是中位数，
# 上一集讲过。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# %% [2]
nums = [3, 5, 6, 7, 8, 9, 10, 12, 20]

# 画出来对照
# 画图，用 ax.boxplot，box 是箱子。给它九个数就行，算的事它全包了。
# %% [3]
fig, ax = plt.subplots()
ax.boxplot(nums)
ax.set_yticks([3, 6, 8, 10, 12, 20])
ax.grid(axis="y", alpha=0.4)
plt.show()

# 想核对箱子的位置，可以用 np.percentile：percentile 是百分位数，
# 25、50、75，就是四分之一、一半、四分之三的位置。得到 6、8、10。
# %% [4]
np.percentile(nums, [25, 50, 75])

# 比较三个班
# 现在来比三个班，每班 60 人。用随机数造：甲班平均 72，标准差 8；乙班平均 78，标准差
# 5；丙班平均 70，标准差 12。
# %% [5]
rng = np.random.default_rng(5)
a = rng.normal(72, 8, 60)
b = rng.normal(78, 5, 60)
c = rng.normal(70, 12, 60)

# 把三组数，放进一个列表，一组就是一个箱子。tick_labels，是每个箱子下面写的名字。
# %% [6]
fig, ax = plt.subplots()
ax.boxplot([a, b, c],
           tick_labels=["甲班", "乙班", "丙班"])
ax.set_ylabel("成绩（分）")
plt.show()

# 名字长，或者组很多，就横过来画：orientation="horizontal"，
# orientation 是方向，horizontal 是水平。想给箱子上色，要先写
# patch_artist=True，把箱子变成可以填色的形状，再用 boxprops 设样子，
# props 是 properties，属性的缩写；里面 facecolor 是填的颜色。
# %% [7]
fig, ax = plt.subplots()
ax.boxplot([a, b, c],
           tick_labels=["甲班", "乙班", "丙班"],
           orientation="horizontal",
           patch_artist=True,
           boxprops={"facecolor": "lightblue"},
           showmeans=True)
ax.set_xlabel("成绩（分）")
plt.show()

# 小提琴图
# 第一组 one，是普通的正态分布，中间多，两头少。第二组 two，是两拨人合在一起：一半在
# 61 附近，一半在 79 附近。np.concatenate，是把两个数组接成一个。
# %% [8]
one = rng.normal(70, 12, 200)
two = np.concatenate([rng.normal(61, 4, 100),
                      rng.normal(79, 4, 100)])

# 左边画箱线图，右边画小提琴图。ax.violinplot，violin 是小提琴。
# showmedians=True，把中位数标出来。
# %% [9]
fig, axes = plt.subplots(1, 2, figsize=(10, 4.5),
                         layout="constrained")
axes[0].boxplot([one, two])
axes[1].violinplot([one, two], showmedians=True)
axes[0].set_title("箱线图")
axes[1].set_title("小提琴图")
plt.show()

# 3.11 起，可以直接给小提琴上色：facecolor，可以是一种颜色，也可以一组一种。
# 横轴的名字，它没有现成的参数，要自己写：默认的位置，是 1、2、3，所以
# ax.set_xticks([1, 2, 3], …)。
# %% [10]
fig, ax = plt.subplots()
ax.violinplot([a, b, c], showmedians=True,
              facecolor=["tab:blue",
                         "tab:orange",
                         "tab:green"])
ax.set_xticks([1, 2, 3],
              ["甲班", "乙班", "丙班"])
ax.set_ylabel("成绩（分）")
plt.show()

# 把点叠上去
# 先画箱线图，颜色调淡；showfliers=False，不画圆圈，因为所有的点都要自己画。
# flier 是飞出去的点。然后一组一组画点。rng.uniform(-0.1, 0.1,
# 60)，造 60 个负 0.1 到 0.1 之间的随机数，uniform 是均匀。横坐标，就是
# 1、2、3，加上这点随机。
# %% [11]
fig, ax = plt.subplots()
ax.boxplot([a, b, c], showfliers=False,
           tick_labels=["甲班", "乙班", "丙班"])
for i, v in enumerate([a, b, c], start=1):
    x = i + rng.uniform(-0.1, 0.1, 60)
    ax.scatter(x, v, s=20, alpha=0.5)
ax.set_ylabel("成绩（分）")
plt.show()

# 常见的坑
# 坑二：旧代码里的参数，新版不能用了。给箱子起名字，以前写 labels，现在会报错：
# 没有这个参数。报错里还猜你想写 label，这次它猜错了，要改成 tick_labels。
# 横过来，以前写 vert=False，3.11 起不推荐，改成 orientation。
# %% [12]
fig, ax = plt.subplots()
# ax.boxplot([a, b], labels=["甲班", "乙班"])

# 练一练
# 中位数，第 4 个，5。Q1 是 4，Q3 是 7：四分之三的位置，正好在 6 和 8
# 的正中间，就取 7。IQR 是 3，上界是 7 加 4.5，等于 11.5。11.5
# 以内最大的数是 8，所以须到 8；15 超出去了，是一个圆圈。
# %% [13]
test = [2, 4, 4, 5, 6, 8, 15]
print(np.percentile(test, [25, 50, 75]))
fig, ax = plt.subplots()
ax.boxplot(test)
ax.set_yticks(test)
ax.grid(axis="y", alpha=0.4)
plt.show()
