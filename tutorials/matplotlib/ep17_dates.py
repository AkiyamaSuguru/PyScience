# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 17 集：日期坐标轴：时间怎么画

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 17 集：日期坐标轴：时间怎么画
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 文字日期，错在哪里
# 开头这几行，照旧。记录了三天的步数，日期写成文字，记的时候，没有按先后。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# %% [2]
day = ["2026-01-10", "2026-01-02", "2026-01-05"]
step = [9000, 5000, 7000]
fig, ax = plt.subplots()
ax.plot(day, step, marker="o")
plt.show()

# 真正的日期
# NumPy 里的日期，类型叫 datetime64。把刚才的列表，放进 np.array，
# 后面写 dtype="datetime64[D]"。dtype 是数据的类型，[D]，是
# day，精确到天。
# %% [3]
day = np.array(day, dtype="datetime64[D]")
print(day)

# 看上去还是那几个字，可是，它已经知道自己是日期了。同样的画法，再画一次。
# %% [4]
fig, ax = plt.subplots()
ax.scatter(day, step, s=80)
plt.show()

# 日期也能做加减。两个日期相减，得到相差几天；日期加上 np.timedelta64(7,
# "D")，就是七天以后。delta 是差。
# %% [5]
a = np.datetime64("2026-02-27")
b = np.datetime64("2026-03-02")
print(b - a)
print(a + np.timedelta64(7, "D"))

# 一天一天地写太慢。np.arange，第 6 集用来造数，也能造日期：从 1 月 1 日，到
# 4 月 1 日，不含 4 月 1 日，每天一个，一共 90 天。
# %% [6]
days = np.arange("2026-01-01", "2026-04-01",
                 dtype="datetime64[D]")
print(len(days), days[0], days[-1])

# 步数用随机数来造，再画出来。横轴的刻度，是它自动挑的：每个月的 1 日和 15 日。
# %% [7]
rng = np.random.default_rng(1)
walk = rng.normal(7000, 1500, 90)
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(days, walk)
plt.show()

# 顺便看一眼，它在内部是什么。打印横轴的范围，得到的是两个两万多的数。原来，日期会换算成：从
# 1970 年 1 月 1 日起，过了多少天。这又是理念二：你给日期，它来换算位置。
# %% [8]
ax.get_xlim()

# 日期的刻度
# 上上集讲过，刻度是两件事：定位器管画在哪里，格式器管写成什么。日期有自己的一套，在
# matplotlib.dates 里，常常简写成 mdates。
# %% [9]
import matplotlib.dates as mdates

# 画一整年的气温。year 是一年 365 天，气温用正弦来造，夏天高，冬天低，再加一点随机。
# 定位器，用 mdates.MonthLocator()，每个月的 1 日，画一个刻度。
# %% [10]
year = np.arange("2026-01-01", "2027-01-01",
                 dtype="datetime64[D]")
k = np.arange(365)
temp = (15 - 12 * np.cos(2 * np.pi * (k - 20) / 365)
        + rng.normal(0, 2, 365))
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(year, temp)
ax.xaxis.set_major_locator(mdates.MonthLocator())
ax.xaxis.set_major_formatter(
    mdates.DateFormatter("%m月"))
plt.show()

# 换成每周一格。WeekdayLocator，weekday 是星期几；
# byweekday=mdates.MO，MO 是 Monday 的开头，每个星期一。文字写成月，
# 短横，日。
# %% [11]
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(days[:45], walk[:45], marker="o")
ax.xaxis.set_major_locator(
    mdates.WeekdayLocator(byweekday=mdates.MO))
ax.xaxis.set_major_formatter(
    mdates.DateFormatter("%m-%d"))
ax.grid(axis="x", alpha=0.4)
plt.show()

# 不想自己挑，也有省事的：ConciseDateFormatter，concise 是简洁的。
# 它不重复写年份，只在需要的时候，写一次年、写一次月。要把定位器也告诉它，所以先存成 loc。
# %% [12]
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(days, walk)
loc = mdates.AutoDateLocator()
ax.xaxis.set_major_locator(loc)
ax.xaxis.set_major_formatter(
    mdates.ConciseDateFormatter(loc))
plt.show()

# 从文件里读日期
# 日期多半在文件里。还是当场写一个 CSV：日期，步数。仔细看，3 日以后直接是 6 日，7
# 日以后是 10 日，中间缺了几天。
# %% [13]
from pathlib import Path

Path("walk.csv").write_text("""\
date,steps
2026-03-01,6200
2026-03-02,7100
2026-03-03,5800
2026-03-06,9400
2026-03-07,10200
2026-03-10,4300
""", encoding="utf-8")

# 读的时候，还是 np.genfromtxt，第 6 集讲过。多了一个 dtype，
# 告诉它每一列是什么：第一列是日期，第二列是小数，用逗号隔开。
# %% [14]
data = np.genfromtxt(
    "walk.csv", delimiter=",", names=True,
    dtype="datetime64[D], float")
print(data["date"][:3])

# 画出来。缺的那几天，位置空着，间隔是真实的。如果用文字日期，六个点会一样远，就看不出来了。
# %% [15]
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(data["date"], data["steps"], marker="o")
ax.xaxis.set_major_locator(mdates.DayLocator())
ax.xaxis.set_major_formatter(
    mdates.DateFormatter("%d日"))
plt.show()

# 一份真实的股价
# cbook.get_sample_data，就是取示例数据，文件名 goog.npz，里面的表，
# 叫 price_data。有两列我们用得上：date，日期；close，收盘价，
# 就是当天最后的价钱，单位是美元。
# %% [16]
from matplotlib import cbook
goog = cbook.get_sample_data("goog.npz")
price = goog["price_data"]
print(len(price))
print(price["date"][0], price["date"][-1])

# 一千多个交易日，用 YearLocator，每年 1 月 1 日一个刻度。再用第 12 集的
# axvspan，标出 2008 年这一段，开头和结尾，也要写成日期。
# %% [17]
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(price["date"], price["close"])
ax.axvspan(np.datetime64("2008-01-01"),
           np.datetime64("2008-10-14"),
           color="tab:red", alpha=0.15)
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_major_formatter(
    mdates.DateFormatter("%Y年"))
ax.set_ylabel("收盘价（美元）")
ax.set_title("谷歌股价，Matplotlib 示例数据")
plt.show()

# 常见的坑
# 坑一：读进来的日期，还是文字。画出来次序不对，或者刻度挤成黑黑的一片，因为每一个名字都要写出来。
# 看一眼 dtype，里面有 datetime64，才是日期。
# %% [18]
wrong = np.array(["2026-01-01", "2026-01-02"])
print(wrong.dtype)
print(days.dtype)

# 坑二：日期的格式，没有用 DateFormatter，直接写了字符串。
# set_major_formatter("%m-%d")，不报错，可是每个刻度，
# 写的都是“%m-%d”这几个字。直接给字符串，用的是花括号那一种，第 15 集讲的。
# %% [19]
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.plot(days, walk)
ax.xaxis.set_major_formatter("%m-%d")
plt.show()

# 练一练
# 只看一段，用 set_xlim，两头写日期；每两周，interval=2；标出一段，
# axvspan。
# %% [20]
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(year, temp)
ax.set_xlim(np.datetime64("2026-06-01"),
            np.datetime64("2026-08-31"))
ax.xaxis.set_major_locator(
    mdates.WeekdayLocator(mdates.MO, interval=2))
ax.xaxis.set_major_formatter(
    mdates.DateFormatter("%m-%d"))
ax.axvspan(np.datetime64("2026-07-10"),
           np.datetime64("2026-07-20"),
           color="tab:orange", alpha=0.2)
plt.show()
