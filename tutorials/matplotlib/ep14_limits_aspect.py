# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 14 集：坐标轴的范围和比例

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 14 集：坐标轴的范围和比例
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 自动范围怎么算
# 开头这几行，照旧。画一条最简单的线：横坐标 0 到 10，纵坐标 0 到 100。
# 再把两个轴的范围，打印出来。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# %% [2]
fig, ax = plt.subplots()
ax.plot([0, 10], [0, 100])
plt.show()
print(ax.get_xlim())
print(ax.get_ylim())

# 自己设范围
# 自己设范围，用 ax.set_xlim 和 ax.set_ylim。画一条很长的正弦曲线，
# 先看全部，再只看 0 到 10 这一段。
# %% [3]
x = np.linspace(0, 50, 2000)
y = np.sin(x) * np.exp(-x / 20)
fig, axes = plt.subplots(2, 1, figsize=(8, 5),
                         layout="constrained")
axes[0].plot(x, y)
axes[1].plot(x, y)
axes[1].set_xlim(0, 10)
plt.show()

# 也可以只定一头，另一头还让它自动。写出是哪一头：纵轴用 bottom=0，底部从 0 开始；
# 上面叫 top，横轴的两头，叫 left 和 right。
# %% [4]
steps = [5200, 6100, 4800, 7300, 9800]
fig, ax = plt.subplots()
ax.plot(steps, marker="o")
ax.set_ylim(bottom=0)
ax.set_title("每天的步数")
plt.show()

# 留边；自动什么时候停
# 留多少边，可以用 ax.margins 来改，第 9 集用过。写
# ax.margins(x=0)，横向不留边，线就顶到两头，时间很长的曲线，常常这样画。
# %% [5]
fig, ax = plt.subplots()
ax.plot(x, y)
ax.margins(x=0)
plt.show()

# 接下来讲一个容易糊涂的地方：自动范围，什么时候会停下来？第一种情况：你自己设过范围。一旦写了
# set_xlim，这个方向就不再自动，后面再画多少东西，它都不动。
# %% [6]
fig, ax = plt.subplots()
ax.plot([0, 1, 2], [0, 1, 2])
ax.set_xlim(0, 2)
ax.plot([0, 5], [2, 0])
plt.show()

# 第二条线，本来到 5，可是横轴只到 2，后面就看不见了。想恢复自动，写
# ax.autoscale()，autoscale 就是自动定范围。
# %% [7]
ax.autoscale()
fig

# 第二种情况：不是新画，而是修改已经画好的线。line.set_ydata，把这条线的纵坐标，
# 换成新的。线变了，范围却没有跟着变，新的点跑到了外面。
# %% [8]
fig, ax = plt.subplots()
line, = ax.plot([0, 1, 2], [0, 1, 2])
line.set_ydata([0, 5, 9])
plt.show()
print(ax.get_ylim())

# 要让范围跟上，写两行：ax.relim()，重新量一遍数据的界限；
# ax.autoscale_view()，再按新的界限，定范围。第 34 集做动画的时候，
# 会用到它们。
# %% [9]
ax.relim()
ax.autoscale_view()
fig

# 倒过来的坐标轴
# 有些量，越小越好，比如名次。第 1 名，应该放在最上面。三个队，六轮比赛的名次，
# 先照平常的办法画。
# %% [10]
rank = {"红队": [3, 2, 2, 1, 1, 1],
        "蓝队": [1, 1, 3, 3, 2, 2],
        "绿队": [2, 3, 1, 2, 3, 3]}
fig, ax = plt.subplots()
for name, r in rank.items():
    ax.plot(range(1, 7), r, marker="o",
            linewidth=4, label=name)
ax.set_xticks(range(1, 7))
ax.set_yticks([1, 2, 3])
ax.set_yinverted(True)
ax.set_xlim(0.7, 7.8)
ax.set_xlabel("第几轮")
ax.set_ylabel("名次")
ax.legend()
plt.show()

# 等比例：圆要像圆
# 现在来解决开头那个圆。圆上的点，横坐标是 cos，纵坐标是 sin，角度从 0 走到 2π，
# 正好一圈。
# %% [11]
t = np.linspace(0, 2 * np.pi, 200)
fig, axes = plt.subplots(1, 2, figsize=(9, 4),
                         layout="constrained")
for ax in axes:
    ax.plot(np.cos(t), np.sin(t))
axes[1].set_aspect("equal")
axes[0].set_title("默认")
axes[1].set_title('set_aspect("equal")')
plt.show()

# 边框
# ax.spines[["top", "right"]]，取出上边和右边这两条，
# set_visible(False)，visible 是看得见，写 False，就藏起来。
# ax.spines["left"].set_position("zero")，把左边那条，
# 移到横坐标等于 0 的地方；底下那条，移到纵坐标等于 0 的地方。
# %% [12]
x = np.linspace(-3, 3, 200)
fig, ax = plt.subplots()
ax.plot(x, x**2 - 2)
ax.spines[["top", "right"]].set_visible(False)
ax.spines["left"].set_position("zero")
ax.spines["bottom"].set_position("zero")
plt.show()

# 练一练
# t 刚才已经有了，可是 200 个点，弯的地方不够光滑，换成 1000 个。
# ax.margins(0.1)，只写一个数，横竖都用它。ax.axis("off")，
# 不影响标题，标题还在。
# %% [13]
t = np.linspace(0, 2 * np.pi, 1000)
r = np.cos(4 * t)
fig, ax = plt.subplots()
ax.plot(r * np.cos(t), r * np.sin(t))
ax.set_aspect("equal")
ax.margins(0.1)
ax.axis("off")
ax.set_title("八瓣花")
plt.show()
