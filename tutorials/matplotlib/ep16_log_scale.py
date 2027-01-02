# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 16 集：对数坐标：跨度很大的数怎么画

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 16 集：对数坐标：跨度很大的数怎么画
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 对数是什么
# 开头的几行，照旧，先运行。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# NumPy 里，写 np.log10。注意，np.log 后面不带 10，是另一种对数，底是
# e，约等于 2.718，叫自然对数。这一集用的，都是以 10 为底。
# %% [2]
np.log10([1, 2, 10, 20, 100, 1e6])

# 同一份数据，两种坐标
# 现在来画折纸。n 是折了几次，0 到 20；厚度，是 0.1 毫米，乘以 2 的 n 次方。
# %% [3]
n = np.arange(0, 21)
thick = 0.1 * 2.0**n
print(thick[:5])
print(thick[-1])

# 左边用普通坐标，右边用对数坐标。只差一行：ax.set_yscale("log")，scale
# 是尺度，log 是对数。
# %% [4]
fig, axes = plt.subplots(1, 2, figsize=(10, 4.5),
                         layout="constrained")
for ax in axes:
    ax.plot(n, thick, marker="o")
    ax.set_xlabel("折了几次")
axes[1].set_yscale("log")
axes[0].set_title("普通坐标")
axes[1].set_title("对数坐标")
plt.show()

# 看懂刻度
# 对数坐标的刻度，写成 10 的几次方。而且，中间的短线，越往上越密，像吉他琴颈上的一道道横条。
# 为什么？
# %% [5]
fig, ax = plt.subplots(figsize=(3, 5))
ax.set_yscale("log")
ax.set_ylim(1, 100)
ax.grid(which="both", alpha=0.4)
plt.show()

# 不习惯 10 的几次方，可以换成普通的写法，用上一集的格式字符串："{x:,.0f}"，
# 中间的逗号，是每三位加一个逗号，好数 0。来看几个城市的人口，从几万，到两千多万，是编的数。
# %% [6]
city = ["小镇", "县城", "中等城市",
        "省会", "超大城市"]
people = [3e4, 4e5, 2.5e6, 9e6, 2.4e7]
fig, ax = plt.subplots()
ax.scatter(range(5), people, s=120)
ax.set_yscale("log")
ax.set_xticks(range(5), city)
ax.yaxis.set_major_formatter("{x:,.0f}")
ax.grid(alpha=0.4)
plt.show()

# 曲线变成直线
# 所以，两根轴都用对数，幂函数就是直线。把三种函数，画在三种坐标里，看一看。
# %% [7]
x = np.linspace(1, 20, 200)
fig, axes = plt.subplots(1, 3, figsize=(11, 3.8),
                         layout="constrained")
for ax in axes:
    ax.plot(x, x**2, label="$x^2$")
    ax.plot(x, x**3, label="$x^3$")
    ax.plot(x, 1.6**x, label="$1.6^x$")
    ax.legend()
axes[1].set_yscale("log")
axes[2].set_xscale("log")
axes[2].set_yscale("log")
plt.show()

# 反过来用，更有意思：手上有一组数据，不知道规律，就画在双对数坐标上，是直线，就说明是幂函数，
# 斜率就是指数。第 8 集的 np.polyfit，正好拿来求斜率。
# %% [8]
side = np.array([1, 2, 4, 8])
area = np.array([3, 12, 48, 192])
k, b = np.polyfit(np.log10(side),
                  np.log10(area), 1)
print(k.round(3), (10**b).round(3))

# 有负数怎么办
# 可是有些数据，有正有负，跨度又很大，比如收支：赚了一百万，亏了五千。可以用 "symlog"，
# sym 是 symmetric，对称的：正的一边用对数，负的一边也用对数，靠近 0 的一小段，
# 用普通坐标接起来。
# %% [9]
profit = [-200000, -5000, -60, 30, 4000, 1000000]
fig, ax = plt.subplots()
ax.scatter(range(6), profit, s=80)
ax.set_yscale("symlog", linthresh=100)
ax.axhline(0, color="black", linewidth=1)
ax.set_ylabel("盈亏（元）")
plt.show()

# 常见的坑
# 坑一：数据里有 0，用了对数坐标，那个点就不见了。不报错，也没有提醒，连着它的线，
# 直直地掉到图外面去。先检查最小值，有 0，就想清楚它是什么意思，再决定用 symlog，
# 还是单独说明。
# %% [10]
fig, ax = plt.subplots()
ax.plot([1, 2, 3, 4, 5],
        [10, 100, 0, 1000, 50], marker="o")
ax.set_yscale("log")
plt.show()

# 练一练
# 只有纵轴用对数，所以 np.polyfit 里，只有 count 取对数，hour 不取。斜率，
# 是 lg b；要换回 b，就算 10 的斜率次方。
# %% [11]
hour = np.arange(6)
count = np.array([100, 210, 390, 820,
                  1600, 3150])
slope, b = np.polyfit(hour, np.log10(count), 1)
print((10**slope).round(2))
fig, ax = plt.subplots()
ax.semilogy(hour, count, marker="o")
ax.set_xlabel("小时")
ax.set_ylabel("个数（对数坐标）")
plt.show()
