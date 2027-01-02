# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 19 集：标题、标签与图例

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 19 集：标题、标签与图例
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 标题和轴标签
# 开头这几行，照旧。数据是三个城市 12 个月的平均气温，是编的数，接近真实的样子。用字典装，
# 名字对应一组数。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# %% [2]
month = np.arange(1, 13)
temps = {
    "北京": [-3, 0, 7, 15, 21, 25, 27, 26, 21, 14, 5, -1],
    "昆明": [9, 11, 14, 17, 19, 20, 20, 20, 18, 16, 12, 9],
    "广州": [14, 15, 18, 22, 26, 28, 29, 29, 27, 24, 20, 15],
}

# 先按平时的写法画。标题，写的是“三个城市的气温”。这句话没错，可是看图的人早就知道了。
# 更好的标题，写你想让别人看到什么。
# %% [3]
fig, ax = plt.subplots()
for city, t in temps.items():
    ax.plot(month, t, label=city)
ax.set_title("三个城市的气温")
ax.legend()
plt.show()

# 昆明最高 20 度，最低 9 度，差 11 度；北京从负 3 度到 27 度，差 30 度。
# 这就是这张图要说的话，把它写成标题。标题默认在正中间。长一点的标题，靠左更好读：
# loc="left"，loc 是 location，位置。
# %% [4]
fig, ax = plt.subplots()
for city, t in temps.items():
    ax.plot(month, t, label=city)
ax.set_title("昆明冬暖夏凉，全年只差 11 度",
             loc="left", pad=12)
ax.set(xlabel="月份", ylabel="平均气温（°C）",
       xticks=month)
ax.legend()
plt.show()

# 一张图里有好几个坐标区，还有整张图的标题：fig.suptitle，第 3 集见过，sup
# 是上面的。横轴标签也有整张图共用的：fig.supxlabel；纵轴，
# fig.supylabel。
# %% [5]
fig, axes = plt.subplots(1, 3, figsize=(11, 4),
                         sharey=True,
                         layout="constrained")
for ax, (city, t) in zip(axes, temps.items()):
    ax.plot(month, t)
    ax.set_title(city)
fig.suptitle("昆明冬暖夏凉")
fig.supxlabel("月份")
fig.supylabel("平均气温（°C）")
plt.show()

# 图例的位置和样子
# 一共九个位置：上中下，是 upper、center、lower；左中右，是
# left、center、right。组合起来，比如 "upper left"，左上角。
# %% [6]
fig, ax = plt.subplots(figsize=(8, 5))
for v in ["upper", "center", "lower"]:
    for h in ["left", "center", "right"]:
        p = f"{v} {h}"
        if p == "center center":
            p = "center"
        g = ax.legend([], [], title=p, loc=p)
        ax.add_artist(g)
ax.set_xticks([])
ax.set_yticks([])
plt.show()

# 图例的样子，也有几个常用的参数：ncols，排成几列，第 9 集用过；title，
# 图例自己的标题；frameon=False，不要边框，frame 是框；fontsize，
# 字的大小。
# %% [7]
fig, ax = plt.subplots()
for city, t in temps.items():
    ax.plot(month, t, label=city)
ax.set_ylim(-5, 38)
ax.legend(loc="upper center", ncols=3,
          title="城市", frameon=False)
plt.show()

# 放到图外
# 最容易弄错的是：写了 bbox_to_anchor，loc 的意思就变了。
# 它不再说放在图的哪个角，而是说：用图例自己的哪个角，去对准那个点。loc="upper
# left"，就是图例的左上角，对准 (1.02, 1)。
# %% [8]
fig, ax = plt.subplots(layout="constrained")
for city, t in temps.items():
    ax.plot(month, t, label=city)
ax.legend(loc="upper left",
          bbox_to_anchor=(1.02, 1))
ax.plot(1.02, 1, "ro", clip_on=False,
        transform=ax.transAxes)
plt.show()

# 几个坐标区，共用一个图例，用整张图的：fig.legend。它会把所有坐标区里有 label
# 的都收进来，位置写 "outside"，外面，开头，比如 "outside lower
# center"，外面、下边、正中间。这种写法，也要配合约束布局。
# %% [9]
year = np.array([1, 2, 3, 4])
a = {"甲": [3, 4, 6, 7], "乙": [2, 5, 5, 8]}
b = {"甲": [20, 22, 21, 25], "乙": [18, 19, 24, 26]}
fig, axes = plt.subplots(1, 2, figsize=(9, 4),
                         layout="constrained")
for name in ["甲", "乙"]:
    axes[0].plot(year, a[name], label=name)
    axes[1].plot(year, b[name])
axes[0].set_title("销量")
axes[1].set_title("客人")
fig.legend(loc="outside lower center", ncols=2)
plt.show()

# 自己做图例项
# handles，第 18 集见过，是图例里要画的样子。Patch 是一个色块，从
# matplotlib.patches 导入；给它颜色和名字，就是一个图例项。它只放在图例里，
# 不画到图上。
# %% [10]
from matplotlib.patches import Patch

change = np.array([3, -2, 5, -4, 1])
colors = np.where(change > 0, "tab:red",
                  "tab:green")
fig, ax = plt.subplots()
ax.bar(range(5), change, color=colors)
ax.legend(handles=[
    Patch(color="tab:red", label="涨"),
    Patch(color="tab:green", label="跌")])
plt.show()

# 直接写名字
# 做法是，画完一条线，接着写一行 ax.text，第 8 集讲过：横坐标、纵坐标、文字。横坐标写
# 12.2，就是最后一个月再往右一点；纵坐标用 t[-1]，最后一个数。颜色，用
# line.get_color()，取出这条线的颜色，字和线就对上了。
# %% [11]
fig, ax = plt.subplots(layout="constrained")
for city, t in temps.items():
    line, = ax.plot(month, t, linewidth=3)
    ax.text(12.2, t[-1], city, va="center",
            color=line.get_color())
ax.set_title("昆明冬暖夏凉，全年只差 11 度",
             loc="left")
ax.set(xlabel="月份", ylabel="平均气温（°C）",
       xticks=month)
ax.spines[["top", "right"]].set_visible(False)
plt.show()

# 常见的坑
# 坑二：只给了名字，没给对应的线。ax.legend(["甲", "乙"])，它按画的先后，
# 一个个配上去。中间插进一条参考线，名字就全错位了，而且不报错。用 label，谁画的谁起名，
# 最稳妥。
# %% [12]
fig, ax = plt.subplots()
ax.axhline(15, color="gray", linestyle="--")
ax.plot(month, temps["北京"])
ax.plot(month, temps["昆明"])
ax.legend(["北京", "昆明"])
plt.show()

# 练一练
# 看答案。先记下 me，是不是北京，是真，或者假。c = "tab:red" if me
# else "lightgray"，是写在一行里的判断：真，就取前面的红色，假，就取后面的浅灰。
# 名字的颜色，浅灰看不清，用深一点的 gray。
# %% [13]
fig, ax = plt.subplots(layout="constrained")
for city, t in temps.items():
    me = city == "北京"
    c = "tab:red" if me else "lightgray"
    ax.plot(month, t, color=c,
            linewidth=4 if me else 2)
    ax.text(12.2, t[-1], city, va="center",
            color="tab:red" if me else "gray")
ax.set_title("北京冬夏差 30 度", loc="left")
ax.set(xlabel="月份", ylabel="平均气温（°C）",
       xticks=month)
ax.spines[["top", "right"]].set_visible(False)
plt.show()
