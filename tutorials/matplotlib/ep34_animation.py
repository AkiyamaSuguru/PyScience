# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 34 集：动画：让图动起来

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 34 集：动画：让图动起来
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 第一个动画，三步
# 开头这几行，照旧。做一个动画，分三步。第一步，把图建好，只建一次。第二步，写一个函数
# update(k)，说明第 k 张，要改成什么样。一张，叫一帧。第三步，让
# Matplotlib 一帧一帧地，来叫这个函数。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# 要做的是：一条正弦曲线，从左往右，慢慢画出来。第一步，建图。线先画成空的，两个空列表；
# 范围要先定好，因为现在还没有数据，它没法自己算。
# %% [2]
x = np.linspace(0, 2 * np.pi, 201)
fig, ax = plt.subplots()
ax.set(xlim=(0, 2 * np.pi),
       ylim=(-1.1, 1.1))
line, = ax.plot([], [], linewidth=3)

# 第二步，写函数。第 k 帧，就取前 2k 个点，加 1，交给这条线，用 set_data，
# 一次换掉横坐标和纵坐标。最后，把改过的东西，放在一个列表里交回去。这是规矩，后面说它的用处。
# %% [3]
def update(k):
    """第 k 帧：画出前 2k + 1 个点。

    Parameters
    ----------
    k : int
        第几帧，从 0 数起。

    Returns
    -------
    list of matplotlib.artist.Artist
        这一帧改过的对象。
    """
    n = 2 * k + 1
    line.set_data(x[:n], np.sin(x[:n]))
    return [line]

# 第三步，FuncAnimation，func 是函数。给它画布，给它函数，frames=101，
# 一共 101 帧，k 从 0 到 100。interval=50，两帧之间隔 50 毫秒，
# 一秒就是 20 帧。
# %% [4]
from matplotlib.animation import FuncAnimation

ani = FuncAnimation(fig, update, frames=101,
                    interval=50)
ani.save("sine.gif", fps=20)
plt.close(fig)

# 参数；存成文件
# 真正写文件的，是一个帮手，叫 writer，写的人。默认先找 ffmpeg，对应的类是
# FFMpegWriter；没装，就换成 PillowWriter，它随 Matplotlib
# 一起装好了，能写 GIF，写不了 mp4。这时候会多一句提示：MovieWriter
# ffmpeg unavailable，没找到 ffmpeg，改用 Pillow。不是报错，
# GIF 照样存好了。想一开始就说定，写 writer="pillow"。
# 终端：
# ```text
# MovieWriter ffmpeg unavailable;
# using Pillow instead.
# ```
# 随意走动的点
# 先把路线算好，一共走 200 步。每一步的大小，是随机数；用 .cumsum() 一路加下来，
# 就是每走一步以后，到了哪里。最前面，用 np.append 补上一个 0，就是出发的地方，原点。
# 所以一共有 201 个位置：第 0 个，是还没走；第 k 个，是走了 k 步。
# %% [5]
rng = np.random.default_rng(3)
px = np.append(0, rng.normal(size=200).cumsum())
py = np.append(0, rng.normal(size=200).cumsum())
print(len(px), px[0], py[0])

fig, ax = plt.subplots()
trail, = ax.plot([], [], color="lightgray")
dot, = ax.plot([], [], "o", color="tab:red",
               markersize=12)
ax.set_aspect("equal", adjustable="datalim")

# 走到哪里，事先不知道，范围也就没法先定。所以每一帧，都重新算一次：ax.relim()，
# 再看一遍数据有多大；ax.autoscale_view()，按它调整范围。第 14
# 集提过这两个。标题也跟着变，写上第几步。
# %% [6]
def walk(k):
    """第 k 帧：走了 k 步以后。

    Parameters
    ----------
    k : int
        走了几步，0 是还在原点。

    Returns
    -------
    list of matplotlib.artist.Artist
        这一帧改过的对象。
    """
    trail.set_data(px[:k + 1], py[:k + 1])
    dot.set_data([px[k]], [py[k]])
    ax.relim()
    ax.autoscale_view()
    ax.set_title(f"第 {k} 步")
    return [trail, dot]

# 201 个位置，就是 201 帧。存下来，每秒 20 帧。
# %% [7]
ani = FuncAnimation(fig, walk, frames=201,
                    interval=50)
ani.save("walk.gif", fps=20)
plt.close(fig)

# 另一种写法
# 还有一种，叫 ArtistAnimation。不写函数，先把每一帧要显示的东西，全都画好，
# 一帧一个列表，再轮流显示。适合帧数少，每一帧又很不一样的。
# %% [8]
from matplotlib.animation import ArtistAnimation

fig, ax = plt.subplots(figsize=(4, 4))
ax.axis("off")
frames = []
for n in [3, 2, 1]:
    t = ax.text(0.5, 0.5, n, fontsize=150,
                ha="center", va="center")
    frames.append([t])
ani = ArtistAnimation(fig, frames, interval=1000)
ani.save("count.gif", fps=1)
plt.close(fig)

# 常见的坑
# 坑一：动画不动，只有一张图，还有一句警告：动画还没有画，就被删掉了，请存到一个变量里。原因是，
# 没有写 ani = ...，Python 看没有人用它，就清理掉了。平时不一定马上清理，这里用
# gc.collect()，让它立刻动手，好看到这句话。
# %% [9]
import gc

fig, ax = plt.subplots()
line, = ax.plot([], [])
FuncAnimation(fig, update, frames=101)
plt.close(fig)
n = gc.collect()

# 坑二：set_data 给了单个的数，报错：x 必须是一个序列，也就是一串数。一个点，
# 也要写成列表，加上方括号。
# %% [10]
# line.set_data(3, 4)
# fig.canvas.draw()

# 练一练
# 看答案。先建图。12 个刻度，每 30 度一个，写上 12、1、2，一直到 11。
# %% [11]
fig, ax = plt.subplots(
    subplot_kw={"projection": "polar"})
ax.set_theta_zero_location("N")
ax.set_theta_direction(-1)
ax.set(ylim=(0, 1.1), yticks=[],
       xticks=np.deg2rad(np.arange(0, 360, 30)),
       xticklabels=[12, *range(1, 12)])
hand, = ax.plot([], [], color="tab:red",
                linewidth=5)

# 然后是函数，和前面一样的三步。
# %% [12]
def tick(k):
    """第 k 帧：秒针走到第 k 秒。

    Parameters
    ----------
    k : int
        第几秒，0 到 59。

    Returns
    -------
    list of matplotlib.artist.Artist
        这一帧改过的对象。
    """
    a = np.deg2rad(6 * k)
    hand.set_data([a, a], [0, 1])
    return [hand]

# 换算成弧度，秒针从中心，画到 1。最后，连起来，存下来。
# %% [13]
ani = FuncAnimation(fig, tick, frames=60)
ani.save("clock.gif", fps=10)
plt.close(fig)
