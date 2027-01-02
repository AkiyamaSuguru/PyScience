# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 8 集：散点图：看两个量的关系

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 8 集：散点图：看两个量的关系
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 第一张散点图
# 开头这几行，照旧。数据是 10 名学生：hours，每天学习几个小时；score，考了多少分。
# 第一个数对第一个数，是同一个人。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# %% [2]
hours = np.array([1, 2, 2.5, 3, 4,
                  4.5, 5, 6, 7, 8])
score = np.array([52, 55, 61, 60, 68,
                  66, 75, 78, 83, 90])

# 画散点图的方法，叫 ax.scatter，scatter 是撒开、散布的意思。括号里，先横坐标，
# 再纵坐标。每个学生，就是一个点。
# %% [3]
fig, ax = plt.subplots()
ax.scatter(hours, score)
ax.set_xlabel("每天学习（小时）")
ax.set_ylabel("成绩（分）")
plt.show()

# 颜色：第三个量
# 横坐标一个量，纵坐标一个量，还想加第三个量，怎么办？用颜色。比如，每个学生每天睡几个小时。
# %% [4]
sleep = np.array([9, 8.5, 6, 8, 8,
                  6, 7.5, 7, 7, 8])

# 写法是 c=sleep，c 是 color 的缩写。给它一组数，每个点一个，
# Matplotlib 就按数的大小，给每个点挑一种颜色。
# %% [5]
fig, ax = plt.subplots()
sc = ax.scatter(hours, score, c=sleep,
                s=100)
fig.colorbar(sc, label="睡眠（小时）")
ax.set_xlabel("每天学习（小时）")
ax.set_ylabel("成绩（分）")
plt.show()

# 大小：第四个量
# 画出来看一看。四个点，s 依次是 100、400、900、1600，直径就是
# 10、20、30、40，一步一步均匀地变大。
# %% [6]
fig, ax = plt.subplots()
ax.scatter([1, 2, 3, 4], [1, 1, 1, 1],
           s=[100, 400, 900, 1600])
ax.set_xlim(0, 5)
plt.show()

# 来画一张气泡图。五个城市，数据是编的：area，面积，单位是平方公里；people，人口，
# 单位是万人；income，人均收入，单位是万元。横轴是面积，纵轴是收入，圆点的大小是人口。
# %% [7]
name = ["甲", "乙", "丙", "丁", "戊"]
area = np.array([300, 800, 500, 1200, 950])
income = np.array([6.2, 7.5, 5.1, 8.8, 6.0])
people = np.array([120, 640, 260, 980, 410])

# s=people * 2：人口太小，直接用，圆点不够大，所以全部乘以同一个数。乘多少，
# 只看好不好看；但是必须每个都乘一样的数，比例才不变。edgecolors，是圆点边线的颜色，
# 这里用黑色，看得更清楚。
# %% [8]
fig, ax = plt.subplots()
ax.scatter(area, income, s=people * 2,
           alpha=0.6, edgecolors="black")
for x, y, n in zip(area, income, name):
    ax.text(x, y, n, ha="center", va="center")
ax.set_xlim(0, 1500)
ax.set_ylim(4, 10)
ax.set_xlabel("面积（平方公里）")
ax.set_ylabel("人均收入（万元）")
plt.show()

# 点重叠了怎么办
# 点多了，会叠在一起，一片颜色，看不出哪里更密。造 2000 个点来看：rng.normal，
# 两组都是平均 0，标准差 1。
# %% [9]
rng = np.random.default_rng(1)
x = rng.normal(0, 1, 2000)
y = x + rng.normal(0, 1, 2000)
fig, axes = plt.subplots(1, 2, figsize=(9, 4),
                         layout="constrained")
axes[0].scatter(x, y)
axes[1].scatter(x, y, alpha=0.15, s=20)
axes[0].set_title("不透明")
axes[1].set_title("alpha=0.15, s=20")
plt.show()

# 相关与趋势线
# NumPy 里，用 np.corrcoef，correlation coefficient，
# 相关系数的缩写。它给回一个两行两列的表：对角线上，是自己和自己，永远是 1；另外两个，
# 就是我们要的，约等于 0.99，关系很强。
# %% [10]
np.corrcoef(hours, score)

# a 和 b 怎么定？np.polyfit(hours, score, 1)：poly 是多项式，
# fit 是拟合，就是找一条最贴近这些点的线；最后的 1，表示一次，也就是直线。
# %% [11]
a, b = np.polyfit(hours, score, 1)
print(a, b)

# 把线画上去。直线，两个点就够：xs 是 0 和 9，a * xs + b，按公式算出两个高度。
# 点和线，画在同一个 ax 上。
# %% [12]
xs = np.array([0, 9])
fig, ax = plt.subplots()
ax.scatter(hours, score, label="学生")
ax.plot(xs, a * xs + b, color="tab:red",
        label="趋势线")
ax.set_xlabel("每天学习（小时）")
ax.set_ylabel("成绩（分）")
ax.legend()
plt.show()

# 常见的坑
# 坑二：c 和 color 用混。c，给一组数，按数的大小上色；color，给颜色的名字，
# 全部用同一种。把一组数给了 color，就会报错，它还在报错里告诉你：要用 c。
# %% [13]
fig, ax = plt.subplots()
# ax.scatter(hours, score, color=sleep)

# 练一练
# 方块，和上一集一样，写 marker="s"。np.polyfit 给回的第一个数，是斜率，
# 就是答案；打印的时候，.round(2) 保留两位小数。
# %% [14]
height = np.array([172, 160, 181, 168,
                   175, 158, 178, 165])
weight = np.array([72, 50, 74, 55,
                   64, 56, 80, 62])
a, b = np.polyfit(height, weight, 1)
print(a.round(2))
xs = np.array([155, 185])
fig, ax = plt.subplots()
ax.scatter(height, weight, marker="s", s=80)
ax.plot(xs, a * xs + b, color="tab:red")
plt.show()
