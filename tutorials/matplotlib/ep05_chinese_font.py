# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 5 集：让图显示中文：字体是怎么回事

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 5 集：让图显示中文：字体是怎么回事
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 方框和警告
# 数据还是一周的气温。字号也照旧，设成 14。
# %% [1]
import matplotlib.pyplot as plt
plt.rcParams["font.size"] = 14
days = [1, 2, 3, 4, 5, 6, 7]
temps = [18, 21, 25, 24, 19, 16, 20]

# 把标题换成中文，运行。图画出来了，线也对，可是标题的四个字，全变成了方框。方框的意思是：这个字，
# 我不会写。
# %% [2]
fig, ax = plt.subplots()
ax.plot(days, temps, marker="o")
ax.set_title("一周气温")
plt.show()

# 查一查有哪些字体
# 先看看 Matplotlib 找到了哪些字体。管字体的工具，叫 font_manager，
# font 是字体，manager 是管理员，要从 matplotlib 里单独导入。
# %% [3]
from matplotlib import font_manager
names = font_manager.get_font_names()
print(len(names))
print(sorted(names)[:6])

# 你的电脑上有哪一个？让 Python 帮你查。把四个名字放进一个列表，用 for
# 一个一个取出来，name in names 是在问：这个名字，在不在刚才的列表里？在，就是
# True；不在，就是 False。
# %% [4]
fonts = ["Microsoft YaHei", "PingFang SC",
         "Hiragino Sans GB", "Noto Sans CJK SC"]
for name in fonts:
    print(name, name in names)

# 一次设好
# 现在来设。写在 plt.rcParams 里，就是改默认设置，改一次，后面的图都生效。
# 要改的第一项，叫 "font.sans-serif"。
# %% [5]
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]

# 设好了，再画一次刚才的图。标题、横轴、纵轴，都写成中文。
# %% [6]
fig, ax = plt.subplots()
ax.plot(days, temps, marker="o")
ax.set_title("一周气温")
ax.set_xlabel("第几天")
ax.set_ylabel("气温（°C）")
plt.show()

# 负号变成方框
# 中文设好了，还有一个老问题：负号。有些中文字体，比如黑体 SimHei，还有 Linux
# 上的文泉驿，里面没有数学用的负号。我们故意只用文泉驿，画一组有负数的气温；在 Windows
# 上，可以换成 SimHei。
# %% [7]
cold = [-3, -5, 0, 2, -1, 4, 6]
plt.rcParams["font.family"] = ["WenQuanYi Zen Hei"]
fig, ax = plt.subplots()
ax.plot(days, cold, marker="o")
ax.set_title("一月气温")
plt.show()

# 这个办法可以用，只是负号会短一点。更好的办法，就是刚才的兜底：在 "font.family"
# 的名单里，再加一个 DejaVu Sans。再看图：中文用文泉驿，负号到 DejaVu
# Sans 里找，两样都正常。
# %% [8]
plt.rcParams["font.family"] = ["WenQuanYi Zen Hei",
                               "DejaVu Sans"]
fig, ax = plt.subplots()
ax.plot(days, cold, marker="o")
ax.set_title("一月气温")
plt.show()

# 所以，我们的设置里，"font.family" 的第二个名字，是 DejaVu Sans，
# 负号的问题，就不会再出现。现在把它改回来。从下一集起，每一集开头，都会写上这几行。
# %% [9]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]

# 字号和粗细
# 只想改某一处，就在写字的时候加参数。fontsize，这一处的字号，写数字；
# fontweight，weight 是重量，这里指笔画的粗细，"bold" 是加粗；color
# 是颜色。
# %% [10]
fig, ax = plt.subplots()
ax.plot(days, temps, marker="o")
ax.set_title("一周气温", fontsize=24,
             fontweight="bold")
ax.set_xlabel("第几天", color="tab:blue")
ax.set_ylabel("气温（°C）", fontsize=11)
plt.show()

# 也可以只给这一处换一种字体，参数是 fontfamily，family 是家族，
# 一个字体和它的粗体、细体，合起来叫一个家族。这里标题用思源宋体，Noto Serif CJK
# SC；Windows 上可以写 SimSun，就是宋体。
# %% [11]
fig, ax = plt.subplots()
ax.plot(days, temps, marker="o")
ax.set_title("一周气温", fontsize=24,
             fontfamily="Noto Serif CJK SC")
ax.set_xlabel("第几天")
plt.show()

# 要同时改好几项设置，可以写在一起：plt.rcParams.update，update 是更新，
# 括号里是一个字典：冒号左边是设置的名字，右边是它的值。
# %% [12]
plt.rcParams.update({
    "font.size": 14,
    "axes.titlesize": 20,
    "axes.titleweight": "bold"})

# "axes.titlesize"，是坐标区标题的字号；"axes.titleweight"，
# 是标题的粗细。设好以后，不用每次都写参数。还有更多这样的设置，第 23 集专门讲。
# %% [13]
fig, ax = plt.subplots()
ax.plot(days, temps, marker="o")
ax.set_title("一周气温")
plt.show()

# 常见的坑
# 坑一：名字写错。比如把 Microsoft YaHei 写成中文的“微软雅黑”，
# 名单里又只有这一个。这时会先冒出来一长串 findfont，找字体，没有找到；
# 它只好退回备用的字体，所以后面，照样会说缺字。
# %% [14]
plt.rcParams["font.sans-serif"] = ["微软雅黑"]
fig, ax = plt.subplots()
ax.set_title("一周气温")
plt.show()

# 练一练
# 第一步，把名单改回来。刚才的坑里，只动了 font.sans-serif，所以
# font.family 不用再写。
# %% [15]
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]

# 第二步，画图。前面用 update 把标题设成了加粗，所以这里写
# fontweight="normal"，normal 是正常粗细：写在这一处的参数，
# 比总的设置优先。再看图：中文、负号、度数的小圆圈，都正常。
# %% [16]
fig, ax = plt.subplots()
ax.plot(days, cold, marker="o")
ax.set_title("一月气温", fontsize=24,
             fontweight="normal")
ax.set_ylabel("气温（°C）")
plt.show()
