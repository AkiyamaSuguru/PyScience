# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 22 集：色图与颜色条：用颜色表示数值

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 22 集：色图与颜色条：用颜色表示数值
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 两步：数怎样变成颜色
# 开头这几行，照旧。数据是一张小表：七天，每天五个时段的气温，一共 35 个数。一行是一个时段，
# 一列是一天。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# %% [2]
temp = np.array([
    [8, 9, 7, 10, 12, 11, 9],
    [14, 15, 12, 17, 19, 18, 15],
    [19, 21, 16, 23, 26, 24, 20],
    [16, 17, 13, 19, 22, 20, 17],
    [11, 12, 9, 13, 15, 14, 12]])
print(temp.shape, temp.min(), temp.max())

# shape 是形状，5 行 7 列；最低 7 度，最高 26 度。ax.imshow，
# 把一张数表，画成一格一格的颜色，第 24 集专门讲，这里先用着。颜色条，第 8 集用过，把
# imshow 的结果交给它。
# %% [3]
fig, ax = plt.subplots(figsize=(8, 5))
im = ax.imshow(temp)
ax.set_xticks(range(7), ["一", "二", "三", "四",
                         "五", "六", "日"])
ax.set_yticks(range(5), ["早晨", "上午", "中午",
                         "傍晚", "夜里"])
fig.colorbar(im, label="气温（°C）", shrink=0.75)
plt.show()

# 第二步，拿着 0.42，到色图里去取颜色。色图，可以想成一条长长的色带，左头是 0，右头是 1。
# 0.42 就在中间偏左的地方，取出来是一种蓝绿色。
# %% [4]
band = np.linspace(0, 1, 256).reshape(1, 256)
fig, ax = plt.subplots(figsize=(9, 2))
ax.imshow(band, aspect="auto",
          extent=[0, 1, 0, 1])
ax.axvline(0.42, color="red", linewidth=4)
ax.set_yticks([])
plt.show()

# 用代码亲手走一遍这两步。plt.Normalize，给最小和最大，得到一个会换算的东西；
# plt.colormaps["viridis"]，取出色图，它也像函数一样，给它 0 到 1
# 的数，它给回颜色。
# %% [5]
norm = plt.Normalize(7, 26)
cmap = plt.colormaps["viridis"]
t = norm(15)
print(round(float(t), 2))
print(np.round(cmap(t), 2))

# 四类色图
# 画出来看看。一套一行，还是刚才那条从 0 到 1 的色带，只换 cmap。
# %% [6]
names = ["viridis", "gray_r", "RdBu_r",
         "twilight", "tab10"]
fig, axes = plt.subplots(5, 1, figsize=(9, 5),
                         layout="constrained")
for ax, n in zip(axes, names):
    ax.imshow(band, aspect="auto", cmap=n)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_ylabel(n, rotation=0, ha="right",
                  va="center")
plt.show()

# 还有一套很有名的，要避开：彩虹一样的 jet。很多老图、老软件都用它。它的毛病，在亮度。
# 我们把颜色换成亮度，画成曲线看看：人眼对绿最敏感，红次之，蓝最弱，所以常用的算法是，0.3
# 乘红，加 0.59 乘绿，加 0.11 乘蓝。
# %% [7]
t = np.linspace(0, 1, 256)
fig, axes = plt.subplots(2, 2, figsize=(10, 5),
                         height_ratios=[1, 3],
                         layout="constrained")
for col, n in enumerate(["viridis", "jet"]):
    rgb = plt.colormaps[n](t)
    light = (0.3 * rgb[:, 0] + 0.59 * rgb[:, 1]
             + 0.11 * rgb[:, 2])
    axes[0, col].imshow(band, aspect="auto", cmap=n)
    axes[0, col].axis("off")
    axes[0, col].set_title(n)
    axes[1, col].plot(t, light, linewidth=3)
    axes[1, col].set_ylim(0, 1)
    axes[1, col].set_ylabel("亮度")
plt.show()

# 范围对准哪里
# 第二个星期，每个时段都热了 8 度。两张图各自定范围，看一看。
# %% [8]
week2 = temp + 8
fig, axes = plt.subplots(1, 2, figsize=(10, 4),
                         layout="constrained")
axes[0].imshow(temp)
axes[1].imshow(week2)
axes[0].set_title("第一周")
axes[1].set_title("第二周：热了 8 度")
plt.show()

# 解决的办法，是用同一把尺子：vmin 和 vmax，写成一样的。然后，一个颜色条，就够两张图用：
# ax=axes，是说它属于这两个坐标区。
# %% [9]
fig, axes = plt.subplots(1, 2, figsize=(10, 4),
                         layout="constrained")
for ax, data in zip(axes, [temp, week2]):
    im = ax.imshow(data, vmin=5, vmax=35)
axes[0].set_title("第一周")
axes[1].set_title("第二周：热了 8 度")
fig.colorbar(im, ax=axes, label="气温（°C）")
plt.show()

# 用 CenteredNorm，centered 是居中：它让 0 正好在正中间，两边一样宽。从
# matplotlib.colors 里取，写在 norm= 后面。这里故意造一份偏的数据：
# 大多是正的，最低负 3，最高 9。
# %% [10]
import matplotlib.colors as mcolors
diff = np.array([[-3, -1, 0, 2, 4, 6, 9]])
fig, axes = plt.subplots(2, 1, figsize=(9, 4),
                         layout="constrained")
a = axes[0].imshow(diff, cmap="RdBu_r")
b = axes[1].imshow(diff, cmap="RdBu_r",
                   norm=mcolors.CenteredNorm(0))
for ax, im in zip(axes, [a, b]):
    fig.colorbar(im, ax=ax)
    ax.set_xticks(range(7), diff[0])
    ax.set_yticks([])
axes[0].set_title("默认的范围")
axes[1].set_title("0 居中")
plt.show()

# 第三种情况，跨度很大，从几个到几万，像第 16 集那样，用对数：LogNorm。
# 人口密度就是这样，单位是每平方公里多少人，这几个是编的数。第四种，按等级分：
# BoundaryNorm，boundary 是界线，给几条界线，一段一种颜色，比如空气质量，
# 优、良、轻度。
# %% [11]
density = np.array([[3, 40, 250, 1800, 9000, 24000]])
air = np.array([[20, 45, 80, 60, 130, 95]])
fig, axes = plt.subplots(2, 1, figsize=(9, 4),
                         layout="constrained")
a = axes[0].imshow(density, norm="log")
levels = [0, 50, 100, 150]
b = axes[1].imshow(air, cmap="viridis",
    norm=mcolors.BoundaryNorm(levels, 256))
fig.colorbar(a, ax=axes[0], label="人/平方公里")
fig.colorbar(b, ax=axes[1], label="空气质量指数")
for ax, d in zip(axes, [density, air]):
    ax.set_xticks(range(6), d[0])
    ax.set_yticks([])
plt.show()

# 设好颜色条
# 超出范围的数，默认用两头的颜色，看不出来是超出了。可以单独给它们颜色：
# with_extremes，extremes 是极端。over，超过最大的；under，
# 低于最小的；bad，缺的数，就是 nan。
# %% [12]
cmap = plt.colormaps["viridis"].with_extremes(
    over="red", under="black", bad="white")
t2 = temp.astype(float)
t2[0, 3] = np.nan
fig, ax = plt.subplots(figsize=(8, 5))
im = ax.imshow(t2, cmap=cmap, vmin=10, vmax=22)
fig.colorbar(im, label="气温（°C）", shrink=0.75,
             ticks=[10, 14, 18, 22], extend="both")
plt.show()

# 练一练
# temp.mean()，是 35 个数的平均。热的红、冷的蓝，用 RdBu_r；不加 _r，
# 就反过来了。
# %% [13]
d = temp - temp.mean()
print(temp.mean().round(2))
fig, ax = plt.subplots(figsize=(8, 5))
im = ax.imshow(d, cmap="RdBu_r",
               norm=mcolors.CenteredNorm(0))
fig.colorbar(im, label="比平均高多少（°C）",
             shrink=0.75)
plt.show()
