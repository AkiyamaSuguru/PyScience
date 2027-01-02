# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 26 集：箭头图与流线图：有方向的数据

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 26 集：箭头图与流线图：有方向的数据
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 一个箭头，两个数
# 开头这几行，照旧。一个箭头，可以拆成两个数：往右走多少，叫 u；往上走多少，叫 v。往左，u
# 就是负的；往下，v 就是负的。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# 比如，u 等于 3，v 等于 4，单位是米每秒。箭头往右 3 格，往上 4 格，斜着指向右上。
# 它的长度，用勾股定理：3 的平方，加 4 的平方，再开根号，是 5，这就是风速。
# %% [2]
fig, ax = plt.subplots()
ax.quiver(0, 0, 3, 4, angles="xy",
          scale_units="xy", scale=1,
          color="tab:red")
ax.plot([0, 3, 3], [0, 0, 4], "--", color="gray")
ax.text(1.5, 0.15, "u = 3")
ax.text(3.1, 2, "v = 4")
ax.set(xlim=(-1, 5), ylim=(-1, 5), aspect="equal")
ax.grid(alpha=0.4)
plt.show()

# 要从 u、v 算大小，NumPy 有现成的：np.hypot(u, v)，hypotenuse
# 是直角三角形的斜边。
# %% [3]
np.hypot(3, 4)

# quiver：很多箭头
# 六个地点的风。每个地点，四个数：位置的横坐标、纵坐标，单位是公里；风的 u 和 v，
# 单位是米每秒。是编的数。
# %% [4]
px = np.array([1, 3, 5, 1, 3, 5])
py = np.array([1, 1, 1, 3, 3, 3])
u = np.array([4, 6, 8, 3, 5, 9])
v = np.array([1, 2, 0, 3, 4, -2])
speed = np.hypot(u, v)
print(speed.round(1))

# 四样东西，按次序交给 quiver，一次画六个箭头。第五个参数，还能给一个数，变成颜色：
# 这里用风速，配上颜色条。
# %% [5]
fig, ax = plt.subplots(figsize=(8, 5))
q = ax.quiver(px, py, u, v, speed)
ax.plot(px, py, "ko", markersize=5)
ax.set(xlim=(0, 7), ylim=(0, 4),
       xlabel="东西（公里）", ylabel="南北（公里）")
fig.colorbar(q, label="风速（米/秒）")
plt.show()

# 自己定长短，用 scale：画多大的数，才有整个坐标区那么宽。写 40，就是 40 米每秒的风，
# 和图一样宽；10 米每秒，就是四分之一宽。数越小，箭头越长，正好反过来，要留意。再加一个图例，
# ax.quiverkey，key 就是图例的意思。
# %% [6]
fig, ax = plt.subplots(figsize=(8, 5))
q = ax.quiver(px, py, u, v, speed, scale=40)
ax.quiverkey(q, X=0.15, Y=0.92, U=5,
             label="5 米/秒", labelpos="E")
ax.set(xlim=(0, 7), ylim=(0, 4))
plt.show()

# 箭头太密，抽稀
# 41 乘 41 个点，全画出来，是什么样子？左边，全部画；右边，每隔 4 个，取一个。
# %% [7]
a = np.linspace(-2, 2, 41)
X, Y = np.meshgrid(a, a)
U, V = -Y, X
fig, axes = plt.subplots(1, 2, figsize=(10, 5),
                         layout="constrained")
axes[0].quiver(X, Y, U, V)
k = 4
axes[1].quiver(X[::k, ::k], Y[::k, ::k],
               U[::k, ::k], V[::k, ::k])
axes[0].set_title("全部：1681 个")
axes[1].set_title("每 4 个取 1 个")
for ax in axes:
    ax.set_aspect("equal")
plt.show()

# streamplot：流线
# 箭头是一个地点一个。如果想看，一片树叶放进水里，会漂出怎样的路线，就要用流线：
# ax.streamplot，stream 是水流。
# %% [8]
fig, ax = plt.subplots()
speed = np.hypot(U, V)
st = ax.streamplot(X, Y, U, V, color=speed,
                   linewidth=2, density=0.8)
fig.colorbar(st.lines, label="流速")
ax.set_aspect("equal")
plt.show()

# 山坡上的水
# 看相邻两格，差多少，再除以一格的宽度，就是坡度。往右走，差多少，是一个数；往上走，差多少，
# 又是一个数。两个数合起来，就是一个箭头，它叫梯度，指向最陡的上坡。NumPy 里，是
# np.gradient。
# %% [9]
x = np.linspace(-3, 3, 61)
y = np.linspace(-2, 2, 41)
X, Y = np.meshgrid(x, y)
H = (300 * np.exp(-((X + 1)**2 + Y**2) / 1.28)
     + 180 * np.exp(-((X - 1.5)**2
                      + (Y - 0.5)**2) / 0.5))
gy, gx = np.gradient(H, y, x)
print(gx.shape, gy.shape)

# 水往下流，和上坡正好相反，所以两个都加负号。画在等高线上面。
# %% [10]
fig, ax = plt.subplots(figsize=(8, 5.5))
cs = ax.contour(X, Y, H, cmap="YlGn_r",
                levels=np.arange(20, 301, 40))
ax.streamplot(X, Y, -gx, -gy, color="tab:blue",
              density=0.9, linewidth=1)
ax.clabel(cs, fontsize=11)
ax.set(aspect="equal", xlabel="东西（公里）",
       ylabel="南北（公里）")
plt.show()

# 练一练
# 取 9 个，正中间那个点，正好是 0，就成了 0 除以 0。取 10 个，就跳过了中心。看答案。
# %% [11]
a = np.linspace(-2, 2, 10)
X, Y = np.meshgrid(a, a)
r2 = X**2 + Y**2
U, V = X / r2, Y / r2
fig, ax = plt.subplots()
q = ax.quiver(X, Y, U, V, np.hypot(U, V))
fig.colorbar(q, label="快慢")
ax.set_aspect("equal")
plt.show()
