# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 27 集：极坐标与三维：换一种坐标区

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 27 集：极坐标与三维：换一种坐标区
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 极坐标：角度和距离
# 开头这几行，照旧。平时说一个点在哪里，是说横着走多少，竖着走多少。还有一种说法：朝哪个方向，
# 走多远。方向，是一个角度，用希腊字母 θ 表示，读西塔，代码里写 theta；远近，
# 是到中心的距离，用 r 表示，r 是 radius，半径。这就是极坐标。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# 怎么建一个极坐标的坐标区？在 plt.subplots 里，加一个参数 subplot_kw。
# kw 是 keyword，关键字参数。它是一个字典，里面的东西，会转交给每一个坐标区。
# projection 是投影，"polar" 就是极坐标。
# %% [2]
theta = np.deg2rad([0, 60, 135, 270])
r = [1, 2, 3, 2]
fig, ax = plt.subplots(
    subplot_kw={"projection": "polar"})
ax.plot(theta, r, "o", markersize=12)
plt.show()

# 风玫瑰
# 一个气象站，一个月里，记下了风从哪个方向来。八个方向，各有多少次，是编的数。画成一圈柱子，
# 像一朵花，就叫风玫瑰。
# %% [3]
names = ["北", "东北", "东", "东南",
         "南", "西南", "西", "西北"]
times = [6, 9, 14, 30, 18, 7, 4, 5]
theta = np.deg2rad(np.arange(8) * 45)
print(theta.round(2))

# 柱子，还是用 ax.bar。宽度，也是角度：一圈分成八份，每份 45 度，画 40 度，
# 留一点缝。可是，地图上北在上面，而且是顺时针走：北、东、南、西。和数学课的规矩，都不一样，
# 要改两处。
# %% [4]
fig, ax = plt.subplots(
    subplot_kw={"projection": "polar"},
    layout="constrained")
ax.bar(theta, times, width=np.deg2rad(40))
ax.set_theta_zero_location("N")
ax.set_theta_direction(-1)
ax.set_xticks(theta, names)
ax.set_title("这个月，东南来的风最多")
plt.show()

# 雷达图
# 雷达图，用来比较几个方面：几科成绩，几项性能，围成一圈。两位同学，五科成绩，满分 100，
# 是编的数。
# %% [5]
subjects = ["语文", "数学", "英语",
            "物理", "化学"]
a = [88, 72, 90, 65, 70]
b = [70, 92, 68, 90, 85]
theta = np.linspace(0, 2 * np.pi, 5,
                    endpoint=False)
print(np.rad2deg(theta))

# 画线的时候，有一个关键：从第一科画到第五科，线不会自己回到起点，留着一个缺口。要把第一个数，
# 再接到末尾，五个变成六个。np.append(数组, 值)，就是在末尾添一个。
# %% [6]
fig, ax = plt.subplots(
    subplot_kw={"projection": "polar"},
    layout="constrained")
t2 = np.append(theta, theta[0])
for s, name in [(a, "小王"), (b, "小李")]:
    s2 = np.append(s, s[0])
    ax.plot(t2, s2, marker="o", label=name)
    ax.fill(t2, s2, alpha=0.2)
ax.set_theta_zero_location("N")
ax.set_xticks(theta, subjects)
ax.set_ylim(0, 100)
ax.legend(loc="upper right",
          bbox_to_anchor=(1.25, 1.1))
plt.show()

# 三维：线、点、曲面
# 再看三维。写法一样，把 projection 换成 "3d"。先画一条螺旋线：一边转圈，
# 一边上升。t 从 0 到 6π，转三圈；x 和 y 是圆，z 就是 t 本身。三个数组，交给
# ax.plot。
# %% [7]
t = np.linspace(0, 6 * np.pi, 300)
fig, ax = plt.subplots(
    subplot_kw={"projection": "3d"})
ax.plot(np.cos(t), np.sin(t), t)
ax.set(xlabel="x", ylabel="y", zlabel="z")
plt.show()

# ax.plot_surface，surface 是表面。前三个参数，是网格的 X、Y，和高度
# Z。这里每个方向取 80 个点，是双数，正好跳过中心那个 0，免得 0 除以 0。
# 颜色跟着高度走，用 cmap。
# %% [8]
a = np.linspace(-12, 12, 80)
X, Y = np.meshgrid(a, a)
R = np.hypot(X, Y)
Z = np.sin(R) / R
fig, ax = plt.subplots(
    subplot_kw={"projection": "3d"})
sf = ax.plot_surface(X, Y, Z, cmap="viridis")
fig.colorbar(sf, shrink=0.6, pad=0.1)
plt.show()

# 换个角度看，用 ax.view_init：elev，是 elevation，仰角，
# 眼睛离水平面多高，单位是度；90 度，就是从正上方往下看。azim，是 azimuth，方位角，
# 绕着竖轴转多少度。同一个曲面，三个角度。
# %% [9]
views = [(30, -60), (5, -60), (90, -90)]
fig, axes = plt.subplots(1, 3, figsize=(12, 4.5),
    subplot_kw={"projection": "3d"},
    layout="constrained")
for ax, (e, z) in zip(axes, views):
    ax.plot_surface(X, Y, Z, cmap="viridis")
    ax.view_init(elev=e, azim=z)
    ax.set_title(f"elev={e}, azim={z}")
plt.show()

# 什么时候不用三维
# 左边三维，右边填色的等高线。三维的坐标区和普通的，要放在一张画布上，subplot_kw
# 就不行了，它对每一个都起作用。用第 23 集的 fig.add_subplot，一个一个加，
# 各写各的 projection。
# %% [10]
fig = plt.figure(figsize=(11, 5),
                 layout="constrained")
ax1 = fig.add_subplot(1, 2, 1, projection="3d")
ax1.plot_surface(X, Y, Z, cmap="viridis")
ax2 = fig.add_subplot(1, 2, 2)
cf = ax2.contourf(X, Y, Z, levels=15)
fig.colorbar(cf, label="z")
ax2.set_aspect("equal")
plt.show()

# 也可以合起来：曲面画在上面，它的等高线，投在地板上。zdir="z"，是沿着 z 方向压扁；
# offset，是放在哪个高度。
# %% [11]
fig, ax = plt.subplots(
    subplot_kw={"projection": "3d"})
ax.plot_surface(X, Y, Z, cmap="viridis")
ax.contourf(X, Y, Z, levels=15,
            zdir="z", offset=-1)
ax.set_zlim(-1, 1)
plt.show()

# 练一练
# 先暂停，写一写。看答案。一圈 360 度，分给 24 小时，每小时 15 度。
# %% [12]
h = np.arange(24)
n = (40 * np.exp(-(h - 12)**2 / 4)
     + 60 * np.exp(-(h - 19)**2 / 6))
theta = np.deg2rad(h * 15)
fig, ax = plt.subplots(
    subplot_kw={"projection": "polar"},
    layout="constrained")
ax.bar(theta, n, width=np.deg2rad(14))
ax.set_theta_zero_location("N")
ax.set_theta_direction(-1)
ax.set_xticks(theta[::3],
              [f"{i} 点" for i in h[::3]])
plt.show()
