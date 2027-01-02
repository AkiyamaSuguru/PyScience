# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 2 集：设计哲学初见：四个基本想法

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 2 集：设计哲学初见：四个基本想法
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 准备：上一集的图
# 先把上一集的数据和设置，再写一遍。新开一个笔记本，就要重新 import，重新写数据，
# 因为每个笔记本都是从空白开始的。
# %% [1]
import matplotlib.pyplot as plt
plt.rcParams["font.size"] = 14
days = [1, 2, 3, 4, 5, 6, 7]
temps = [18, 21, 25, 24, 19, 16, 20]

# 想法一：每样东西都是对象
# 来试一试。ax.plot 画完线以后，会把画好的线交还给我们。因为它一次可以画好几条线，
# 所以交还的是一个列表，只画了一条，就用方括号 0，取出列表里的第一个，起名叫 line。
# %% [2]
fig, ax = plt.subplots()
lines = ax.plot(days, temps)
line = lines[0]
plt.show()

# 它是什么？用 type 问一下，type 就是类型。Line2D，二维的线。现在，
# 这条线就拿在我们手里了。
# %% [3]
type(line)

# 拿到了，就可以改。set_color，设颜色，"tab:red" 是 Matplotlib
# 自带的一种红色；set_linewidth，设粗细，默认是 1.5，这里改成 5。最后一行只写
# fig，笔记本就把这张图再显示一次。没有重新画，线已经变了。
# %% [4]
line.set_color("tab:red")
line.set_linewidth(5)
fig

# 想法二：你给数据，它来换算位置
# 想看它算出来的结果，也可以。ax.transData.transform，transform
# 是变换的意思：把数据里的位置，变成画面上的位置。里面写一对数：第 3 天，25 度。
# %% [5]
ax.transData.transform((3, 25))

# 它怎么知道该怎样换算？看坐标轴的范围。get_xlim，lim 是 limit，界限：
# 取出横轴的范围。从 0.7 到 7.3，比数据的 1 到 7 两边各宽一点点，
# 这样最边上的点不会贴着框。
# %% [6]
ax.get_xlim()

# 既然位置是算出来的，那么，换一种算法，图就变了，数据却不用动。举个例子：一种细菌，
# 每小时数量翻倍，1、2、4、8，一直到 1024。
# %% [7]
hours = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
count = [1, 2, 4, 8, 16, 32, 64, 128,
         256, 512, 1024]
fig, ax = plt.subplots()
ax.plot(hours, count, marker="o")
plt.show()

# 现在只加一行，ax.set_yscale("log")，把纵轴换成对数坐标。对数坐标的意思是：
# 往上走一格，不是加上多少，而是变成原来的 10 倍。数据一个都没改，图却变成了一条直线。
# 每小时都翻倍，一眼就看出来了。
# %% [8]
ax.set_yscale("log")
fig

# 想法三：默认就能看，处处都能改
# 不喜欢默认的样子，可以改一处，也可以整个换掉。plt.style.context，style
# 是样式，一整套搭配好的设置；"dark_background"，是深色背景的那一套。
# %% [9]
with plt.style.context("dark_background"):
    fig, ax = plt.subplots()
    ax.plot(days, temps, marker="o")
    plt.show()

# 想法四：画一次，输出到任何地方
# 来看两个例子。同一张图，存两次，文件名的结尾不一样：一个是 png，一个是 svg。
# Matplotlib 看结尾，就知道该存成哪一种。
# %% [10]
fig, ax = plt.subplots()
ax.plot(days, temps, marker="o")
fig.savefig("week.png")
fig.savefig("week.svg")
plt.show()

# 常见的坑
# 坑二：把 ax.plot 的结果，直接当成一条线来用。它是一个列表，列表没有“改颜色”这个方法，
# 所以报错。看最后一行：'list' object has no attribute
# 'set_color'，列表没有 set color 这个东西。记得先用方括号 0，把线取出来。
# %% [11]
# lines.set_color("tab:green")

# 练一练
# 答案是这样。ax.plot(...)[0]，把两步写成一步，直接拿到那条线。然后改颜色，改粗细，
# 换坐标。
# %% [12]
fig, ax = plt.subplots()
curve = ax.plot(hours, count)[0]
curve.set_color("tab:green")
curve.set_linewidth(4)
ax.set_yscale("log")
plt.show()
