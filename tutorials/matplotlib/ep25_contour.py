# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 25 集：网格数据：热图与等高线

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 25 集：网格数据：热图与等高线
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 准备网格
# 开头这几行，照旧。要算每个位置上的数，就要先知道，每个位置的横坐标和纵坐标。横着取 4 个位置，
# 竖着取 3 个，一共 12 个点。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# %% [2]
x = np.array([0, 1, 2, 3])
y = np.array([0, 10, 20])
X, Y = np.meshgrid(x, y)
print(X)
print(Y)

# 把 12 个点画出来，旁边写上它的两个坐标，就清楚了。
# %% [3]
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(X, Y, "o", color="tab:blue")
for i in range(3):
    for j in range(4):
        ax.text(X[i, j], Y[i, j] + 0.8,
                f"({X[i, j]}, {Y[i, j]})",
                ha="center")
ax.set(xlim=(-0.5, 3.5), ylim=(-3, 25),
       xlabel="x", ylabel="y")
plt.show()

# 有了 X 和 Y，算每个点上的数，就和普通的公式一样。比如高度，等于 x 的平方，加上 y
# 的平方：中间是 0，越往外越高，像一只碗。上一集用的广播，也能做到，两种写法，结果一样。
# %% [4]
x = np.linspace(-3, 3, 61)
y = np.linspace(-2, 2, 41)
X, Y = np.meshgrid(x, y)
Z = X**2 + Y**2
print(Z.shape, Z.min(), Z.max())

# 热图：pcolormesh
# 画成颜色，用 ax.pcolormesh：p 是 pseudo，假的，颜色不是真实的颜色，
# 是用来表示数的；mesh 是网格。先给 x，再给 y，再给高度。
# %% [5]
fig, ax = plt.subplots()
im = ax.pcolormesh(X, Y, Z)
fig.colorbar(im, label="高度")
ax.set_aspect("equal")
plt.show()

# 比如，一天里量土壤的温度，单位是摄氏度，编的数。时间：白天隔 2 小时，夜里隔 6 小时；深度：
# 浅的地方 5 厘米一层，深的地方 40 厘米一层。每层多厚，每段多长，都不一样。
# %% [6]
t_edge = [0, 6, 8, 10, 12, 14, 16, 18, 24]
d_edge = [0, 5, 10, 20, 40, 80]
soil = np.array([
    [8, 9, 14, 19, 23, 24, 20, 13],
    [10, 10, 12, 15, 18, 20, 19, 15],
    [12, 12, 12, 13, 14, 15, 16, 15],
    [13, 13, 13, 13, 13, 13, 14, 14],
    [13, 13, 13, 13, 13, 13, 13, 13]])
print(soil.shape, len(d_edge), len(t_edge))

# 画出来，再把纵轴倒过来，让地面在最上面。
# %% [7]
fig, ax = plt.subplots(figsize=(8, 5))
im = ax.pcolormesh(t_edge, d_edge, soil,
                   edgecolors="white")
ax.set_yinverted(True)
ax.set(xlabel="时间（点）", ylabel="深度（厘米）",
       xticks=t_edge, yticks=d_edge)
fig.colorbar(im, label="温度（°C）")
plt.show()

# 等高线
# 颜色能看出高低，可是很难说清，这里到底是几。等高线可以：把一样高的地方，连成一条线。用
# ax.contour，contour 是轮廓。
# %% [8]
fig, ax = plt.subplots()
cs = ax.contour(X, Y, Z, levels=[1, 2, 4, 6, 8])
ax.clabel(cs)
ax.set_aspect("equal")
plt.show()
print(cs.levels)

# 填色：两座小山
# 写成函数，两座山，就是加两次。
# %% [9]
def hill(X, Y, A, a, b, s):
    """一座小山（高斯函数）的高度。

    Parameters
    ----------
    X, Y : np.ndarray
        每个点的横坐标和纵坐标。
    A : float
        山顶的高度。
    a, b : float
        山顶的横坐标和纵坐标。
    s : float
        山的宽窄。

    Returns
    -------
    np.ndarray
        每个点的高度，形状和 X 一样。
    """
    r2 = (X - a)**2 + (Y - b)**2
    return A * np.exp(-r2 / (2 * s**2))

# r2，就是距离的平方。大山在 (-1, 0)，高 300 米；小山在 (1.5, 0.5)，高
# 180 米，坐标的单位是公里。
# %% [10]
H = (hill(X, Y, 300, -1, 0, 0.8)
     + hill(X, Y, 180, 1.5, 0.5, 0.5))
levels = np.arange(0, 301, 50)
fig, ax = plt.subplots(figsize=(8, 5))
cf = ax.contourf(X, Y, H, levels=levels,
                 cmap="YlGn", extend="max")
cs = ax.contour(X, Y, H, levels=levels,
                colors="black", linewidths=1)
ax.clabel(cs, fontsize=12)
fig.colorbar(cf, label="高度（米）")
ax.set(xlabel="东西（公里）", ylabel="南北（公里）",
       aspect="equal")
plt.show()

# 零散的点
# 前面的数据，都整整齐齐排在网格上。可是真的去量，常常是东一个点，西一个点。这时，用
# ax.tricontourf，tri 是 triangle，三角形：
# 它把附近的点连成一个个三角形，在三角形里面，按比例估算。
# %% [11]
rng = np.random.default_rng(3)
px = rng.uniform(-3, 3, 120)
py = rng.uniform(-2, 2, 120)
ph = (hill(px, py, 300, -1, 0, 0.8)
      + hill(px, py, 180, 1.5, 0.5, 0.5))
fig, ax = plt.subplots(figsize=(8, 5))
cf = ax.tricontourf(px, py, ph, levels=levels,
                    cmap="YlGn", extend="max")
ax.plot(px, py, "k.", markersize=5)
fig.colorbar(cf, label="高度（米）")
ax.set_aspect("equal")
plt.show()

# 常见的坑
# 坑一：高度表的行和列反了。61 个 x，41 个 y，高度就要是 41 行 61 列。
# 要是写反了，就会报错，说 x 的长度，和列数对不上。用 Z.T，把行和列对调，就好了。
# %% [12]
fig, ax = plt.subplots()
# ax.contour(x, y, Z.T)

# 练一练
# 看答案。np.arange(-4, 5)，就是负 4 到 4。两边一样宽，所以红和蓝的分界，
# 正好是 0。
# %% [13]
v = np.linspace(-2, 2, 81)
X2, Y2 = np.meshgrid(v, v)
fig, ax = plt.subplots()
lv = np.arange(-4, 5)
cf = ax.contourf(X2, Y2, X2 * Y2, levels=lv,
                 cmap="RdBu_r")
cs = ax.contour(X2, Y2, X2 * Y2, levels=lv,
                colors="black", linewidths=1)
ax.clabel(cs)
ax.set_aspect("equal")
fig.colorbar(cf)
plt.show()
