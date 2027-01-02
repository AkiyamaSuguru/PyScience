# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 39 集：回望设计哲学（上）：四个想法的好处和代价

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 39 集：回望设计哲学（上）：
# 四个想法的好处和代价
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 理念一：对象
# 开头这几行，照旧。理念一，图上的每样东西，都是对象。先做一件事：同一张气温图，用三种写法，
# 各画一遍。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# 第一种，全用 plt。不提是哪张图，都画在“当前”的图上。最短。
# %% [2]
days = np.arange(1, 8)
temps = [2, 4, 3, -1, -3, 0, 3]

plt.figure()
plt.plot(days, temps)
plt.title("一周气温")
plt.ylabel("气温（度）")
plt.savefig("w1.png")
plt.close()

# 第二种，用 fig 和 ax，这个系列一直用的写法。每一步，都说清楚，是对谁做的。
# %% [3]
fig, ax = plt.subplots()
ax.plot(days, temps)
ax.set(title="一周气温", ylabel="气温（度）")
fig.savefig("w2.png")
plt.close(fig)

# 第三种，自己动手造对象。线，用 Line2D 做出来，放进坐标区，再用
# autoscale_view，让它重新定一次范围；标题，本来就是一个文字对象，在
# ax.title，把它的字改掉；纵轴的标签，在 ax.yaxis.label，也一样。
# %% [4]
from matplotlib.lines import Line2D

fig = plt.figure()
ax = fig.add_subplot()
line = Line2D(days, temps)
ax.add_line(line)
ax.autoscale_view()
ax.title.set_text("一周气温")
ax.yaxis.label.set_text("气温（度）")
fig.savefig("w3.png")
plt.close(fig)

# 三张图片，读回来，一个像素一个像素地比。(a == b).all()：每一个都相等，才是真。
# %% [5]
a = plt.imread("w1.png")
b = plt.imread("w2.png")
c = plt.imread("w3.png")
print((a == b).all(), (a == c).all())

# 好处：上面两层很短，可是任何时候，都能往下走一层，改最小的零件。代价呢？名字特别多。数一数，
# 一个坐标区，光是 set 开头的方法，有多少个。dir(ax)，列出它所有的名字；
# startswith，以什么开头。
# %% [6]
names = [n for n in dir(ax) if n.startswith("set_")]
print(len(names))
print(names[:4])

# 理念二：换算
# 看一个例子。两家店，一周的销量，数是编的。甲店，在 100 上下，只差几个；乙店，从 60 到
# 150，起伏很大。各画一张，范围都让它自己定。
# %% [7]
week = np.arange(1, 8)
a = [100, 102, 101, 104, 103, 106, 105]
b = [60, 85, 72, 118, 101, 150, 139]
fig, axes = plt.subplots(1, 2, figsize=(10, 4),
                         layout="constrained")
for ax, v, t in zip(axes, [a, b], ["甲店", "乙店"]):
    ax.plot(week, v, marker="o")
    ax.set_title(t)
plt.show()

# 应对的办法，只要一个参数：sharey=True，两张图，用同一把尺子。别的都不改。
# %% [8]
fig, axes = plt.subplots(1, 2, figsize=(10, 4),
                         sharey=True,
                         layout="constrained")
for ax, v, t in zip(axes, [a, b], ["甲店", "乙店"]):
    ax.plot(week, v, marker="o")
    ax.set_title(t)
plt.show()

# 理念三：默认
# 真的改过一次。2017 年，2.0 版，把默认的颜色、字体、范围，几乎全换了。旧的样子，还留着，
# 是一个叫 "classic" 的样式，经典的意思。用第 23 集的
# plt.style.context，临时换上，看一看。
# %% [9]
x = np.linspace(0, 10, 200)
z = np.outer(np.sin(x), np.cos(x))
for st in ["classic", "default"]:
    with plt.style.context(st):
        fig, axes = plt.subplots(1, 2, figsize=(10, 4))
        axes[0].plot(x, np.sin(x), label="sin")
        axes[0].plot(x, np.cos(x), label="cos")
        axes[0].legend()
        im = axes[1].imshow(z)
        fig.colorbar(im)
        fig.savefig(st + ".png", dpi=150)
        plt.close(fig)

# np.outer，是拿第一串的每个数，去乘第二串的每个数，得到一张表，当作要画的图像。
# 把存好的图片，读回来看。先看旧的。
# %% [10]
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.imshow(plt.imread("classic.png"))
ax.axis("off")
plt.show()

# 再看新的。
# %% [11]
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.imshow(plt.imread("default.png"))
ax.axis("off")
plt.show()

# 练一练
# 看答案。左边，是他画的；右边，去掉那一行范围，让柱子从 0 开始。
# %% [12]
fig, axes = plt.subplots(1, 2, figsize=(9, 4),
                         layout="constrained")
for ax in axes:
    ax.bar(["甲", "乙"], [98, 101])
axes[0].set_ylim(97, 102)
axes[0].set_title("从 97 开始")
axes[1].set_title("从 0 开始")
print(round(101 / 98 - 1, 3))
print((101 - 97) / (98 - 97))
plt.show()
