# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 12 集：误差棒与填充区域：把不确定画出来

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 12 集：误差棒与填充区域：
# 把不确定画出来
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 重复测量的数据
# 开头这几行，照旧。实验是这样的：一杯热水，放在桌上，每隔 5 分钟量一次温度，从 0 到 30
# 分钟，一共 7 个时刻；整个实验，重复做 5 遍。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# 我们用公式造出数据。水温慢慢靠近室温 20 度：np.exp 是指数函数，np.exp(-t
# / 20)，从 1 开始，越来越接近 0。所以，温度从 80 度开始，越降越慢。
# %% [2]
t = np.arange(0, 35, 5)
true = 20 + 60 * np.exp(-t / 20)
rng = np.random.default_rng(2)
runs = true + rng.normal(0, 4, size=(5, 7))
print(t)
print(runs.round(1))

# 要算每个时刻的平均数，就是把每一列的五个数平均。np.mean(runs, axis=0)：
# axis=0，是顺着行往下，把五行合成一行，得到七个平均数。
# %% [3]
mean = np.mean(runs, axis=0)
print(mean.round(1))

# 标准差和标准误
# 为什么除以 n 减 1，不是除以 n？因为平均数也是用这五个数算出来的，直接除以 n，
# 会稍稍偏小，减 1，就是修正它。代码里，写 ddof=1，这个名字是“自由度少几个”的缩写；
# 不写，NumPy 默认除以 n。
# %% [4]
sd = np.std(runs, axis=0, ddof=1)
print(sd.round(2))

# 误差棒
# 画误差棒，用 ax.errorbar，error 是误差，bar 是棒。前两个参数，
# 还是横坐标和纵坐标；yerr=sd，是纵向的误差，每个点，往上画一截，往下画一截，各长 sd。
# %% [5]
fig, ax = plt.subplots()
ax.errorbar(t, mean, yerr=sd,
            marker="o", capsize=5)
ax.set_xlabel("时间（分钟）")
ax.set_ylabel("温度（°C）")
ax.set_title("误差棒：标准差，n = 5")
plt.show()

# 默认点和点之间，用线连起来。不想连线，写 linestyle="none"，只留点和误差棒。
# 也有人写 fmt="o"，就是第 7 集讲的那种简写，意思一样。误差棒的颜色和粗细，
# 也可以单独改：ecolor 是颜色，elinewidth 是粗细，开头的 e，就是 error。
# %% [6]
fig, ax = plt.subplots()
ax.errorbar(t, mean, yerr=sd, marker="o",
            linestyle="none", capsize=5,
            ecolor="gray", elinewidth=2)
plt.show()

# 横向也有误差的时候，再加 xerr，用法一样。有时候，往上和往下不一样长。这时候给两行数：
# 第一行，往下的长度；第二行，往上的长度，都写正数。
# %% [7]
low = [2, 3, 1, 2]
high = [5, 1, 4, 2]
fig, ax = plt.subplots()
ax.errorbar([1, 2, 3, 4], [10, 12, 15, 13],
            yerr=[low, high], xerr=0.2,
            marker="o", linestyle="none",
            capsize=5)
plt.show()

# 误差带
# 它要三样：横坐标，下边的线，上边的线。下边，是平均数减标准差；上边，是平均数加标准差。
# alpha=0.3，淡淡的，不盖住别的；中间再画平均数的线。
# %% [8]
fig, ax = plt.subplots()
ax.fill_between(t, mean - sd, mean + sd,
                alpha=0.3, label="±1 标准差")
ax.plot(t, mean, label="平均数")
ax.set_xlabel("时间（分钟）")
ax.set_ylabel("温度（°C）")
ax.legend()
plt.show()

# 填充两条线之间
# fill_between 不只能画误差，任何两条线之间，都可以填。比如，一周的最高和最低气温，
# 填起来，就是每天的温差。
# %% [9]
days = np.arange(1, 8)
high = np.array([18, 21, 25, 24, 19, 16, 20])
low = np.array([9, 11, 13, 12, 10, 8, 9])
fig, ax = plt.subplots()
ax.fill_between(days, low, high,
                color="tab:orange", alpha=0.3)
ax.plot(days, high, color="tab:red")
ax.plot(days, low, color="tab:blue")
plt.show()

# 还可以只填一部分。比如正弦曲线，大于 0 的地方填红色，小于 0 的地方填蓝色。用 where
# 参数，where 是“在哪里”：where=y > 0，只在 y 大于 0 的地方填。
# %% [10]
x = np.linspace(0, 4 * np.pi, 400)
y = np.sin(x)
fig, ax = plt.subplots()
ax.plot(x, y, color="black")
ax.fill_between(x, y, 0, where=y > 0,
                color="tab:red", alpha=0.4)
ax.fill_between(x, y, 0, where=y < 0,
                color="tab:blue", alpha=0.4)
plt.show()

# 点很少的时候，会缺掉几块，因为它只看给的那几个点，线在哪里穿过 0，它不管；
# 只有单独一个点在上面的地方，干脆就不填。加上 interpolate=True，
# interpolate 是插值，它就会算出准确的交点，把缺的都补上。
# %% [11]
x = np.arange(6)
y = np.array([2, -1, 1, -2, 2, 1])
fig, axes = plt.subplots(1, 2, figsize=(9, 4),
                         layout="constrained")
for ax, k in zip(axes, [False, True]):
    ax.plot(x, y, color="black")
    ax.fill_between(x, y, 0, where=y > 0,
                    interpolate=k)
    ax.set_title(f"interpolate={k}")
plt.show()

# 最后一个工具：标出一整段范围。ax.axvspan，span 是跨度，v 是竖直：从横坐标
# 5.5 到 7.5，整个高度都涂上颜色，正好盖住周末的第 6 天和第 7 天。换成
# ax.axhspan，就是横着的一条，用来标出正常范围。
# %% [12]
fig, ax = plt.subplots()
ax.plot(days, high, marker="o")
ax.axvspan(5.5, 7.5, color="gold", alpha=0.3,
           label="周末")
ax.axhspan(18, 22, color="tab:green",
           alpha=0.15, label="最舒服的气温")
ax.legend()
plt.show()

# 常见的坑
# 坑三：忘了 ddof=1。重复次数少的时候，差别不小：5 次，除以 n 的结果，只有除以 n
# 减 1 的九成左右，把不确定说小了。
# %% [13]
print(np.std([1, 2, 3, 4, 5]).round(3))
print(np.std([1, 2, 3, 4, 5], ddof=1).round(3))

# 练一练
# 标准误，是 sd / np.sqrt(5)。原始的线，用 for 一行一行取出来画，
# lightgray 是浅灰。带子和平均数后画，盖在上面。
# %% [14]
se = sd / np.sqrt(5)
fig, ax = plt.subplots()
for run in runs:
    ax.plot(t, run, color="lightgray")
ax.fill_between(t, mean - se, mean + se,
                alpha=0.4, label="±1 标准误")
ax.plot(t, mean, label="平均数")
ax.legend()
plt.show()
