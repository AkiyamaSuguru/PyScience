# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 37 集：实战二：真实数据——画一块地形

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 37 集：实战二：真实数据——画一块地形
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 数据里有什么
# 开头这几行，照旧。数据是 Matplotlib 自带的示例，文件名叫
# jacksboro_fault_dem。Jacksboro 是美国田纳西州的一个小镇；
# fault 是断层，地层断开、错动的地方；dem 是 digital elevation
# model，数字高程模型：把地面分成小格子，一格记一个高度。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# 用第 17 集的 cbook.get_sample_data 读进来。像字典一样，
# list(dem)，列出里面有哪些名字。
# %% [2]
from matplotlib import cbook

dem = cbook.get_sample_data(
    "jacksboro_fault_dem.npz")
print(list(dem))

# 先看大表：多少行，多少列，什么类型，最低和最高。int16，是小一点的整数，省地方。
# 后面要做乘除，先换成小数，.astype(float)：as type，换成某种类型。
# %% [3]
z = dem["elevation"]
print(z.shape, z.dtype, z.min(), z.max())
z = z.astype(float)

# 什么都不设，先画一张最简单的。
# %% [4]
fig, ax = plt.subplots(figsize=(7, 6))
im = ax.imshow(z)
fig.colorbar(im)
plt.show()

# 核对位置
# 再看四条边。横的是经度，负的，是西经；竖的是纬度，北纬。单位是度。
# %% [5]
for k in ["xmin", "xmax", "ymin", "ymax",
          "dx", "dy"]:
    print(k, dem[k])

# 算一算，它们的差，正好是多少个格子。
# %% [6]
print((dem["ymin"] - dem["ymax"]) / dem["dy"])

# 先在表里，找到最高的那一格。z.argmax()，最大的数在第几个，可是它把整张表，
# 当成了长长的一串来数。np.unravel_index，unravel 是拆开：按表的形状，
# 把这个号码，拆成第几行、第几列。
# %% [7]
k = z.argmax()
i, j = np.unravel_index(k, z.shape)
print(k, i, j, z[i, j])

# imshow 的第 0 行，在最上面，地图的上面是北。假设 ymax，36.45，是北边，
# 往南数 297 格半，加半格，是因为要走到格子的中心；西边，是 xmin，往东数 219 格半。
# %% [8]
d = dem["dx"]
north = dem["ymax"]
west = dem["xmin"]
print(north - (i + 0.5) * d)
print(west + (j + 0.5) * d)

# 换成公里；颜色和等高线
# 符号说清楚：d，是一个格子多少度；dy，一个格子南北长多少米，dx，东西宽多少米。36.3 度，
# 是这块地中间的纬度。余弦要弧度，用 np.deg2rad 换。
# %% [9]
dy = 111_000 * d
dx = dy * np.cos(np.deg2rad(36.3))
print(round(dx, 1), round(dy, 1))
nrow, ncol = z.shape
width = ncol * dx / 1000
height = nrow * dy / 1000
print(round(width, 1), round(height, 1))

# 这四条边，交给 extent，左、右、下、上，单位就成了公里。颜色，先试三种。第一种，默认的
# viridis；第二种，gist_earth，专门画大地的颜色；第三种，还是它，把 vmin，
# 颜色的起点，放到负 300。
# %% [10]
ext = [0, width, 0, height]
fig, axes = plt.subplots(1, 3, figsize=(15, 4.6),
                         layout="constrained")
names = ["viridis", "gist_earth", "gist_earth"]
lows = [None, None, -300]
for ax, c, v in zip(axes, names, lows):
    im = ax.imshow(z, cmap=c, vmin=v, extent=ext)
    ax.set_title(f"{c}  vmin={v}")
plt.show()

# 加上等高线，就能读出高度。第 25 集讲过 contour。它要每一列的横坐标，
# 和每一行的纵坐标，都算到格子的中心。留意纵坐标：第 0 行在最北边，所以是从 height
# 往下减。每 200 米，一条线。
# %% [11]
x = (np.arange(ncol) + 0.5) * dx / 1000
y = height - (np.arange(nrow) + 0.5) * dy / 1000
fig, ax = plt.subplots(figsize=(7.5, 6.5))
im = ax.imshow(z, cmap="gist_earth", vmin=-300,
               extent=ext)
ax.contour(x, y, z, levels=np.arange(400, 1100, 200),
           colors="black", linewidths=0.6)
ax.set(xlabel="离西边（公里）", ylabel="离南边（公里）")
plt.show()

# 打一束光
# 平的图，怎样看出高低？像太阳斜着照过来：朝着光的坡，亮；背着光的坡，暗。Matplotlib
# 里，有一个现成的光源，叫 LightSource。两个参数：azdeg，光从哪个方向来，0
# 是正北，顺时针数，315 就是西北；altdeg，光有多高，45 度。
# %% [12]
from matplotlib.colors import LightSource

light = LightSource(azdeg=315, altdeg=45)
shadow = light.hillshade(z, vert_exag=3,
                         dx=dx, dy=dy)
print(shadow.shape, shadow.min(), shadow.max())

# 用灰色画出来。
# %% [13]
fig, ax = plt.subplots(figsize=(7.5, 6.5))
ax.imshow(shadow, cmap="gray", extent=ext)
plt.show()

# 再把颜色和明暗合在一起，用 .shade。多两个参数：用哪个色图，要给色图对象，从
# plt.colormaps 里取；blend_mode="soft"，blend 是混合，
# 柔和的混合，画地形最自然。
# %% [14]
rgb = light.shade(
    z, cmap=plt.colormaps["gist_earth"],
    blend_mode="soft", vert_exag=3,
    dx=dx, dy=dy, vmin=-300)
print(rgb.shape)

# 最高峰和剖面
# 完整的代码。红色的虚线，是切的地方；三角，是最高峰，注上名字和高度。
# %% [15]
fig, ax = plt.subplots(figsize=(6.5, 7))
im = ax.imshow(z, cmap="gist_earth", vmin=-300,
               extent=ext)
ax.imshow(rgb, extent=ext)
bar = fig.colorbar(im, label="高度（米）", shrink=0.6)
bar.ax.set_ylim(200, 1076)
ax.axhline(y[i], color="red", linestyle="--",
           linewidth=1)
ax.plot(x[j], y[i], "^", color="red", markersize=10)
ax.annotate("Cross Mountain\n1076 米",
            xy=(x[j], y[i]), xytext=(18, 9.5),
            arrowprops={"arrowstyle": "->"},
            bbox={"boxstyle": "round",
                  "facecolor": "white"})
ax.set(ylabel="离南边（公里）")
p = ax.inset_axes([0, -0.35, 1, 0.25], sharex=ax)
p.fill_between(x, z[i], 200, color="tan")
p.set(ylim=(200, 1150), xlabel="离西边（公里）",
      ylabel="高度（米）")
fig.savefig("terrain.png", dpi=200,
            bbox_inches="tight")
plt.show()

# 练一练
# 看答案。
# %% [16]
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.fill_between(y, z[:, j], 200, color="tan")
ax.plot(y[i], z[i, j], "^", color="red",
        markersize=10)
ax.set(xlim=(0, height), ylim=(200, 1150),
       xlabel="离南边（公里）", ylabel="高度（米）")
plt.show()
