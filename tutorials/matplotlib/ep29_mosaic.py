# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 29 集：复杂布局：拼图、网格与图中图

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 29 集：复杂布局：拼图、网格与图中图
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 用字母拼布局
# 开头这几行，照旧。想要这样的布局：左边一张大的，占两行；右边上下两张小的。把它“画”出来：
# 第一行，写 A、A、B；第二行，写 A、A、C。同一个字母连成的一片，就是一张图。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# 代码里，几乎就是这个样子：plt.subplot_mosaic，mosaic 是马赛克，
# 也就是用小块拼出来的图案。三个引号，可以写好几行字，一行就是布局的一行。
# %% [2]
fig, axd = plt.subplot_mosaic("""
    AAB
    AAC
""", figsize=(9, 5), layout="constrained")
print(list(axd))
for name, ax in axd.items():
    ax.text(0.5, 0.5, name, ha="center",
            va="center", fontsize=40)
plt.show()

# 不想画图的地方，写一个点，就是空位。名字也可以用整个的词，这时候写成列表的列表，
# 一个小列表是一行。
# %% [3]
fig, axd = plt.subplot_mosaic(
    [["趋势", "趋势", "趋势"],
     ["明细", "占比", "."]],
    figsize=(9, 5), height_ratios=[2, 1],
    layout="constrained")
for name, ax in axd.items():
    ax.set_title(name)
plt.show()

# 切片跨格：GridSpec
# 还是刚才那个布局：2 行 3 列。gs[:, :2]：所有的行，前两列，这就是大图 A；
# gs[0, 2]，第 0 行第 2 列，B；gs[1, 2]，C。切片的规矩，和第 24
# 集切照片的时候，一模一样。
# %% [4]
fig = plt.figure(figsize=(9, 5),
                 layout="constrained")
gs = fig.add_gridspec(2, 3)
ax_a = fig.add_subplot(gs[:, :2])
ax_b = fig.add_subplot(gs[0, 2])
ax_c = fig.add_subplot(gs[1, 2])
ax_a.set_title("gs[:, :2]")
ax_b.set_title("gs[0, 2]")
ax_c.set_title("gs[1, 2]")
plt.show()

# 两种坐标区，也能混着放。想让 B 变成极坐标，写 per_subplot_kw，per
# 是每一个：用字典说，哪个字母，要什么样的坐标区。
# %% [5]
fig, axd = plt.subplot_mosaic(
    "AAB", figsize=(9, 3.5), layout="constrained",
    per_subplot_kw={
        "B": {"projection": "polar"}})
x = np.linspace(0, 2 * np.pi, 200)
axd["A"].plot(x, 1 + np.cos(x))
axd["B"].plot(x, 1 + np.cos(x))
plt.show()

# 散点图配直方图
# 来做一张很常用的图。200 个人的身高和体重，是随机造的数：身高平均 168，标准差 8；
# 体重跟着身高走，再加一点随机。散点图，能看出两者的关系；可是身高自己是怎样分布的？体重呢？
# 在上边和右边，各配一张直方图。
# %% [6]
rng = np.random.default_rng(1)
h = rng.normal(168, 8, size=200)
w = 62 + 0.9 * (h - 168) + rng.normal(0, 6, 200)
print(h[:3].round(1), w[:3].round(1))

# 布局：上面一条，写 X 和一个点；下面，写 S 和 Y。S 是散点图。宽度 4 比 1，高度
# 1 比 4，散点图最大。
# %% [7]
fig, axd = plt.subplot_mosaic(
    [["x", "."], ["s", "y"]], figsize=(7, 7),
    width_ratios=[4, 1], height_ratios=[1, 4],
    layout="constrained")
axd["s"].scatter(h, w, alpha=0.6)
axd["x"].hist(h, bins=20)
axd["y"].hist(w, bins=20,
              orientation="horizontal")
axd["x"].sharex(axd["s"])
axd["y"].sharey(axd["s"])
axd["s"].set(xlabel="身高（厘米）",
             ylabel="体重（公斤）")
plt.show()

# 图中图：局部放大
# 数据：一条慢慢变高的线，在 6 的附近，加一个又小又窄的波动。np.exp 那一项，
# 是上几集用过的小山，只有一点点宽，让波动只出现在 6 附近。
# %% [8]
x = np.linspace(0, 10, 2000)
y = np.sqrt(x) + (0.05 * np.sin(40 * x)
                  * np.exp(-(x - 6)**2 / 0.02))
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(x, y)
axins = ax.inset_axes([0.45, 0.1, 0.5, 0.45])
axins.plot(x, y)
axins.set(xlim=(5.6, 6.4), ylim=(2.36, 2.54))
ax.indicate_inset_zoom(axins, edgecolor="black")
plt.show()

# 分成几大块
# 最后一种：一张画布，分成左右两大块，每一块，像一张独立的图，有自己的标题，自己的布局。用
# fig.subfigures，sub 是下一级，subfigure，就是子画布。两块子画布，
# 各自再用 subplots。
# %% [9]
fig = plt.figure(figsize=(10, 5),
                 layout="constrained")
left, right = fig.subfigures(1, 2, wspace=0.05,
                             width_ratios=[2, 1])
a = left.subplots(2, 2, sharex=True)
left.suptitle("实验一：四次重复")
b = right.subplots()
right.suptitle("实验二")
for ax in a.flat:
    ax.plot(rng.normal(size=50).cumsum())
b.hist(rng.normal(size=300), bins=20)
plt.show()

# 常见的坑
# 坑一：字母拼出来的，不是一个完整的长方形。比如 A 占了一个拐角的形状，就会报错：说 A
# 不是长方形，或者不连着。一张图，只能是长方形。
# %% [10]
# plt.subplot_mosaic("AAB;ABB")

# 练一练
# 看答案。
# %% [11]
fig, axd = plt.subplot_mosaic(
    "AAA;BCD", figsize=(8, 5),
    layout="constrained")
colors = ["lightgray", "lightblue",
          "moccasin", "palegreen"]
for (name, ax), c in zip(axd.items(), colors):
    ax.set_facecolor(c)
    ax.set_title(name)
plt.show()
