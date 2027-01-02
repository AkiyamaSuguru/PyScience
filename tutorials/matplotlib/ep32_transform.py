# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 32 集：坐标变换：数据怎样变成屏幕上的位置

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 32 集：坐标变换：
# 数据怎样变成屏幕上的位置
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 四套坐标
# 开头这几行，照旧。说一个地方在哪里，可以有不同的说法：“三楼最左边那间”，“从大门走 50
# 步”，说的是同一间屋子。图上也一样，有四套说法。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# 为了好算，把范围都定死：画布 6 乘 4 英寸，dpi 是 100，就是 600 乘 400
# 个像素；横轴从 0 到 8，纵轴从负 4 到 6。
# %% [2]
days = np.arange(1, 8)
temps = [2, 4, 3, -1, -3, 0, 3]
fig, ax = plt.subplots(figsize=(6, 4), dpi=100)
ax.plot(days, temps, marker="o")
ax.plot(2, 4, "o", color="red", markersize=12)
ax.set(xlim=(0, 8), ylim=(-4, 6))
ax.grid(alpha=0.4)
plt.show()

# 从数据算到像素
# 第二步，从比例到像素。要先知道，坐标区的四条边，在第几个像素。让 ax.transAxes
# 换算它的两个角：左下角 (0, 0)，和右上角 (1, 1)。
# %% [3]
print(ax.transAxes.transform([(0, 0), (1, 1)]))

# 核对一下：让 ax.transData，直接把 (2, 4) 换成像素。
# %% [4]
print(ax.transData.transform((2, 4)))

# 角标：用坐标区坐标
# 方法是，写字的时候，加一个参数：transform=ax.transAxes。意思是：
# 前面那两个数，请按坐标区的比例来理解。第 19 集画红点的时候，就用过它。
# %% [5]
rng = np.random.default_rng(0)
fig, axes = plt.subplots(1, 3, figsize=(11, 3.8),
                         layout="constrained")
for k, ax in enumerate(axes):
    ax.plot(10**k * rng.normal(size=50).cumsum())
    ax.text(0.03, 0.95, f"({'abc'[k]})",
            transform=ax.transAxes, va="top",
            fontsize=18, fontweight="bold")
plt.show()

# 混着用；离点几磅
# 这种混合的换算，现成的有：ax.get_xaxis_transform()，横着用数据，
# 竖着用比例；反过来，ax.get_yaxis_transform()，竖着用数据，横着用比例。
# %% [6]
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(days, temps, marker="o")
ax.axvline(4, color="tab:red", linestyle="--")
ax.text(4, 1.02, "冷空气到来",
        transform=ax.get_xaxis_transform(),
        ha="center", color="tab:red")
ax.axhline(0, color="gray")
ax.text(1.01, 0, "0 度",
        transform=ax.get_yaxis_transform(),
        va="center", color="gray")
plt.show()

# 不只是文字，线和点，也能挪几磅。用 offset_copy：拿一个现成的换算，再加上一点偏移，
# 做成一个新的换算。来给红线，配一个影子，往右挪 4 磅，往下挪 4 磅。
# %% [7]
from matplotlib.transforms import offset_copy

fig, ax = plt.subplots(figsize=(8, 4.5))
shadow = offset_copy(ax.transData, fig=fig,
                     x=4, y=-4, units="points")
ax.plot(days, temps, color="lightgray",
        linewidth=5, transform=shadow)
ax.plot(days, temps, color="tab:red",
        linewidth=5)
plt.show()

# 反过来：从像素到数据
# 先用第一张图的范围，再建一张图，不显示；把 (2, 4) 换成像素，再换回来。
# %% [8]
fig, ax = plt.subplots(figsize=(6, 4), dpi=100)
ax.set(xlim=(0, 8), ylim=(-4, 6))
pixel = ax.transData.transform((2, 4))
back = ax.transData.inverted()
print(pixel, back.transform(pixel))
print(back.transform((300, 200)))
plt.close(fig)

# 常见的坑
# 坑一：换算得太早。画了线以后，坐标轴的范围，要等到显示或者查询的时候，才真正定下来。
# 这之前去问像素，得到的是老范围的答案。
# %% [9]
fig, ax = plt.subplots()
ax.plot(days, temps)
print(ax.transData.transform((2, 4)))
fig.canvas.draw()
print(ax.transData.transform((2, 4)))
plt.close(fig)

# 练一练
# 看答案。正中间，就是 (0.5, 0.5)，坐标区坐标；zorder=0，让它在最底下。
# %% [10]
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.text(0.5, 0.5, "草稿", transform=ax.transAxes,
        fontsize=80, color="lightgray",
        rotation=30, ha="center", va="center",
        zorder=0)
ax.plot(days, temps, marker="o")
ax.set_xlim(0, 20)
plt.show()
