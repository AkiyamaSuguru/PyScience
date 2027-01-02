# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 31 集：Artist：图上的每样东西都是对象

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 31 集：Artist：
# 图上的每样东西都是对象
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 一棵对象树
# 开头这几行，照旧。先画一张普通的图：一周的气温，有标题，有图例。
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
temps = [2, 4, 3, -1, -3, 0, 3]
fig, ax = plt.subplots()
ax.plot(days, temps, label="气温")
ax.set_title("一周气温")
ax.legend()
plt.show()

# 用 get_children()，打开盒子看一层，children 是孩子。写一个小函数，
# 把它们一层一层都打印出来。
# %% [3]
def show_tree(artist, depth=0, most=2):
    """打印一个对象和它里面的对象。

    Parameters
    ----------
    artist : matplotlib.artist.Artist
        从哪个对象开始。
    depth : int
        现在是第几层，决定往右缩多少。
    most : int
        最多往下看几层。

    Returns
    -------
    None
    """
    print("    " * depth + type(artist).__name__)
    if depth < most:
        for child in artist.get_children():
            show_tree(child, depth + 1, most)

# 从整张图开始，看两层。
# %% [4]
show_tree(fig)

# 坐标轴里面，还有刻度；每个刻度里面，还有短线、网格线、数字。一张这么简单的图，一共有多少个对象？
# fig.findobj()，把里面所有的都找出来，数一数。
# %% [5]
print(len(fig.findobj()))

# 找到一个零件
# 第 0 个，就是第一条画上去的。颜色打印出来是三个数，红、绿、蓝，就是默认的那种蓝。
# %% [6]
line = ax.lines[0]
print(line.get_color(), line.get_linewidth())
print(line.get_ydata())

# 第三，按种类找：findobj(种类)。比如，把图上所有的字，都找出来，标题、刻度、图例里的，
# 一个不漏，全改成深蓝色。
# %% [7]
from matplotlib.text import Text

for t in fig.findobj(Text):
    t.set_color("navy")
fig

# 查、改、删
# 找到以后，怎么知道它能改什么？plt.getp，p 是 property，属性，
# 把它所有的属性和现在的值，都列出来。太长，只看其中几项。plt.setp(line)，
# 列出每一项可以填什么；再写上名字，就只看那一项。
# %% [8]
plt.getp(line)

# %% [9]
plt.setp(line, "linestyle")

# 一次改一批，用 plt.setp，第一个参数，给一串对象。比如柱状图，给回来的 bars，
# 就是一串矩形：先全部变成浅灰，再把第 3 根，换成红色。
# %% [10]
fig, ax = plt.subplots()
sales = [3, 5, 9, 4, 6]
bars = ax.bar(["甲", "乙", "丙", "丁", "戊"], sales)
plt.setp(bars, color="lightgray")
bars[2].set_color("tab:red")
ax.set_ylim(0, 10)
plt.setp(ax.get_xticklabels(), fontsize=20)
plt.show()

# 不想要了，就 .remove()，从图上拿掉。第 28 集，用它去掉过一整个坐标区；
# 线、字、图例，也都可以。
# %% [11]
ax.text(0, 8, "草稿")
print(len(ax.texts))
ax.texts[0].remove()
print(len(ax.texts))

# 自己加形状
# 加上去，要两步：先做出这个形状，再用 ax.add_patch，放到坐标区里。来拼一座小房子。
# %% [12]
from matplotlib.patches import (
    Circle, FancyArrowPatch, Polygon, Rectangle)

fig, ax = plt.subplots()
shapes = [
    Rectangle((2, 0), 4, 3, color="moccasin"),
    Polygon([(1.5, 3), (6.5, 3), (4, 5)],
            color="firebrick"),
    Rectangle((3.5, 0), 1, 1.8, color="sienna"),
    Circle((8, 5), 0.7, color="gold"),
    FancyArrowPatch((8, 1), (4.7, 0.9),
                    arrowstyle="-|>",
                    mutation_scale=25)]
for s in shapes:
    ax.add_patch(s)
ax.text(8, 0.6, "门在这里", ha="center")
ax.set(xlim=(0, 10), ylim=(0, 6), aspect="equal")
plt.show()

# 常见的坑
# 坑一：同一个形状，加到两个坐标区里，会报错。一个对象，只能待在一个地方。要两个，就做两个：
# 把做形状的那一行，写在循环里面。
# %% [13]
r = Rectangle((0, 0), 1, 1)
fig, axes = plt.subplots(1, 2)
axes[0].add_patch(r)
# axes[1].add_patch(r)

# 练一练
# 看答案。一根一根地问：你有多高？比平均高，就换颜色。
# %% [14]
v = [4, 7, 3, 8, 5, 9]
fig, ax = plt.subplots()
bars = ax.bar(range(1, 7), v, color="lightgray")
for b in bars:
    if b.get_height() > np.mean(v):
        b.set_color("tab:orange")
ax.axhline(np.mean(v), color="black")
plt.show()
