# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 18 集：两个坐标轴：双纵轴与换算轴

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 18 集：两个坐标轴：双纵轴与换算轴
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 双纵轴
# 开头这几行，照旧。数据是一个城市 12 个月的平均气温，和每个月的降雨量，是编的数。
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
temp = np.array([2, 5, 10, 16, 21, 25,
                 29, 28, 23, 17, 10, 4])
rain = np.array([38, 45, 78, 90, 112, 176,
                 185, 150, 95, 62, 48, 30])

# 先老老实实，画在同一个坐标区里。纵轴要装下 185，气温最高才 29，就被压扁了。而且，
# 纵轴该写什么单位？写度也不对，写毫米也不对。
# %% [3]
fig, ax = plt.subplots()
ax.plot(month, temp, label="气温")
ax.plot(month, rain, label="降雨")
ax.legend()
plt.show()

# 办法是，再加一根纵轴。ax.twinx()，twin 是双胞胎，x 是说两个共用横轴。
# 它给回一个新的坐标区，和原来的重叠在一起，只是纵轴在右边。习惯上，起名叫 ax2。
# %% [4]
fig, ax = plt.subplots(layout="constrained")
ax.bar(month, rain, color="lightblue")
ax.set_ylabel("降雨量（毫米）")
ax2 = ax.twinx()
ax2.plot(month, temp, color="tab:red",
         marker="o")
ax2.set_ylabel("气温（°C）")
ax.set_xlabel("月份")
plt.show()

# 可是，读的人怎么知道，红线看哪一边？用颜色来说明：右边的轴，标签和刻度，都用红色；左边的，
# 用蓝色。标签，用 color；刻度，用 ax.tick_params，里面写 axis="y"
# 和 colors。
# %% [5]
fig, ax = plt.subplots(layout="constrained")
ax.bar(month, rain, color="lightblue",
       label="降雨量")
ax.set_ylabel("降雨量（毫米）", color="tab:blue")
ax.tick_params(axis="y", colors="tab:blue")
ax2 = ax.twinx()
ax2.plot(month, temp, color="tab:red",
         marker="o", label="气温")
ax2.set_ylabel("气温（°C）", color="tab:red")
ax2.tick_params(axis="y", colors="tab:red")
ax.set_xticks(month)
plt.show()

# get_legend_handles_labels()，取出两样：handles，
# 是图例里要画的样子；labels，是名字。h1 + h2，两个列表接起来，交给
# ax2.legend 一起写。
# %% [6]
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax2.legend(h1 + h2, l1 + l2,
           loc="upper left")
fig

# 它怎样骗人
# 来做一个实验。两组完全没有关系的数据：冰淇淋的销量，和随便编的一家网站的访问量，都大致在往上走。
# 同样的数据，画两遍，只改右边的范围。
# %% [7]
ice = np.array([20, 24, 23, 28, 31, 33, 38, 40])
web = np.array([500, 520, 560, 555,
                600, 640, 650, 700])
fig, axes = plt.subplots(1, 2, figsize=(11, 4),
                         layout="constrained")
for ax, lim in zip(axes, [(480, 720), (0, 3000)]):
    ax.plot(ice, color="tab:orange", linewidth=3)
    right = ax.twinx()
    right.plot(web, color="tab:green", linewidth=3)
    right.set_ylim(lim)
    ax.set_title(f"右轴范围 {lim}")
plt.show()

# 上下两张，共用横轴
# 更稳妥的办法，是分成上下两张图，横轴对齐。plt.subplots(2, 1,
# sharex=True)：share 是共用，两个坐标区，共用横轴的范围，改一个，另一个跟着变。
# %% [8]
fig, axes = plt.subplots(2, 1, sharex=True,
                         layout="constrained")
axes[0].plot(month, temp, color="tab:red",
             marker="o")
axes[1].bar(month, rain, color="tab:blue")
axes[0].set_ylabel("气温（°C）")
axes[1].set_ylabel("降雨（毫米）")
axes[1].set_xlabel("月份")
axes[1].set_xticks(month)
plt.show()

# 反过来，sharey=True，是共用纵轴。几个城市、几个班，要比高低，就要用同样的纵轴，第
# 14 集说过，范围不同，看着会错。现在，一个参数就解决了。
# %% [9]
temp2 = np.array([11, 13, 17, 20, 22, 23,
                  23, 23, 21, 18, 14, 11])
fig, axes = plt.subplots(1, 2, figsize=(9, 4),
                         sharey=True,
                         layout="constrained")
axes[0].plot(month, temp, marker="o")
axes[1].plot(month, temp2, marker="o")
axes[0].set_title("城市甲")
axes[1].set_title("城市乙")
plt.show()

# 换算轴
# ax.secondary_yaxis，secondary 是第二的、附加的。第一个参数，
# 放在哪边，"right" 是右边；functions，给两个函数：第一个，从左换到右；第二个，
# 从右换回左。
# %% [10]
def c2f(c):
    """摄氏度换成华氏度。

    Parameters
    ----------
    c : float or np.ndarray
        摄氏度。

    Returns
    -------
    float or np.ndarray
        华氏度。
    """
    return c * 9 / 5 + 32

# %% [11]
def f2c(f):
    """华氏度换成摄氏度。

    Parameters
    ----------
    f : float or np.ndarray
        华氏度。

    Returns
    -------
    float or np.ndarray
        摄氏度。
    """
    return (f - 32) * 5 / 9

# 为什么要两个？第一个，用来算右边那根轴，从几到几；第二个，用来算每个整齐的刻度，
# 该画在多高的地方。注意，交给它的是函数本身，只写名字，不加括号。
# %% [12]
fig, ax = plt.subplots(layout="constrained")
ax.plot(month, temp, marker="o")
ax.set_ylabel("摄氏度（°C）")
right = ax.secondary_yaxis(
    "right", functions=(c2f, f2c))
right.set_ylabel("华氏度（°F）")
plt.show()

# 横轴也可以，ax.secondary_xaxis，放在 "top"，上边。比如跑步，下面写公里，
# 上面写英里，1 英里约等于 1.609 公里。换算只是乘一个数，用 lambda
# 写成一行的小函数就行，第 15 集用过。
# %% [13]
km = np.arange(1, 11)
sec = [330, 325, 328, 335, 340,
       338, 345, 350, 342, 320]
fig, ax = plt.subplots(layout="constrained")
ax.plot(km, sec, marker="o")
ax.set_xlabel("公里")
ax.set_ylabel("每公里用时（秒）")
top = ax.secondary_xaxis("top", functions=(
    lambda k: k / 1.609, lambda m: m * 1.609))
top.set_xlabel("英里")
plt.show()

# 练一练
# 升和元，只差一个 7.5 倍，说的是同一件事，所以用换算轴。剩下的油，等于 50 减去
# 0.08 乘以公里数。换算，一个乘 7.5，一个除以 7.5。
# %% [14]
km = np.linspace(0, 500, 50)
oil = 50 - 0.08 * km
fig, ax = plt.subplots(layout="constrained")
ax.plot(km, oil)
ax.set_ylim(bottom=0)
ax.set_xlabel("公里")
ax.set_ylabel("剩下的油（升）")
right = ax.secondary_yaxis("right", functions=(
    lambda v: v * 7.5, lambda y: y / 7.5))
right.set_ylabel("值多少（元）")
plt.show()
