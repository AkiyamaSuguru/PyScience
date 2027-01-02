# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 30 集：保存图片：大小、清晰度与格式

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 30 集：保存图片：大小、清晰度与格式
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 英寸、像素、dpi
# 开头这几行，照旧。一张图，有三个和大小有关的数。第一，画布有多大，单位是英寸，就是
# figsize；1 英寸等于 2.54 厘米。第二，每英寸里有多少个小点，叫 dpi，dots
# per inch。第三，总共有多少个小点，就是像素。三个数，只有一条公式。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# 亲手核对一下。画布 4 乘 3 英寸，用两种 dpi 各存一张，再读回来，看有多少像素。
# %% [2]
fig, ax = plt.subplots(figsize=(4, 3))
ax.plot([1, 3, 2], marker="o")
for d in [100, 300]:
    fig.savefig(f"dpi{d}.png", dpi=d)
    img = plt.imread(f"dpi{d}.png")
    print(d, img.shape)
plt.close(fig)

# 字的大小
# 做一个实验。同样的代码，画布一张 4 乘 3 英寸，一张 12 乘 9 英寸，都存下来；
# 再把两张照片，放进一样宽的格子里。这就像把两张图，插进同一份文档，都缩放到一样宽。
# %% [3]
for w in [4, 12]:
    fig, ax = plt.subplots(figsize=(w, w * 0.75),
                           layout="constrained")
    ax.plot([1, 3, 2], marker="o")
    ax.set(title="一周的销量", xlabel="星期")
    fig.savefig(f"w{w}.png", dpi=1200 / w)
    plt.close(fig)
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5),
                         layout="constrained")
for ax, w in zip(axes, [4, 12]):
    ax.imshow(plt.imread(f"w{w}.png"))
    ax.set_title(f"画布宽 {w} 英寸")
    ax.axis("off")
plt.show()

# 位图和矢量图
# 分别在哪里？放大看。先存一张 dpi 60 的图，切出左上角一小块，放大；旁边是同一块，
# 用很高的 dpi 存的，放大以后的样子，就和矢量图差不多。
# %% [4]
x = np.linspace(0, 10, 200)
fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(x, np.sin(x), linewidth=3)
fig.savefig("low.png", dpi=60)
fig.savefig("high.png", dpi=1200)
plt.close(fig)
fig, axes = plt.subplots(1, 2, figsize=(10, 4.5),
                         layout="constrained")
for ax, f in zip(axes, ["low", "high"]):
    img = plt.imread(f + ".png")
    n = img.shape[0] // 3
    ax.imshow(img[:n, :n], interpolation="nearest")
    ax.set_title(f)
    ax.axis("off")
plt.show()

# 再看文件有多大。pathlib 是 Python 自带的，管文件的路径；
# .stat().st_size，是文件的大小，单位是字节。
# %% [5]
from pathlib import Path

fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(x, np.sin(x), linewidth=3)
for f in ["a.png", "a.jpg", "a.pdf", "a.svg"]:
    fig.savefig(f, dpi=300)
    print(f, Path(f).stat().st_size)
plt.close(fig)

# 按论文的尺寸做一张
# 画布小了，字也要跟着小：正文一般 8 到 10 磅，图里用 8 磅。用第 23 集的
# rc_context，只在这张图里改。线宽 1，点也小一些。
# %% [6]
t = np.arange(0, 11)
y = 100 * np.exp(-t / 4)
with plt.rc_context({"font.size": 8,
                     "lines.linewidth": 1,
                     "lines.markersize": 4}):
    fig, ax = plt.subplots(figsize=(8.5, 6, "cm"),
                           layout="constrained")
    ax.plot(t, y, "o-")
    ax.set(xlabel="时间（小时）", ylabel="剩余（%）")
    fig.savefig("paper.pdf")
    fig.savefig("paper.png", dpi=600)
    plt.show()

# 存两份：PDF 用来投稿，PNG 用来预览。核对一下像素：8.5 除以 2.54，乘 600，
# 是 2007。
# %% [7]
print(8.5 / 2.54 * 600)
print(plt.imread("paper.png").shape)

# 其他参数
# tight 有一个副作用，要留意：裁掉白边，图的大小就变了。原来是 400 乘 300，现在呢？
# %% [8]
fig, ax = plt.subplots(figsize=(4, 3))
ax.plot([1, 3, 2], marker="o")
fig.savefig("t.png", dpi=100,
            bbox_inches="tight")
print(plt.imread("t.png").shape)
plt.close(fig)

# 常见的坑
# 坑一：存出来一片空白。先写了 plt.show()，再写 plt.savefig。显示完，
# 这张图就结束了；plt.savefig 找不到它，就新建一张空的，存了下来。
# %% [9]
fig, ax = plt.subplots()
ax.plot([1, 3, 2])
plt.show()
plt.savefig("blank.png")
print(plt.imread("blank.png").min())
plt.close()

# 练一练
# 看答案。16 除以 2.54，乘 300，是 1889 点几，取整数。
# %% [10]
with plt.rc_context({"font.size": 9}):
    fig, ax = plt.subplots(figsize=(16, 7, "cm"),
                           layout="constrained")
    ax.plot(x, np.cos(x))
    fig.savefig("wide.png", dpi=300)
    plt.close(fig)
print(16 / 2.54 * 300)
print(plt.imread("wide.png").shape)
