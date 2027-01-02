# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 35 集：点太多怎么办：密度图与提速

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 35 集：点太多怎么办：密度图与提速
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 十万个点；三个简单的办法
# 开头这几行，照旧。数据是两团点，每团五万个，都是随机数，一共十万个。第一团，中心在 (0,
# 0)，散得比较开，标准差是 1；第二团，中心在 (3, 2)，标准差是 0.5，挤得更紧。
# np.concatenate，把两团接成一个数组。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# %% [2]
rng = np.random.default_rng(1)
n = 50_000
x = np.concatenate([rng.normal(0, 1, n),
                    rng.normal(3, 0.5, n)])
y = np.concatenate([rng.normal(0, 1, n),
                    rng.normal(2, 0.5, n)])
print(len(x))

# 50_000，中间的下划线，只是为了看清位数，Python 会当它不存在。直接画出来，
# 圆点用默认的大小。
# %% [3]
fig, ax = plt.subplots()
ax.plot(x, y, "o")
plt.show()

# 三个简单的办法，并排比一比。第一，把点画小，markersize=1；第二，再变透明，
# alpha=0.02：叠得越多，颜色越深。点的边线也去掉，markeredgewidth=0；
# 第三，只抽一部分来画。
# %% [4]
i = rng.choice(len(x), 2000, replace=False)
fig, axes = plt.subplots(1, 3, figsize=(13, 4.4),
                         layout="constrained")
axes[0].plot(x, y, "o", markersize=1)
axes[0].set_title("画小")
axes[1].plot(x, y, "o", markersize=2,
             alpha=0.02, markeredgewidth=0)
axes[1].set_title("画小，再透明")
axes[2].plot(x[i], y[i], "o", markersize=2)
axes[2].set_title("抽 2000 个")
plt.show()

# 密度图：数一数
# ax.hexbin，hex 是六边形，bin 是装东西的小桶，就是分段的那一格。
# gridsize=40，横着分 40 格；再加一根颜色条，写上单位：点数。
# %% [5]
fig, ax = plt.subplots(layout="constrained")
hb = ax.hexbin(x, y, gridsize=40)
fig.colorbar(hb, label="点数")
plt.show()

# 还有两处可以改。一个点也没有的地方，不该有颜色：mincnt=1，min count，
# 最少的个数，少于 1 个的格子，不画。最密的和最疏的，差了一千多倍，颜色用对数来分，
# norm="log"，第 22 集讲过，就是 LogNorm。
# %% [6]
fig, ax = plt.subplots(layout="constrained")
hb = ax.hexbin(x, y, gridsize=40, mincnt=1,
               norm="log")
fig.colorbar(hb, label="点数（对数）")
plt.show()

# 格子的大小，要试几个，和直方图的分段一样。太大，细节没了；太小，每格只有几个点，全是随机的花点。
# %% [7]
fig, axes = plt.subplots(1, 3, figsize=(13, 4.2),
                         layout="constrained")
for ax, g in zip(axes, [10, 40, 200]):
    ax.hexbin(x, y, gridsize=g, mincnt=1,
              norm="log")
    ax.set_title(f"gridsize={g}")
plt.show()

# 想用方格，是 ax.hist2d，两个方向的直方图。bins=60，横竖各分 60 格；
# cmin=1，和 mincnt 一个意思，少于 1 个的不画。它交回四样东西：每一格的个数，
# 横着的分界，竖着的分界，还有那张图，交给颜色条用。
# %% [8]
fig, ax = plt.subplots(layout="constrained")
counts, xe, ye, im = ax.hist2d(
    x, y, bins=60, cmin=1, norm="log")
fig.colorbar(im, label="点数（对数）")
print(counts.shape, np.nansum(counts))
plt.show()

# 画得快
# 第一种写法：循环，一个点，叫一次 plot。先只画 2000 个点。
# fig.canvas.draw()，是让它真的画出来，这样时间才量得准。
# %% [9]
import time

fig, ax = plt.subplots()
t0 = time.perf_counter()
for a, b in zip(x[:2000], y[:2000]):
    ax.plot(a, b, "o", color="tab:blue")
fig.canvas.draw()
print(f"{time.perf_counter() - t0:.3f} 秒")
print(len(ax.lines), "个对象")
plt.close(fig)

# 第二种：一次全交给它。
# %% [10]
fig, ax = plt.subplots()
t0 = time.perf_counter()
ax.plot(x[:2000], y[:2000], "o")
fig.canvas.draw()
print(f"{time.perf_counter() - t0:.3f} 秒")
print(len(ax.lines), "个对象")
plt.close(fig)

# 线很长的时候，Matplotlib 自己还会偷一点懒。一百万个点连成的线，屏幕才一两千个像素宽，
# 很多小拐弯，根本看不出来，它就把这些点省掉了。这叫 path.simplify，路径简化，
# 本来就是开着的，不用管。
# %% [11]
print(plt.rcParams["path.simplify"])

# 存得小
# 两种都存成 PDF 和 SVG，比一比大小。1e6，是 1 后面 6 个零，字节除以它，换成
# MB，兆字节。
# %% [12]
from pathlib import Path

for r in [False, True]:
    fig, ax = plt.subplots()
    ax.plot(x, y, "o", markersize=1, rasterized=r)
    for f in ["points.pdf", "points.svg"]:
        fig.savefig(f, dpi=200)
        size = Path(f).stat().st_size / 1e6
        print(f, r, f"{size:.2f} MB")
    plt.close(fig)

# 一百条线
# 最后，很多条线。一百条随机走动的线，每条 500 步。size=(100, 500)，100
# 行，500 列，一行是一条线；cumsum(axis=1)，沿着每一行，从左往右一路加。
# axis=1 就是横着走。
# %% [13]
steps = rng.normal(size=(100, 500))
walks = steps.cumsum(axis=1)
k = np.arange(500)
print(walks.shape)

# 一次画完，用 LineCollection，collection 是一批，一批线。它要一个列表，
# 每条线，是一个两列的表：第一列横坐标，第二列纵坐标。np.column_stack，
# 就是把两串数，并排放成两列。
# %% [14]
segs = [np.column_stack([k, w]) for w in walks]
print(len(segs), segs[0].shape)
print(segs[0][:3].round(2))

# 它还有一个本事：每条线，按一个数来上颜色。这里用终点的位置，walks[:, -1]，所有的行，
# 最后一列。画好以后，ax.add_collection，加进去。
# %% [15]
import matplotlib.colors as mcolors
from matplotlib.collections import LineCollection

fig, ax = plt.subplots(layout="constrained")
lc = LineCollection(segs, array=walks[:, -1],
                    cmap="coolwarm",
                    norm=mcolors.CenteredNorm(0),
                    linewidths=1, alpha=0.7)
ax.add_collection(lc)
fig.colorbar(lc, label="终点的位置")
ax.set(xlabel="步数", ylabel="位置")
plt.show()

# 练一练
# 看答案。两个条件，各自加上圆括号，中间的 &，是两个都要满足。keep 是一串真和假，
# 放进方括号，只留下真的那些。
# %% [16]
keep = (x > 2) & (y > 1)
fig, ax = plt.subplots(layout="constrained")
hb = ax.hexbin(x[keep], y[keep], gridsize=30,
               mincnt=1)
fig.colorbar(hb, label="点数")
print(keep.sum(), hb.get_array().max())
plt.show()
