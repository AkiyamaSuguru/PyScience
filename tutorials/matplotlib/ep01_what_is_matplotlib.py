# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 1 集：Matplotlib 是什么：把数据变成图

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 1 集：Matplotlib 是什么：
# 把数据变成图
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 装好环境
# 现在来安装。这里用 uv，一个管理 Python 项目的工具。先建一个项目，名字随便取，这里叫
# mpl-notes；再进到这个文件夹里。
# 终端：
# ```text
# $ uv init mpl-notes --no-package
# Initialized project `mpl-notes` at `/home/me/mpl-notes`
# $ cd mpl-notes
# ```
# 然后用 uv add 装两个库。matplotlib 是主角；jupyterlab
# 是敲代码用的笔记本，图会直接显示在代码下面。
# 终端：
# ```text
# $ uv add matplotlib jupyterlab
# ```
# 如果你习惯用 pip，写成这样，也可以。
# 终端：
# ```text
# $ pip install matplotlib jupyterlab
# ```
# 装好以后，用这一行打开 Jupyter Lab。浏览器会自动打开，新建一个笔记本，就可以开始了。
# 终端：
# ```text
# $ uv run jupyter lab
# ```
# 笔记本里的第一格
# 笔记本由一个个格子组成。在格子里写代码，按 Shift+Enter，就运行这一格，
# 结果显示在格子下面。左边的数字，是运行的顺序。
# %% [1]
import matplotlib
matplotlib.__version__

# 画图，用的是它里面的一个部分，叫 pyplot。import
# matplotlib.pyplot as plt：把 pyplot 请进来，再给它起一个短名字，
# plt。以后写 plt 加一个点，就是在用它里面的东西。大家都这样写。
# %% [2]
import matplotlib.pyplot as plt

# 四步画出第一张图
# 第一步，数据。days 是第几天，从 1 到 7；temps 是这一天的气温，temps 是
# temperatures，温度的缩写。两个列表，一一对应：第 1 天，18 度；第 2 天，
# 21 度；一直到第 7 天，20 度。
# %% [3]
days = [1, 2, 3, 4, 5, 6, 7]
temps = [18, 21, 25, 24, 19, 16, 20]

# 第二步，建画布。plt.subplots() 一次给出两样东西，所以等号左边写两个名字，
# 用逗号隔开：第一样放进 fig，第二样放进 ax。
# %% [4]
fig, ax = plt.subplots()
plt.show()

# 第三步，画上去。ax.plot(days, temps)，意思是：在这个坐标区上画一条线，
# 横着的位置用 days，竖着的位置用 temps。图就出来了。
# %% [5]
fig, ax = plt.subplots()
ax.plot(days, temps)
plt.show()

# 加上说明
# 先做一件小事：把字放大。plt.rcParams，里面放着 Matplotlib
# 所有的默认设置。方括号里写 "font.size"，就是字的大小，默认是 10，这里改成 14，
# 这样在手机上也看得清。改一次，后面所有的图都跟着变。
# %% [6]
plt.rcParams["font.size"] = 14

# 再画一遍，这次多了几行。set_title 写标题；set_xlabel 写横轴的名字，
# xlabel 就是 x 轴的标签；set_ylabel 写纵轴的名字，别忘了带上单位。
# %% [7]
fig, ax = plt.subplots()
ax.plot(days, temps, marker="o")
ax.set_title("Temperature in one week")
ax.set_xlabel("Day")
ax.set_ylabel("Temperature (°C)")
plt.show()

# 存成文件
# 图画好了，想放进报告里，就要存成一个图片文件。fig.savefig：save 是保存，fig
# 是图。注意，这里用的是 fig，因为要存的是整张图，不只是坐标区。
# %% [8]
fig.savefig("week.png", dpi=200)

# 三个常见的问题
# 问题一：图的上面，多出来一行看不懂的字。这是因为最后一行没有写 plt.show()。
# 笔记本有一个习惯：一格的最后一行如果有结果，就把它显示出来。ax.plot 的结果，
# 是它画出来的那条线，所以显示了一行：这里有一个 Line2D，二维的线。这不是报错。
# 最后一行写上 plt.show()，它就不见了。
# %% [9]
fig, ax = plt.subplots()
ax.plot(days, temps)

# 问题二：两个列表，长度不一样。横着 7 个数，竖着只有 3 个数，配不成对，就会报错。报错很长，
# 不用怕，先看最后一行。报错的下面，还会留下一张空的图，因为画布已经建好了，线没有画上去。
# %% [10]
fig, ax = plt.subplots()
# ax.plot(days, [18, 21, 25])

# 问题三：subplots 少写了一个 s。plt.subplot() 也是一个真实存在的函数，
# 但是它只给一样东西，不给两样。所以报错说：这个东西，没法拆成两个。看到 cannot
# unpack，先检查有没有漏掉 s。
# %% [11]
# fig, ax = plt.subplot()

# 练一练
# 答案是这样：先写两个列表；建画布；画线，加上 marker="o"；再写标题和标签。图上看得出，
# 第 4 天卖得最多，50 个。
# %% [12]
day = [1, 2, 3, 4, 5]
bread = [30, 42, 35, 50, 46]
fig, ax = plt.subplots()
ax.plot(day, bread, marker="o")
ax.set_title("Bread sold per day")
ax.set_xlabel("Day")
ax.set_ylabel("Loaves")
plt.show()
