# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 33 集：图怎样显示出来：后端与交互

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 33 集：图怎样显示出来：后端与交互
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 后端：谁来画
# 开头这几行，照旧。前面两集讲过：图是一堆对象，它们的位置，已经换算成了像素。最后一步，
# 把它们真的画出来，交给一个专门的部分，叫后端，backend。好比同一份菜谱，可以在家做，
# 也可以在饭店做，做出来是同一道菜。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# 现在用的是哪一个？问一下。
# %% [2]
print(plt.get_backend())

# 三种场合
# 第二种，脚本，就是存成一个 .py 文件的代码。当场写一个，用第 6 集的
# %%writefile。
# %% [3]
from pathlib import Path

Path("plot.py").write_text("""\
import matplotlib.pyplot as plt

print(plt.get_backend())
fig, ax = plt.subplots()
ax.plot([1, 3, 2])
fig.savefig("plot.png")
plt.show()
""", encoding="utf-8")

# 在终端里运行它：uv run python plot.py。如果电脑有屏幕，也有能开窗口的后端，
# 就会弹出一个窗口。程序停在 plt.show() 这一行，等你看完，关掉窗口，才往下走。
# 脚本里不写这一行，窗口就不会出来，或者一闪就没了。
# 终端：
# ```text
# $ uv run python plot.py
# ```
# 要是提示没有能开窗口的后端，就装一个：uv add pyside6，PySide6
# 是做窗口的工具，装好以后，就会用 qtagg。
# 终端：
# ```text
# $ uv add pyside6
# ```
# 第三种，没有屏幕的机器，比如远程的服务器。我录视频的这台，就没有屏幕。可以直接说明，用哪个后端：
# 在命令的前面，写 MPLBACKEND=agg，这叫环境变量，告诉程序一件事。
# %% [4]
import sys

# !MPLBACKEND=agg {sys.executable} plot.py  # 笔记本专用命令，在 Jupyter 里运行

# 开头的叹号，是笔记本的命令：把这一行，交给系统的终端去执行。sys.executable，
# 是现在正在用的这个 Python。这是 Mac 和 Linux 的写法。Windows
# 的命令行里，要分成两行：先用 set 设好，再运行。
# 终端：
# ```text
# > set MPLBACKEND=agg
# > uv run python plot.py
# ```
# 点一下，有反应
# 有窗口的时候，自带的工具条，能放大、拖动、保存。还能自己加反应：点一下，打印出点的是哪里。
# 在笔记本里，要先换一个能交互的后端：装上 ipympl，再写一行 %matplotlib
# widget。
# 终端：
# ```text
# $ uv add ipympl
# ```
# 思路是：先写一个函数，说明点了以后做什么；再告诉画布：有人按下鼠标，就来叫这个函数。
# 这种做法叫事件：按下鼠标，是一件事；函数，是对它的反应。
# %% [5]
def on_click(event):
    """打印鼠标点在哪里。

    Parameters
    ----------
    event : matplotlib.backend_bases.MouseEvent
        这一次点击的全部信息。

    Returns
    -------
    None
    """
    if event.inaxes is None:
        print("点在坐标区外面")
        return
    print(f"像素 {event.x:.0f}, {event.y:.0f}")
    print(f"数据 {event.xdata:.2f}, {event.ydata:.2f}")

# 画一条曲线，然后连上：fig.canvas.mpl_connect。第一个参数，是哪一种事件，
# "button_press_event"，按下鼠标；第二个，是来叫哪个函数。函数名后面，
# 不加括号。
# %% [6]
x = np.linspace(0, 10, 200)
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(x, np.sin(x))
fig.canvas.mpl_connect("button_press_event",
                       on_click)
plt.show()

# 现在模拟一次点击：用 transData，算出数据 (5, 0.5) 在第几个像素；
# 做一个点击事件，交给画布。
# %% [7]
from matplotlib.backend_bases import MouseEvent

px, py = ax.transData.transform((5, 0.5))
click = MouseEvent("button_press_event",
                   fig.canvas, px, py, button=1)
fig.canvas.callbacks.process(
    "button_press_event", click)

# 滑块
# 布局分上下两格，下面窄窄的一格，给滑块。Slider 的参数：放在哪个坐标区，名字，最小，最大，
# valinit 是一开始的值。
# %% [8]
from matplotlib.widgets import Slider

fig, (ax, sax) = plt.subplots(
    2, 1, height_ratios=[10, 1],
    layout="constrained")
line, = ax.plot(x, np.sin(x))
slider = Slider(sax, "快慢", 0.5, 5, valinit=1)
plt.show()

# 再写一个函数 update，说明拖动以后做什么，用 slider.on_changed 连上。
# 拖动的时候，滑块就来叫它，把新的值交给它。
# %% [9]
def update(k):
    """把曲线换成 sin(kx)。

    Parameters
    ----------
    k : float
        滑块现在的值。

    Returns
    -------
    None
    """
    line.set_ydata(np.sin(k * x))
    fig.canvas.draw_idle()

slider.on_changed(update)

# 模拟拖到 3：slider.set_val(3)，和用鼠标拖，效果一样。再把图显示一次。
# %% [10]
slider.set_val(3)
fig

# 画完的图，记得关
# 用 plt.subplots 建的图，plt 都替你记着，好让 plt.show() 找得到。
# 循环里画一百张图，存成文件，不关，一百张都留在内存里，越来越慢。超过 20 张，就会警告。
# %% [11]
for i in range(21):
    plt.figure()
print(len(plt.get_fignums()))
plt.close("all")
print(plt.get_fignums())

# 也可以完全不让 plt 管：直接从 matplotlib.figure 里，拿 Figure
# 来建。画，存，用完就没了，不用关。网站后台画图，就该这样。3.11 起，想让 plt 再来管它，
# 写 plt.figure(fig)，就能显示了。
# %% [12]
from matplotlib.figure import Figure

fig = Figure(figsize=(4, 3))
ax = fig.subplots()
ax.plot([1, 3, 2])
fig.savefig("no_plt.png")
print(plt.get_fignums())

# 练一练
# 看答案。先写函数：点在 ax 里面，就画一个红点。画完，别忘了 draw_idle，让画布重画。
# %% [13]
def add_point(event):
    """在点击的地方画一个红点。

    Parameters
    ----------
    event : matplotlib.backend_bases.MouseEvent
        这一次点击的全部信息。

    Returns
    -------
    None
    """
    if event.inaxes is ax:
        ax.plot(event.xdata, event.ydata, "ro")
        fig.canvas.draw_idle()

# 再画图，连上，模拟点一次。算像素之前，先 draw 一遍，上一集讲过，不然会算错。
# %% [14]
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(x, np.sin(x))
fig.canvas.mpl_connect("button_press_event",
                       add_point)
fig.canvas.draw()
px, py = ax.transData.transform((3, -0.5))
click = MouseEvent("button_press_event",
                   fig.canvas, px, py, button=1)
fig.canvas.callbacks.process(
    "button_press_event", click)
plt.show()
