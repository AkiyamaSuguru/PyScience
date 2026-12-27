# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 29 集：实战二：图像就是数组

实战二：图像就是数组。用代码生成一张 128 × 128 的合成灰度图（一个方块、一个圆，
再加噪声），不用真实照片。
灰度图是二维 uint8 数组：取像素、裁剪、翻转和旋转都是视图；
uint8 相加相减会溢出；
用 np.histogram 看灰度分布，用布尔掩码做阈值分割；
用 sliding_window_view 做均值滤波，用相邻差分做边缘检测；
彩色图是 (高, 宽, 3) 的数组，
用 @ 加权求和转成灰度。画图用 matplotlib（需另外安装）。

运行：在本文件夹里 ``uv run --with numpy --with matplotlib python ep29_image_arrays.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 画布：一个方块和一个圆
import matplotlib.pyplot as plt
import numpy as np

H = W = 128
img = np.zeros((H, W))
img[20:60, 20:60] = 200
rows, cols = np.arange(H), np.arange(W)
yy, xx = np.meshgrid(rows, cols, indexing="ij")
circle = (yy - 85) ** 2 + (xx - 85) ** 2 < 25**2
img[circle] = 120
print(img.shape, circle.sum())

# %% [2] 加噪声，变成 uint8
rng = np.random.default_rng(0)
img = img + rng.normal(0, 15, (H, W))
img = np.clip(img, 0, 255).astype(np.uint8)
print(img.dtype, img.min(), img.max())
print(img.nbytes)


# %% [3] 一个画图的小函数
def show(images, titles, fname, vmax=255):
    n = len(images)
    fig, axes = plt.subplots(1, n, figsize=(3 * n, 3))
    for ax, im, t in zip(axes, images, titles):
        ax.imshow(im, cmap="gray", vmin=0, vmax=vmax)
        ax.set_title(t)
        ax.axis("off")
    plt.savefig(fname, dpi=80)


show([img, circle * 255], ["img", "circle * 255"], "img.png")

# %% [4] 取像素：行、列下标
print(img[40, 40], img[85, 85], img[5, 5])
print(img[38:41, 38:41])

# %% [5] 裁剪：切片是视图
crop = img[10:70, 10:70]
print(crop.shape)
print(np.shares_memory(crop, img))

# %% [6] 翻转和旋转
up = img[::-1]
lr = img[:, ::-1]
rot = np.rot90(img)
print(np.shares_memory(up, img), np.shares_memory(rot, img))
print(up.strides, lr.strides, rot.strides)
show([img, up, lr, rot], ["img", "img[::-1]", "img[:, ::-1]", "rot90"], "flip.png")

# %% [7] uint8 的坑：相加会溢出
print(img[40, 40], (img + 100)[40, 40])
brighter = img.astype(np.int16) + 100
brighter = np.clip(brighter, 0, 255).astype(np.uint8)
print(brighter[40, 40], brighter[5, 5])
a = np.array([10], dtype=np.uint8)
b = np.array([20], dtype=np.uint8)
print(a - b)

# %% [8] 灰度直方图：np.histogram
counts, edges = np.histogram(img, bins=16, range=(0, 256))
print(edges[:4])
print(counts)
fig, ax = plt.subplots(figsize=(6, 3))
ax.bar(edges[:-1], counts, width=16, align="edge")
plt.savefig("hist.png", dpi=80)

# %% [9] 阈值分割：布尔掩码
square = img > 160
print(square.sum(), 40 * 40)
mid = (img > 80) & (img <= 160)
print(mid.sum(), circle.sum())
show([square, mid], ["img > 160", "80 < img <= 160"], "mask.png", vmax=1)

# %% [10] 用掩码求区域的平均亮度
print(img[square].mean().round(1))
print(img[mid].mean().round(1))
print(img[~square & ~mid].mean().round(1))

# %% [11] 均值滤波：5 × 5 滑动窗口求平均
from numpy.lib.stride_tricks import sliding_window_view

win = sliding_window_view(img, (5, 5))
smooth = win.mean(axis=(2, 3))
print(win.shape, smooth.shape)
print(img[90:110, 5:15].std().round(1))
print(smooth[90:110, 5:15].std().round(1))
show([img, smooth], ["img", "5 x 5 mean"], "smooth.png")

# %% [12] 边缘检测：相邻差分
gx = np.abs(np.diff(smooth, axis=1))[:-1, :]
gy = np.abs(np.diff(smooth, axis=0))[:, :-1]
edge = gx + gy
print(gx.shape, gy.shape, edge.shape)
print(edge[30, 10:20].round(0))
show([smooth, edge * 3], ["smooth", "edge * 3"], "edge.png")

# %% [13] 彩色图：(高, 宽, 3) 的数组
rgb = np.zeros((H, W, 3), dtype=np.uint8)
rgb[20:60, 20:60] = [220, 40, 40]
rgb[circle] = [40, 180, 60]
print(rgb.shape, rgb.nbytes)
print(rgb[40, 40], rgb[85, 85], rgb[5, 5])

# %% [14] 加权求和转成灰度：@
w = np.array([0.299, 0.587, 0.114])
gray = rgb @ w
print(gray.shape)
print(gray[40, 40].round(1), gray[85, 85].round(1))
fig, axes = plt.subplots(1, 2, figsize=(6, 3))
axes[0].imshow(rgb)
axes[1].imshow(gray, cmap="gray", vmin=0, vmax=255)
for ax in axes:
    ax.axis("off")
plt.savefig("rgb.png", dpi=80)

# %% [15] 取一个颜色通道：也是视图
red = rgb[:, :, 0]
print(red.shape, np.shares_memory(red, rgb))
print(red.strides, rgb.strides)

# %% [16] 练一练：先想结果，再运行
p = np.array([[10, 200], [250, 30]], dtype=np.uint8)
print(p[::-1, ::-1])
print((p > 100).sum())
print(p[1, 0] + p[0, 0])
