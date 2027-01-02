# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 28 集：多个坐标区：网格排列

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 28 集：多个坐标区：网格排列
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 一次建六个
# 开头这几行，照旧。plt.subplots 的前两个参数，是几行、几列。2 和 3，
# 就是两行三列，六个坐标区。给回来的 axes，不再是一个，而是一张表，一个 NumPy 数组，
# 形状是 2 行 3 列。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# %% [2]
fig, axes = plt.subplots(2, 3, figsize=(9, 5),
                         layout="constrained")
print(type(axes), axes.shape)
for i in range(2):
    for j in range(3):
        axes[i, j].text(0.5, 0.5,
                        f"axes[{i}, {j}]",
                        ha="center", fontsize=18)
plt.show()

# 形状会变，要留心：一行三列，给回来的是一排，axes[0]、axes[1]，只用一个数；
# 一行一列，就不是数组了，直接是一个 ax。想不管几行几列，都给一张表，加上
# squeeze=False。squeeze 是挤压，不要把它压扁。
# %% [3]
_, a = plt.subplots(1, 3)
_, b = plt.subplots(3, 1)
_, c = plt.subplots(1, 3, squeeze=False)
print(a.shape, b.shape, c.shape)
plt.close("all")

# 循环，一格一格画
# 六个城市，12 个月的平均气温，单位摄氏度，是编的数，接近真实的样子。用字典装，名字对应一组数。
# %% [4]
temps = {
  "哈尔滨": [-18, -13, -3, 7, 15, 21, 23, 21, 15, 6, -6, -15],
  "北京": [-3, 0, 7, 15, 21, 25, 27, 26, 21, 14, 5, -1],
  "上海": [5, 6, 10, 16, 21, 25, 29, 29, 25, 19, 13, 7],
  "昆明": [9, 11, 14, 17, 19, 20, 20, 20, 18, 16, 12, 9],
  "广州": [14, 15, 18, 22, 26, 28, 29, 29, 27, 24, 20, 15],
  "拉萨": [-1, 2, 6, 9, 13, 16, 16, 15, 13, 9, 3, 0]}
month = np.arange(1, 13)

# 六格，六个城市，怎样一对一？两层循环也行，可是还要算第几行第几列。有个简单的办法：
# axes.flat，flat 是平的，把两行三列，排成一队，从左到右，再从上到下，一个一个给你。
# %% [5]
fig, axes = plt.subplots(2, 3, figsize=(10, 6),
                         layout="constrained")
for ax, (city, t) in zip(axes.flat, temps.items()):
    ax.plot(month, t)
    ax.set_title(city)
fig.supxlabel("月份")
fig.supylabel("平均气温（°C）")
plt.show()

# 同一把尺子
# 加上 sharex=True 和 sharey=True，第 18 集用过 sharey。
# 六张图，共用一样的横轴范围、纵轴范围；而且里面那几张，重复的刻度数字，自动省掉了。
# %% [6]
fig, axes = plt.subplots(2, 3, figsize=(10, 6),
                         sharex=True, sharey=True,
                         layout="constrained")
for ax, (city, t) in zip(axes.flat, temps.items()):
    ax.plot(month, t)
    ax.set_title(city)
    ax.grid(alpha=0.3)
axes[0, 0].set_xticks([1, 4, 7, 10])
fig.supxlabel("月份")
fig.supylabel("平均气温（°C）")
plt.show()

# 宽窄、空格、自动布局
# 格子也可以有宽有窄。width_ratios=[3, 1]，两列的宽度，是 3 比 1；
# height_ratios，管每一行的高矮，第 22 集用过。左边画一年的变化，右边窄窄的，
# 画一个平均数。
# %% [7]
fig, axes = plt.subplots(1, 2, figsize=(9, 4.5),
                         width_ratios=[3, 1],
                         sharey=True,
                         layout="constrained")
t = temps["北京"]
axes[0].plot(month, t, marker="o")
axes[0].set_title("北京，每个月")
axes[1].bar(["全年平均"], [np.mean(t)])
plt.show()

# 如果只有五个城市，两行三列，就多出一个空格子，里面只有空空的坐标轴。去掉它，用
# ax.remove()，把这个坐标区从画布上删掉。空出来的地方，正好放一个共用的图例。
# %% [8]
fig, axes = plt.subplots(2, 3, figsize=(9, 5),
                         sharex=True, sharey=True,
                         layout="constrained")
for ax, (city, t) in zip(axes.flat,
                         list(temps.items())[:5]):
    ax.plot(month, t)
    ax.set_title(city)
axes[1, 2].remove()
plt.show()

# 共用颜色条；突出一条
# 几张热图，共用一个颜色条，要做到两件事。第一，数和颜色的换算要一样：每一张，都写同样的
# vmin 和 vmax；第二，颜色条只画一个，从几张图的旁边，一起借地方：ax=axes，
# 给的是整张表。
# %% [9]
rng = np.random.default_rng(0)
fig, axes = plt.subplots(1, 3, figsize=(10, 3.5),
                         layout="constrained")
for k, ax in enumerate(axes):
    data = rng.normal(20 + 3 * k, 3, size=(6, 6))
    im = ax.imshow(data, vmin=10, vmax=35)
    ax.set_title(f"第 {k + 1} 天")
fig.colorbar(im, ax=axes, label="温度（°C）")
plt.show()

# 最后，一个很好用的画法。每一格里，把六个城市都画上，但是画成浅灰色；再把这一格的主角，
# 用粗线、有颜色，画在上面。这样，既看得清自己，又知道自己在大家中间，是什么位置。
# %% [10]
fig, axes = plt.subplots(2, 3, figsize=(10, 6),
                         sharex=True, sharey=True,
                         layout="constrained")
for ax, (city, t) in zip(axes.flat, temps.items()):
    for other in temps.values():
        ax.plot(month, other, color="lightgray")
    ax.plot(month, t, color="tab:red", linewidth=3)
    ax.set_title(city)
plt.show()

# 常见的坑
# 坑一：只有一行的时候，写了 axes[0, 1]，就会报错：说数组只有一维，给了两个编号。改成
# axes[1]；或者用 axes.flat，几行几列，都能用。
# %% [11]
fig, axes = plt.subplots(1, 3)
# axes[0, 1].set_title("中间")

# 练一练
# 看答案。列表不能直接和 0 比大小，所以先用 np.array(t)，变成数组。
# %% [12]
fig, axes = plt.subplots(3, 2, figsize=(8, 8),
                         sharex=True, sharey=True,
                         layout="constrained")
for ax, (city, t) in zip(axes.flat, temps.items()):
    t = np.array(t)
    c = np.where(t < 0, "tab:blue", "tab:orange")
    ax.bar(month, t, color=c)
    ax.set_title(city)
plt.show()
