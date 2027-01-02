# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 23 集：样式与默认设置：一次设好，处处生效

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 23 集：样式与默认设置：一次设好，
# 处处生效
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 默认值的大字典
# 开头这几行，照旧。写了这么多集，今天终于要仔细看它了。plt.rcParams：params
# 是参数；rc 是很早的 Unix 系统留下来的叫法，一个程序启动时先读的设置，就叫 rc 文件。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# 它就是一个大字典，里面装着所有的默认值。看看有多少项，再取几项出来。
# %% [2]
print(len(plt.rcParams))
print(plt.rcParams["lines.linewidth"])
print(plt.rcParams["figure.figsize"])
print(plt.rcParams["font.size"])

# 三百多项，记不住，怎么找？用 find_all，把名字里带某个词的，都找出来。想改标题，就找
# title。
# %% [3]
print(plt.rcParams.find_all("axes.title"))

# 一直改，临时改
# 改一项，像改字典一样：方括号里写名字，等号后面写新的值。从这一行起，后面新建的图，都用它。
# 一次改好几项，用 update，给一个字典。
# %% [4]
temps = [2, 4, 3, -1, -3, 0, 3]
plt.rcParams.update({
    "lines.linewidth": 4,
    "lines.marker": "o",
    "axes.grid": True,
    "grid.alpha": 0.4})
fig, ax = plt.subplots()
ax.plot(temps)
ax.set_title("一周气温")
plt.show()

# 改乱了，想回到最初：plt.rcdefaults()，全部恢复成 Matplotlib
# 出厂的值。注意，是全部，中文字体也没有了，所以要把开头那几行，再运行一次。
# %% [5]
plt.rcdefaults()
print(plt.rcParams["lines.linewidth"],
      plt.rcParams["font.size"])
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif",
                               "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# 有时候，只有一张图要特别一点，改完还得改回去，容易忘。用 with
# plt.rc_context：context 是上下文，缩进在里面的几行，用新的设置；出来以后，
# 自动恢复。
# %% [6]
with plt.rc_context({"lines.linewidth": 8,
                     "font.size": 20}):
    fig, ax = plt.subplots()
    ax.plot(temps)
    ax.set_title("只有这一张是粗线、大字")
    plt.show()
print(plt.rcParams["lines.linewidth"])

# 自带的样式
# 一项一项改，还是慢。Matplotlib 自带了二十几套配好的，叫样式，style。名字都在
# plt.style.available 里，available 是可以用的。
# %% [7]
print(len(plt.style.available))
print(plt.style.available[:8])

# 把四种放在一起看看。每一格，都在自己的样式里建。fig.add_subplot(2, 2, i
# + 1)：在画布上加一个坐标区，两行两列里的第几个，从 1 数起，和第 4 集的
# plt.subplot 一样。
# %% [8]
names = ["default", "ggplot", "bmh",
         "dark_background"]
x = np.linspace(0, 6, 50)
fig = plt.figure(figsize=(10, 6),
                 layout="constrained")
for i, n in enumerate(names):
    with plt.style.context(n):
        ax = fig.add_subplot(2, 2, i + 1)
        for k in range(4):
            ax.plot(x, np.sin(x + k))
        ax.set_title(n, color="black")
plt.show()

# 自己的样式文件
# 自带的都不合心意，就写一个自己的。样式文件，就是一个普通的文本文件，名字以 .mplstyle
# 结尾。一行一项：名字，冒号，值。
# %% [9]
from pathlib import Path

Path("mine.mplstyle").write_text("""\
# 我的样式
font.family     : sans-serif, DejaVu Sans
font.sans-serif : Microsoft YaHei, PingFang SC, Hiragino Sans GB, Noto Sans CJK SC
font.size       : 15
lines.linewidth : 2.5
axes.titlelocation : left
axes.spines.top    : False
axes.spines.right  : False
axes.grid       : True
grid.alpha      : 0.3
axes.prop_cycle : cycler(color="okabe_ito")
legend.frameon  : False
""", encoding="utf-8")

# 用的时候，写文件的路径，前面的 ./，是说就在当前文件夹里。画图的代码，只管画，样子全在文件里。
# %% [10]
plt.style.use("./mine.mplstyle")
month = np.arange(1, 13)
bj = [-3, 0, 7, 15, 21, 25, 27, 26, 21, 14, 5, -1]
km = [9, 11, 14, 17, 19, 20, 20, 20, 18, 16, 12, 9]
fig, ax = plt.subplots()
ax.plot(month, bj, label="北京")
ax.plot(month, km, label="昆明")
ax.set_title("昆明冬暖夏凉")
ax.set(xlabel="月份", ylabel="气温（°C）")
ax.legend()
plt.show()

# 常见的坑
# 坑一：换了样式，中文变成了方框。因为样式里，也写了字体，把我们设的盖掉了。所以，先用样式，
# 再设中文字体，次序不能反。
# %% [11]
plt.style.use("seaborn-v0_8-whitegrid")
print(plt.rcParams["font.family"])
fig, ax = plt.subplots(figsize=(6, 2.5))
ax.set_title("一周气温")
plt.show()

# 坑三：名字拼错了。多一个或者少一个字母，都会报错，说没有这一项，还会猜你想写哪个，照着改就行。
# %% [12]
# plt.rcParams["font.sizee"] = 14

# 练一练
# 看答案。恢复，用 plt.rcdefaults()；中文字体写在样式文件里，所以不用再设。临时，
# 用 rc_context。
# %% [13]
plt.rcdefaults()
plt.style.use("./mine.mplstyle")
with plt.rc_context({"lines.linewidth": 6,
                     "axes.grid": False}):
    fig, ax = plt.subplots()
    ax.plot(month, bj)
    ax.set_title("北京的气温")
    plt.show()
print(plt.rcParams["lines.linewidth"])
