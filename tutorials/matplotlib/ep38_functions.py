# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 38 集：实战三：写自己的画图函数

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 38 集：实战三：写自己的画图函数
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 先画一张
# 开头这几行，照旧。数据：五种商品，四个季度的销量，单位是箱，数是编的。一个季度，一个列表。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# %% [2]
names = ["苹果", "香蕉", "橙子", "葡萄", "西瓜"]
sales = {"一季度": [52, 38, 47, 21, 12],
         "二季度": [41, 45, 33, 30, 58],
         "三季度": [35, 49, 28, 44, 76],
         "四季度": [63, 36, 55, 25, 9]}

# ax.hlines，一次画好几条横线，horizontal lines：给它纵向的位置，
# 从哪里开始，到哪里结束。位置可以直接写名字，和 barh 一样。再用 ax.plot，
# 在末端画上圆点。
# %% [3]
v = sales["一季度"]
fig, ax = plt.subplots(figsize=(7, 4))
ax.hlines(names, 0, v, color="tab:blue",
          linewidth=3)
ax.plot(v, names, "o", color="tab:blue",
        markersize=12)
ax.spines[["top", "right"]].set_visible(False)
ax.set_xlim(0, None)
plt.show()

# 变成函数
# 写成函数，就是这样。先看文档字符串：第一行，一句话说明做什么；Parameters，每个参数，
# 叫什么，是什么类型，什么意思，写了 optional 的，可以不给；Returns，交回什么。
# 写全了，以后自己忘了，用 help(lollipop)，一查就知道。
# %% [4]
def lollipop(ax, names, values, color="tab:blue"):
    """画棒棒糖图：一根细线，末端一个圆点。

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        画在哪个坐标区。
    names : list of str
        每一项的名字。
    values : sequence of float
        每一项的数。
    color : str, optional
        线和点的颜色，默认蓝色。

    Returns
    -------
    matplotlib.lines.Line2D
        所有的圆点。
    """
    ax.hlines(names, 0, values, color=color, linewidth=3)
    dots, = ax.plot(values, names, "o", color=color,
                    markersize=12)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(0, None)
    return dots

# 四个季度，一个循环，里面一行画图，一行写标题，再把横轴都定成 0 到 82，四张图才好比。
# %% [5]
fig, axes = plt.subplots(2, 2, figsize=(10, 6),
                         layout="constrained")
for ax, (q, v) in zip(axes.flat, sales.items()):
    lollipop(ax, names, v)
    ax.set(title=q, xlim=(0, 82))
plt.show()

# **kwargs 是什么
# 能，用两个星号。先看一个小实验。定义函数的时候，写 **kwargs，kwargs 是
# keyword arguments 的简写，带名字的参数。意思是：
# 凡是带名字、我又没有列出来的参数，都收进一个字典里，字典就叫 kwargs。
# %% [6]
def demo(x, **kwargs):
    """看一看，多出来的参数去了哪里。

    Parameters
    ----------
    x : object
        一个普通的参数。
    **kwargs
        其他带名字的参数。

    Returns
    -------
    None
    """
    print(x, kwargs)


demo(1, marker="s", markersize=20)

# 还有一个小问题：点的大小，我们想默认是 12，可是又允许别人改。写法是，先做一个字典，
# 默认的放前面，别人给的放后面：{"markersize": 12, **kwargs}。
# 名字一样的时候，后面的，盖住前面的。
# %% [7]
kwargs = {"markersize": 20}
print({"markersize": 12, **kwargs})
kwargs = {"marker": "s"}
print({"markersize": 12, **kwargs})

# 存成模块；斜率图
# 先写第一个函数。多了 **kwargs，文档字符串里，也要给它写一条。
# %% [8]
from pathlib import Path

Path("myplots.py").write_text('''\
"""自己的画图函数。"""
import matplotlib.pyplot as plt


def lollipop(names, values, ax=None,
             color="tab:blue", **kwargs):
    """画棒棒糖图：一根细线，末端一个圆点。

    Parameters
    ----------
    names : list of str
        每一项的名字。
    values : sequence of float
        每一项的数。
    ax : matplotlib.axes.Axes, optional
        画在哪个坐标区；不写，就用当前的。
    color : str, optional
        线和点的颜色，默认蓝色。
    **kwargs
        其他参数，原样交给 ax.plot，用来改圆点。

    Returns
    -------
    matplotlib.lines.Line2D
        所有的圆点。
    """
    if ax is None:
        ax = plt.gca()
    ax.hlines(names, 0, values, color=color, linewidth=3)
    style = {"marker": "o", "markersize": 12, **kwargs}
    dots, = ax.plot(values, names, linestyle="none",
                    color=color, **style)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(0, None)
    return dots
''', encoding="utf-8")

# 接着写第二个函数，加到同一个文件的后面：-a，append，是接在后面写；不写，
# 就会把前面的盖掉。
# %% [9]
with open("myplots.py", "a", encoding="utf-8") as file:
    file.write('''\


def slope(names, before, after, labels, ax=None,
          highlight=()):
    """画斜率图：每一项一条线，从前连到后。

    Parameters
    ----------
    names : list of str
        每一项的名字。
    before, after : sequence of float
        前、后两次的数。
    labels : sequence of str
        左右两边写什么，两个字符串。
    ax : matplotlib.axes.Axes, optional
        画在哪个坐标区；不写，就用当前的。
    highlight : sequence of str, optional
        要突出哪几项，默认都是灰色。

    Returns
    -------
    list of matplotlib.lines.Line2D
        每一项的线。
    """
    if ax is None:
        ax = plt.gca()
    lines = []
    for name, a, b in zip(names, before, after):
        c = "tab:red" if name in highlight else "gray"
        line, = ax.plot([0, 1], [a, b], "o-", color=c)
        ax.text(-0.05, a, f"{name} {a}", color=c,
                ha="right", va="center")
        ax.text(1.05, b, f"{b}", color=c, va="center")
        lines.append(line)
    ax.set(xlim=(-0.5, 1.3), xticks=[0, 1],
           xticklabels=labels, yticks=[])
    ax.spines[:].set_visible(False)
    return lines
''')

# 文件写好了，就能导入，和 numpy 一样，用 import。文件要和笔记本，在同一个文件夹里。
# 用一下棒棒糖：换成绿色，方块，大一点，还带一点透明。后面三个，函数里都没有列出来，也能用。
# %% [10]
import myplots

fig, ax = plt.subplots(figsize=(7, 4))
dots = myplots.lollipop(
    names, sales["三季度"], ax=ax, color="tab:green",
    marker="s", markersize=18, alpha=0.7)
print(type(dots).__name__)
plt.show()

# 再用斜率图，比一季度和三季度，突出西瓜。
# %% [11]
fig, ax = plt.subplots(figsize=(6, 5))
myplots.slope(names, sales["一季度"],
              sales["三季度"],
              ["一季度", "三季度"], ax=ax,
              highlight=["西瓜"])
plt.show()

# 拼起来
# 因为都接收 ax，两种图可以放进任何布局。用第 29 集的 subplot_mosaic：
# 左边一张大的，右边上下两张。
# %% [12]
fig, axd = plt.subplot_mosaic(
    [["左", "上"], ["左", "下"]],
    figsize=(11, 6), layout="constrained")
myplots.slope(names, sales["一季度"],
              sales["三季度"],
              ["一季度", "三季度"], ax=axd["左"],
              highlight=["西瓜"])
for k, q in [("上", "一季度"), ("下", "三季度")]:
    myplots.lollipop(names, sales[q], ax=axd[k])
    axd[k].set(title=q, xlim=(0, 82))
fig.suptitle("入夏以后，西瓜卖得最多（单位：箱，虚构）")
plt.show()

# 常见的坑
# 坑一：同一个名字，给了两次。函数里面，已经写死了一个参数；别人又通过 kwargs，再给一次，
# 就会报错。
# %% [13]
def bad(ax, x, y, **kwargs):
    """线宽写死了，又允许别人再给。

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        画在哪个坐标区。
    x, y : sequence of float
        横坐标和纵坐标。
    **kwargs
        其他参数，交给 ax.plot。

    Returns
    -------
    list of matplotlib.lines.Line2D
        画出来的线。
    """
    return ax.plot(x, y, linewidth=3, **kwargs)

# 运行一下，再给一次线宽。报错说：linewidth，收到了不止一个值。改法，就是前面的那一招：
# **{"linewidth": 3, **kwargs}，后面的盖住前面的。
# %% [14]
fig, ax = plt.subplots()
# bad(ax, [1, 2], [3, 4], linewidth=8)

# 练一练
# 看答案。sorted 排序，key=temps.get，按每个城市的气温来排。从低到高，
# 因为横着画的时候，第一个在最下面，这样最高的，就在最上面。
# %% [15]
temps = {"北京": 27, "上海": 29, "广州": 29,
         "昆明": 20, "哈尔滨": 23, "拉萨": 16}
city = sorted(temps, key=temps.get)
fig, ax = plt.subplots(figsize=(7, 4.5))
dots = myplots.lollipop(
    city, [temps[c] for c in city], ax=ax,
    color="tab:orange", markersize=16)
dots.set_markeredgecolor("black")
ax.set_xlabel("七月平均气温（°C）")
plt.show()
