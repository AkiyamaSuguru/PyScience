# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 40 集：回望设计哲学（下）：Matplotlib 的位置与下一步

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 40 集：回望设计哲学（下）：
# Matplotlib 的位置与下一步
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 和别的工具的关系
# 开头这几行，照旧。Python 里，画图的工具很多。先记住一件事：其中有不少，底下就是
# Matplotlib。用一个最常见的试一试：pandas，专门处理表格数据的库。它不会自动装好，
# 要自己装。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# 终端：
# ```text
# $ uv add pandas
# ```
# pd.Series，是 pandas 里的一列数据：每个数，都带着一个标签，这里的标签，
# 是第几天；这一列，还有自己的名字。打印出来，左边是标签，右边是数。
# %% [2]
import pandas as pd

days = np.arange(1, 8)
temps = [2, 4, 3, -1, -3, 0, 3]
s = pd.Series(temps, index=days, name="气温")
print(s)

# 这样的一列，自己就会画图：s.plot()。给它一个 ax，它就画在这个坐标区里。它画完以后，
# 交回来的是什么？打印看看。
# %% [3]
fig, ax = plt.subplots(figsize=(7, 4))
back = s.plot(ax=ax, marker="o", linewidth=3)
ax.set(title="一周气温", xlabel="第几天",
       ylabel="气温（度）")
print(type(back))
print(back is ax)
plt.show()

# 旧代码报错了
# 先看警告。给填色的等高线，写上数字：
# %% [4]
z = np.outer(np.arange(5), np.arange(5))
fig, ax = plt.subplots()
cs = ax.contourf(z)
ax.clabel(cs)
plt.close(fig)

# 再看报错。很多旧教程，是这样取色图的：
# %% [5]
# cmap = plt.cm.get_cmap("viridis")

# 它说，matplotlib.cm 里，没有 get_cmap 这个名字。“没有这个名字”，
# 有两种可能：自己打错了；或者，它已经被去掉了。拼写没有错，就带着函数名，去查发行说明，或者搜索：
# 函数名，加 removed，已去掉。新的写法，第 22 集用过。
# %% [6]
cmap = plt.colormaps["viridis"]
print(cmap.name)
