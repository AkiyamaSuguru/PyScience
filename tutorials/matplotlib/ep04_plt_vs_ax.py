# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 4 集：两套写法：plt 和 ax 怎样对应

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 4 集：两套写法：plt 和 ax
# 怎样对应
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 同一张图，两种写法
# 先准备数据。这次除了气温，再加一组：每天的降雨量，rain 是雨，单位是毫米。
# %% [1]
import matplotlib.pyplot as plt
plt.rcParams["font.size"] = 14
days = [1, 2, 3, 4, 5, 6, 7]
temps = [18, 21, 25, 24, 19, 16, 20]
rain = [0, 0, 2, 8, 15, 6, 0]

# 第一种，就是我们一直在用的。先用 plt.subplots，拿到 fig 和 ax；
# 后面的每一行，都从 ax 开始。
# %% [2]
fig, ax = plt.subplots()
ax.plot(days, temps, marker="o")
ax.set_title("Temperature")
ax.set_xlabel("Day")
ax.set_ylabel("°C")
plt.show()

# 第二种，没有 fig，也没有 ax，每一行都从 plt 开始。
# %% [3]
plt.plot(days, temps, marker="o")
plt.title("Temperature")
plt.xlabel("Day")
plt.ylabel("°C")
plt.show()

# plt 的秘密：当前图
# 想知道当前图是谁，可以问。plt.gcf()，是 get current figure
# 三个词的开头：取当前图。plt.gca()，是 get current axes：取当前坐标区。
# %% [4]
plt.plot(days, temps)
print(plt.gcf())
print(plt.gca())
plt.show()

# 两张图时，错在哪里
# 前两个数，还是一行两列；第三个数，是第几个，从 1 开始数。它建好这个坐标区，
# 并且把它设成“当前”。所以，写一次 subplot，下面的命令就画在那一块上。
# %% [5]
plt.figure(figsize=(9, 4))
plt.subplot(1, 2, 1)
plt.plot(days, temps)
plt.subplot(1, 2, 2)
plt.plot(days, rain)
plt.title("Temperature")
plt.show()

# 换成 ax 写法，左边就是 axes[0]，右边就是 axes[1]，先写哪个、后写哪个，
# 都没有关系，不会写错地方。
# %% [6]
fig, axes = plt.subplots(1, 2, figsize=(9, 4))
axes[0].plot(days, temps)
axes[1].plot(days, rain)
axes[1].set_title("Rain (mm)")
axes[0].set_title("Temperature")
plt.show()

# 常见的坑
# 坑一：把两种写法记混了，写成 ax.title("A")。报错：'Text' object
# is not callable，文字对象，不能当成命令来用。因为 ax.title 是标题本身。
# 改成 ax.set_title 就好。
# %% [7]
fig, ax = plt.subplots()
# ax.title("Temperature")

# 练一练
# 第一步，补上建画布的那一行；plot 和 grid，只把 plt 换成 ax；标题和标签，
# 还要加上 set_；保存，换成 fig；最后的 plt.show，不变。
# %% [8]
fig, ax = plt.subplots()
ax.plot(days, rain)
ax.set_title("Rain")
ax.set_ylabel("mm")
ax.grid()
fig.savefig("rain.png")
plt.show()
