# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 24 集：图像：把数组画成一格一格的颜色

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 24 集：图像：把数组画成一格一格的颜色
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 一个数，一格颜色
# 开头这几行，照旧。一张小表，4 行 5 列，数从 0 到 19，按顺序排好。
# reshape(4, 5)，把 20 个数排成 4 行 5 列。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# %% [2]
a = np.arange(20).reshape(4, 5)
print(a)

# ax.imshow，im 是 image，图像；show 是显示。把每格的数，也写上去，好对照。
# %% [3]
fig, ax = plt.subplots()
ax.imshow(a)
for i in range(4):
    for j in range(5):
        ax.text(j, i, a[i, j], fontsize=18,
                ha="center", va="center",
                bbox={"facecolor": "white"})
plt.show()

# 格子的位置，到底从哪里到哪里？打印范围看一看。横轴，从负 0.5 到 4.5。原来，
# 整数是格子的中心：第 0 列，从负 0.5 到 0.5，中心正好是 0。纵轴，从 3.5 到负
# 0.5，大的在前，所以是倒着的。
# %% [4]
ax.get_xlim(), ax.get_ylim()

# 为什么第 0 行要在上面？因为照片、表格，都是从上往下读的。可是数学图里，纵坐标是往上变大的。
# 想要这样，加 origin="lower"：origin 是原点，lower 是下面，第 0
# 行就到了最下面。
# %% [5]
fig, axes = plt.subplots(1, 2, figsize=(9, 4),
                         layout="constrained")
axes[0].imshow(a)
axes[1].imshow(a, origin="lower")
axes[0].set_title("默认：upper")
axes[1].set_title("lower")
plt.show()

# 换成真实的坐标
# 轴上写的，是第几行第几列。如果这张表，量的是一块地：东西 50 米，南北 20 米，
# 就希望轴上写的是米。用 extent，范围的意思，给四个数：左、右、下、上。
# %% [6]
fig, ax = plt.subplots(figsize=(8, 4))
ax.imshow(a, origin="lower",
          extent=[0, 50, 0, 20])
ax.set_xlabel("东西（米）")
ax.set_ylabel("南北（米）")
plt.show()

# 造图案；放大
# 数表不一定要从文件里来，也能用公式算。先认识 NumPy 的一个本事，叫广播。一行数，
# 加上一列数，会得到一整张表：每个格子，是它那一列头上的数，加上它那一行左边的数。
# %% [7]
row = np.array([0, 1, 2, 3])
col = np.array([[0], [10], [20]])
print(row.shape, col.shape)
print(row + col)

# 用它来造图案。x 是一行，200 个数；y 是一列，也是 200 个，reshape(-1,
# 1)，负 1 是说：有多少行，你自己算。每个格子，算一个正弦，加一个余弦。
# %% [8]
x = np.linspace(0, 12, 200)
y = x.reshape(-1, 1)
z = np.sin(x) + np.cos(y)
print(z.shape)
fig, ax = plt.subplots()
ax.imshow(z, extent=[0, 12, 0, 12],
          origin="lower", cmap="RdBu_r")
plt.show()

# 反过来，格子很少的时候，放大以后，是什么样子？由 interpolation 管，意思是插值，
# 就是在已有的数之间，补上中间的数。"nearest"，取最近的，一格就是一块颜色，边界清楚；
# "bilinear"，在格子之间慢慢过渡，看上去是模糊的。
# %% [9]
fig, axes = plt.subplots(1, 2, figsize=(9, 4),
                         layout="constrained")
for ax, k in zip(axes, ["nearest", "bilinear"]):
    ax.imshow(a, interpolation=k)
    ax.set_title(k)
plt.show()

# 彩色照片
# 先亲手做一张最小的：2 行 3 列，六个像素。每个像素，写三个 0 到 1 的数。
# %% [10]
tiny = np.array([
    [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
    [[1, 1, 0], [1, 1, 1], [0, 0, 0]]], float)
print(tiny.shape)
fig, ax = plt.subplots(figsize=(6, 4))
ax.imshow(tiny)
plt.show()

# 再看一张真正的照片，Matplotlib 自带的。拍的是格蕾丝·霍珀，美国的计算机先驱，
# 美国海军的官方照片。plt.imread，读图像；路径，用第 17 集的
# get_sample_data 来取。你自己的照片，直接写文件名就行。
# %% [11]
from matplotlib import cbook
path = cbook.get_sample_data("grace_hopper.jpg")
img = plt.imread(path)
print(img.shape, img.dtype, img.max())
fig, ax = plt.subplots()
ax.imshow(img)
plt.show()

# 既然是数组，就能切。第 6 集讲过切片：冒号前面是开头，后面是结尾。取出 10 到 350 行，
# 90 到 430 列，就是头的部分。变成灰度，就用第 22 集的亮度公式，三个颜色按比例加起来。
# %% [12]
head = img[10:350, 90:430]
gray = (0.3 * img[:, :, 0] + 0.59 * img[:, :, 1]
        + 0.11 * img[:, :, 2])
print(head.shape, gray.shape)
fig, axes = plt.subplots(1, 3, figsize=(11, 4.4),
                         layout="constrained")
axes[0].imshow(img)
axes[1].imshow(head)
axes[2].imshow(gray, cmap="gray")
for ax in axes:
    ax.axis("off")
plt.show()

# 热力图
# 最后，做一张最常用的：热力图，heatmap。五个城市之间，每天有几趟车，编的数。行，
# 是从哪里出发；列，是到哪里去。
# %% [13]
city = ["甲", "乙", "丙", "丁", "戊"]
trip = np.array([[0, 32, 18, 5, 9],
                 [30, 0, 24, 12, 7],
                 [17, 25, 0, 21, 14],
                 [6, 11, 20, 0, 28],
                 [8, 7, 15, 27, 0]])

# 步骤是：先 imshow；再把刻度换成城市的名字；然后两层循环，在每一格写上数。底色深的地方，
# 字用白的，底色浅的地方，字用黑的，这样才看得清。
# %% [14]
fig, ax = plt.subplots(figsize=(7, 5.5))
im = ax.imshow(trip, cmap="Blues")
ax.set_xticks(range(5), city)
ax.set_yticks(range(5), city)
ax.set_xlabel("到达")
ax.set_ylabel("出发")
for i in range(5):
    for j in range(5):
        c = "white" if trip[i, j] > 18 else "black"
        ax.text(j, i, trip[i, j], color=c,
                ha="center", va="center")
fig.colorbar(im, label="每天几趟")
plt.show()

# 练一练
# i 是一行，0 到 7；i.reshape(-1, 1) 是一列；加起来，就是行号加列号。
# 余数是 0 或者 1；用 gray_r，0 是白，1 是黑。
# %% [15]
i = np.arange(8)
board = (i + i.reshape(-1, 1)) % 2
print(board[:2])
fig, ax = plt.subplots()
ax.imshow(board, cmap="gray_r")
plt.show()
