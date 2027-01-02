# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 36 集：实战一：把一张默认的图改成能发表的图

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 36 集：实战一：
# 把一张默认的图改成能发表的图
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 默认的图；要说什么
# 开头这几行，照旧。数据，是一家小店 12 个月的销售额，单位是万元，数是编的。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# %% [2]
months = np.arange(1, 13)
sales = np.array([32, 28, 35, 38, 41, 45,
                  62, 66, 48, 44, 42, 51])
print(sales.sum())

# 用柱状图，什么都不改。顺手存一份，等一下和改好的比。
# %% [3]
fig, ax = plt.subplots()
bars = ax.bar(months, sales)
fig.savefig("before.png", dpi=200)
plt.show()

# 这份数据里，最显眼的，是 7 月和 8 月。算一下，这两个月平均是多少，其他十个月平均又是多少。
# np.delete，去掉指定位置的数，交回剩下的；7 月和 8 月，在第 6、第 7 个位置，
# 从 0 数起。
# %% [4]
summer = sales[6:8].mean()
others = np.delete(sales, [6, 7]).mean()
print(summer, others, summer / others)

# 改文字，删多余的
# 第一步，标题就写这句话，不写‘销售额图’这样的名字。loc="left"，靠左，从左边读起；
# 再大一点、粗一点。画布改得宽一些：已经建好的，用 fig.set_size_inches，
# 单位是英寸。
# %% [5]
fig.set_size_inches(9, 5)
ax.set_title("暑假两个月，销售额是平时的 1.6 倍",
             loc="left", fontsize=20,
             fontweight="bold")
fig

# 第二步，横轴。一年就 12 个月，每个月一个刻度，写上几月。
# %% [6]
ax.set_xticks(months, [f"{m}月" for m in months])
fig

# 第三步，数值。看的人，要先看柱子多高，再转头去纵轴上找，很累。直接把数写在柱子上，用第 9
# 集的 ax.bar_label。数字要占地方，所以上限放高一点，到 74，不和标题挤在一起。
# 数都写出来了，纵轴就没有用了：刻度去掉，上、右、左三条边也去掉。横轴上的小短线，长度设成 0。
# %% [7]
ax.bar_label(bars, padding=3)
ax.set_ylim(0, 74)
ax.set_yticks([])
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(axis="x", length=0)
fig

# 另一种选择，是留着纵轴和网格，不写数字，适合柱子很多的时候。这时候留意：网格线，
# 默认会压在柱子上面。写一行 ax.set_axisbelow(True)，把网格放到最下面。
# %% [8]
fig2, axes = plt.subplots(1, 2, figsize=(11, 4),
                          layout="constrained")
for a in axes:
    a.bar(months, sales, color="lightgray")
    a.grid(axis="y", color="black")
axes[0].set_title("默认：线压在柱子上")
axes[1].set_axisbelow(True)
axes[1].set_title("set_axisbelow(True)")
plt.show()

# 用颜色突出重点
# 第四步，颜色。默认的颜色，12 根一样重要。要说的是 7、8 月，就让别的都变成浅灰，
# 只给这两根上颜色。第 31 集讲过，每根柱子都是一个对象，可以单独改。
# %% [9]
plt.setp(bars, color="lightgray")
plt.setp(bars[6:8], color="tab:orange")
fig

# 第五步，补上说明。12 月也高一点，看的人会问为什么。用第 20 集的 annotate，
# 注上一句。单位和数据的来源，写在横轴下面，小一点，灰色。
# %% [10]
ax.annotate("年底促销", xy=(12, 55), xytext=(12, 62),
            ha="center",
            arrowprops={"arrowstyle": "->"})
ax.set_xlabel("单位：万元。数据是虚构的",
              loc="right", color="gray", fontsize=12)
fig.savefig("after.png", dpi=200,
            bbox_inches="tight")
fig

# 改前、改后，放在一起看。用 plt.imread，把两个文件读回来，并排显示。
# %% [11]
fig, axes = plt.subplots(1, 2, figsize=(13, 4.6),
                         layout="constrained")
for ax, f in zip(axes, ["before.png", "after.png"]):
    ax.imshow(plt.imread(f))
    ax.axis("off")
plt.show()

# 一步一步改，是为了看清每一步。改好以后，最好整理成完整的一格，下次从头运行，就能得到同一张图。
# %% [12]
fig, ax = plt.subplots(figsize=(9, 5))
colors = ["lightgray"] * 12
colors[6:8] = ["tab:orange"] * 2
bars = ax.bar(months, sales, color=colors)
ax.bar_label(bars, padding=3)
ax.set_ylim(0, 74)
ax.set_title("暑假两个月，销售额是平时的 1.6 倍",
             loc="left", fontsize=20, fontweight="bold")
ax.set_xticks(months, [f"{m}月" for m in months])
ax.set_yticks([])
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(axis="x", length=0)
ax.annotate("年底促销", xy=(12, 55), xytext=(12, 62),
            ha="center", arrowprops={"arrowstyle": "->"})
ax.set_xlabel("单位：万元。数据是虚构的",
              loc="right", color="gray", fontsize=12)
fig.savefig("after.png", dpi=200, bbox_inches="tight")
plt.close(fig)

# 一张实验数据的图
# 第二张，是论文里常见的：两组处理，随时间的变化，带误差棒。虚构的实验：两组小苗，一组用新肥料，
# 一组是对照，就是不用的。每两天量一次高度，单位是厘米，每组三株。一行是一株。
# %% [13]
t = np.array([0, 2, 4, 6, 8, 10])
new = np.array([[5.1, 7.9, 11.2, 14.8, 17.9, 21.3],
                [4.8, 7.2, 10.1, 13.3, 16.8, 19.6],
                [5.3, 8.3, 11.9, 15.9, 19.4, 22.5]])
old = np.array([[5.0, 6.8, 8.9, 10.7, 12.8, 14.4],
                [5.2, 7.3, 9.6, 11.9, 13.9, 15.8],
                [4.7, 6.4, 8.1, 9.9, 11.6, 13.2]])
print(new.mean(axis=0).round(2))
print(new.std(axis=0, ddof=1).round(2))

# 完整的代码。循环两次，一组一次：数据、颜色、形状、名字。颜色用第 21 集的蓝和橙红，
# 色盲也分得清；形状也不一样，一个圆，一个方，黑白打印，也认得出来。
# %% [14]
small = {"font.size": 8, "axes.linewidth": 0.8,
         "lines.linewidth": 1.2}
with plt.rc_context(small):
    fig, ax = plt.subplots(figsize=(8.5, 6.5, "cm"),
                           layout="constrained")
    for d, c, m, name in [
            (new, "#0072B2", "o", "新肥料"),
            (old, "#D55E00", "s", "对照")]:
        ax.errorbar(t, d.mean(axis=0),
                    yerr=d.std(axis=0, ddof=1),
                    color=c, marker=m, markersize=4,
                    capsize=2, label=name)
    ax.set(xlabel="时间（天）", ylabel="高度（cm）",
           ylim=(0, None))
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper left")
    fig.savefig("plant.png", dpi=300)
    fig.savefig("plant.pdf")
    plt.close(fig)

# 读回来看看。300 dpi，8.5 厘米，就是 1003 个像素宽，和算出来的一样。
# %% [15]
img = plt.imread("plant.png")
print(img.shape, 8.5 / 2.54 * 300)
fig, ax = plt.subplots(figsize=(8, 6))
ax.imshow(img)
ax.axis("off")
plt.show()

# 练一练
# 看答案。先算。
# %% [16]
h1 = sales[:6].sum()
h2 = sales[6:].sum()
print(h1, h2, h2 / h1 - 1)

# 219 对 313，多了百分之四十三，就是四成多。然后，上半年浅灰，下半年上颜色，
# 标题换成新的这句话。
# %% [17]
fig, ax = plt.subplots(figsize=(9, 5))
colors = ["lightgray"] * 6 + ["tab:blue"] * 6
bars = ax.bar(months, sales, color=colors)
ax.bar_label(bars, padding=3)
ax.set_ylim(0, 74)
ax.set_title("下半年，比上半年多卖了四成",
             loc="left", fontsize=20, fontweight="bold")
ax.set_xticks(months, [f"{m}月" for m in months])
ax.set_yticks([])
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(axis="x", length=0)
ax.set_xlabel("单位：万元。数据是虚构的",
              loc="right", color="gray", fontsize=12)
plt.show()
