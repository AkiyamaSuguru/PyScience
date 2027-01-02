# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 15 集：刻度：画在哪里、写成什么

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 15 集：刻度：画在哪里、写成什么
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 两件事：位置和文字
# 开头这几行，照旧。数据是 12 个月的销售额，单位是元，从一百多万，到三百多万。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# %% [2]
month = np.arange(1, 13)
money = np.array([1.2, 1.1, 1.5, 1.6, 1.9, 2.1,
                  2.0, 2.4, 2.6, 2.9, 3.0, 3.4]) * 1e6

# 1e6，是 Python 里大数的写法：1 后面 6 个 0，也就是一百万。先什么都不管，
# 直接画出来看。
# %% [3]
fig, ax = plt.subplots()
ax.plot(month, money, marker="o")
plt.show()

# 最直接的写法
# 最直接的办法，自己写明白。ax.set_xticks，第一个参数，是位置；第二个参数，是文字。
# 12 个月，每个月一个位置，写上“1月”“2月”。
# %% [4]
names = [f"{m}月" for m in month]
print(names[:3])
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(month, money, marker="o")
ax.set_xticks(month, names)
plt.show()

# 定位器：画在哪里
# 如果数据会变，就不能把位置写死，要告诉它一条规则，这就要用定位器。它们都在
# matplotlib.ticker 里。
# %% [5]
from matplotlib import ticker

# 最常用的是 MultipleLocator，multiple 是倍数：括号里写几，
# 就每隔几画一个。横轴，每 3 个月一个；纵轴，每 100 万一个。
# %% [6]
fig, ax = plt.subplots()
ax.plot(month, money, marker="o")
ax.xaxis.set_major_locator(
    ticker.MultipleLocator(3))
ax.yaxis.set_major_locator(
    ticker.MultipleLocator(1e6))
plt.show()

# 另一个常用的，是 MaxNLocator：不管数据多大，最多分成几格，位置它自己挑整齐的数。
# 加上 integer=True，就只用整数。人数、次数，不该出现 2.5，就用它。
# %% [7]
people = [2, 3, 3, 4, 5]
fig, axes = plt.subplots(1, 2, figsize=(9, 4),
                         layout="constrained")
for ax in axes:
    ax.plot([1, 2, 3, 4, 5], people)
axes[1].yaxis.set_major_locator(
    ticker.MaxNLocator(5, integer=True))
axes[0].set_title("默认")
axes[1].set_title("只用整数")
plt.show()

# 格式器：写成什么
# 位置定好了，再来管文字。最省事的写法，是直接给一个格式字符串："{x:.1f}"，x
# 是这个刻度的数，.1f 是保留一位小数。后面可以加任何字，比如度、公斤。
# %% [8]
fig, ax = plt.subplots()
ax.plot([1, 2, 3], [18.2, 21.5, 19.8])
ax.yaxis.set_major_formatter("{x:.1f} °C")
plt.show()

# 百分比，有专门的：PercentFormatter。括号里写的，是“多少算 100%”：数据是
# 0 到 1 的小数，就写 1；数据已经是 0 到 100，就写 100。decimals=0，
# 是不要小数。
# %% [9]
rate = [0.12, 0.35, 0.58, 0.81]
fig, ax = plt.subplots()
ax.plot([1, 2, 3, 4], rate, marker="o")
ax.yaxis.set_major_formatter(
    ticker.PercentFormatter(1, decimals=0))
ax.set_ylabel("完成的比例")
plt.show()

# 最灵活的，是自己写一个函数。回到销售额，想写成“万元”：函数拿到刻度的数 value，除以一万，
# 再加上“万”字。函数必须收两个参数，第二个 pos，是第几个刻度，这里用不上，也要写。
# %% [10]
def wan(value, pos):
    """把刻度上的数写成“万”。

    Parameters
    ----------
    value : float
        刻度的位置，单位是元。
    pos : int
        第几个刻度，这里用不到。

    Returns
    -------
    str
        例如 1500000 写成 "150万"。
    """
    return f"{value / 10000:.0f}万"

# 三个引号里的，是函数的说明书：做什么，收什么，给回什么。然后把函数交给
# set_major_formatter，注意，只写名字，不加括号：是把函数本身交给它，
# 由它对每一个刻度去调用。
# %% [11]
fig, ax = plt.subplots()
ax.plot(month, money, marker="o")
ax.yaxis.set_major_formatter(wan)
ax.set_ylabel("销售额（元）")
plt.show()

# 再来一个经典的例子：正弦曲线的横轴，写成 π 的倍数。位置：每隔 π/2 一个；文字：除以 π，
# 看是 π 的几倍，保留一位小数，后面再写一个 π。
# %% [12]
x = np.linspace(0, 2 * np.pi, 200)
fig, ax = plt.subplots()
ax.plot(x, np.sin(x))
ax.xaxis.set_major_locator(
    ticker.MultipleLocator(np.pi / 2))
ax.xaxis.set_major_formatter(
    lambda v, pos: f"{v / np.pi:.1f}π")
ax.set_xlim(0, 2 * np.pi)
plt.show()

# 次刻度；太挤的字
# 尺子上，长线之间还有短线。图上也可以加，叫次刻度，minor ticks。
# ax.minorticks_on()，打开，它自己定分几份；想自己定，用
# AutoMinorLocator(5)，两个主刻度之间，分成 5 份。
# %% [13]
fig, ax = plt.subplots()
ax.plot(month, money / 1e4)
ax.xaxis.set_major_locator(
    ticker.MultipleLocator(3))
ax.xaxis.set_minor_locator(
    ticker.MultipleLocator(1))
ax.yaxis.set_minor_locator(
    ticker.AutoMinorLocator(5))
ax.grid(which="major", alpha=0.7)
ax.grid(which="minor", alpha=0.2)
plt.show()

# 字太长、太挤，会叠在一起。可以转一个角度：rotation=45，rotation 是旋转，
# 逆时针转 45 度。可是直接转，字的正中间对着刻度，看上去像是错开了。
# %% [14]
shops = ["人民广场店", "火车站东店",
         "大学城一店", "机场到达店"]
fig, axes = plt.subplots(1, 2, figsize=(10, 4),
                         layout="constrained")
for ax, mode in zip(axes, ["default", "xtick"]):
    ax.bar(range(4), [32, 45, 27, 38])
    ax.set_xticks(range(4), shops, rotation=45,
                  rotation_mode=mode)
    ax.set_title(f'rotation_mode="{mode}"')
plt.show()

# 看懂 1e6
# 不想要它，写 ax.ticklabel_format：style="plain"，plain
# 是普通的，就是老老实实写出全部的 0；也可以改成刚才的“万”，那样更好读。
# %% [15]
fig, ax = plt.subplots()
ax.plot(month, money, marker="o")
ax.ticklabel_format(axis="y",
                    style="plain")
plt.show()

# 常见的坑
# 坑一：只改文字，不改位置。用 set_xticklabels，只给三个字母，结果，a
# 落到了图的外面，看不见；b 写在了 1，c 写在了 1.25，全错位了。它会警告：
# 只有先把位置固定了，才能用。所以一直用 set_xticks，位置和文字一起给。
# %% [16]
fig, ax = plt.subplots()
ax.plot([1, 2, 3], [5, 7, 6])
ax.set_xticklabels(["a", "b", "c"])
plt.show()

# 练一练
# 位置，用两个 MultipleLocator，主的 6，次的 1；文字，
# "{x:.0f}:00"，小时数，后面接上冒号和两个 0；纵轴，"{x:.0f} °C"。
# %% [17]
h = np.linspace(0, 24, 200)
temp = 20 + 6 * np.sin((h - 9) * np.pi / 12)
fig, ax = plt.subplots()
ax.plot(h, temp)
ax.xaxis.set_major_locator(
    ticker.MultipleLocator(6))
ax.xaxis.set_minor_locator(
    ticker.MultipleLocator(1))
ax.xaxis.set_major_formatter("{x:.0f}:00")
ax.yaxis.set_major_formatter("{x:.0f} °C")
plt.show()
