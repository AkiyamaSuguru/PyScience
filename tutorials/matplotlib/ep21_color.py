# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 21 集：颜色：怎样指定，怎样选

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 21 集：颜色：怎样指定，怎样选
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 颜色是三个数
# 开头这几行，照旧。屏幕上的每个小点，都由红、绿、蓝三种光合成。英文是
# red、green、blue，合起来叫 RGB。每种光有多亮，用一个数表示：0 是不亮，1
# 是最亮。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# 管颜色的工具，在 matplotlib.colors 里，常常简写成 mcolors。
# to_rgb，把任何一种写法，换成三个数。看看默认的蓝色。
# %% [2]
import matplotlib.colors as mcolors
print(mcolors.to_rgb("tab:blue"))
print(mcolors.to_hex("tab:blue"))

# 几种写法
# 都画出来看看。
# %% [3]
ways = ["red", "tab:red", "#1f77b4",
        (0.12, 0.47, 0.71), "0.5", ("red", 0.3)]
fig, ax = plt.subplots(figsize=(8, 4.5))
for i, c in enumerate(ways):
    ax.barh(i, 1, color=c)
    ax.text(1.05, i, repr(c), va="center",
            fontsize=18)
ax.set_xlim(0, 2.2)
ax.invert_yaxis()
ax.axis("off")
plt.show()

# 默认的十种颜色
# 画几条线，不写颜色，它们自己就不一样：蓝、橙、绿、红……这一串颜色，叫颜色循环：一条线取一个，
# 十个取完，再从头来。所以，第十一条线，又是蓝色。
# %% [4]
x = np.arange(5)
fig, ax = plt.subplots(figsize=(8, 5))
for i in range(12):
    ax.plot(x, x * 0 + i, linewidth=8,
            label=f"第 {i + 1} 条")
ax.legend(loc="upper left",
          bbox_to_anchor=(1.02, 1))
plt.show()

# Matplotlib 里，成套的颜色，有十几套，存在 plt.color_sequences
# 里，sequence 是一串。要换掉一个坐标区的，用 ax.set_prop_cycle：
# prop 是 property，属性，cycle 是循环。写 color=，给一套的名字，
# 或者自己写一个列表。要在画线之前写。
# %% [5]
print(list(plt.color_sequences))

# 怎样选
# 第一种用法，突出一个。五种商品的销量，全都不同颜色，眼睛不知道看哪里；全部用灰色，
# 只有要讲的那个用彩色，一眼就看到了。
# %% [6]
name = ["茶", "咖啡", "果汁", "牛奶", "汽水"]
sale = [32, 58, 41, 27, 36]
fig, axes = plt.subplots(1, 2, figsize=(10, 4),
                         sharey=True,
                         layout="constrained")
axes[0].bar(name, sale, color=["C0", "C1", "C2",
                               "C3", "C4"])
axes[1].bar(name, sale, color=["0.8", "tab:orange",
                               "0.8", "0.8", "0.8"])
axes[0].set_title("五种颜色")
axes[1].set_title("只突出咖啡")
plt.show()

# 第二种用法，区分几样东西。这时要记住：同一样东西，在哪张图里，都用同一种颜色。不然，
# 这张图里咖啡是橙色，下一张是绿色，别人就看错了。办法是，先用字典定好，每张图都从这里取。
# %% [7]
colors = {"北京": "#0072B2", "昆明": "#E69F00",
          "广州": "#009E73"}
month = np.arange(1, 13)
temps = {
    "北京": [-3, 0, 7, 15, 21, 25, 27, 26, 21, 14, 5, -1],
    "昆明": [9, 11, 14, 17, 19, 20, 20, 20, 18, 16, 12, 9],
    "广州": [14, 15, 18, 22, 26, 28, 29, 29, 27, 24, 20, 15],
}

# 让大家都分得清
# 回到开头的问题：分不清红和绿的人，看到的是什么？可以粗略地算出来。2009 年，
# 有三位研究者发表了一组换算的比例：新的红、绿、蓝，都由原来的三个数，按比例混合。
# %% [8]
def see(color):
    """估算分不清红绿的人看到的颜色。

    Parameters
    ----------
    color : str or tuple
        Matplotlib 认得的颜色。

    Returns
    -------
    np.ndarray
        三个数，红、绿、蓝，0 到 1。
    """
    r, g, b = mcolors.to_rgb(color)
    new = [0.37 * r + 0.86 * g - 0.23 * b,
           0.28 * r + 0.67 * g + 0.05 * b,
           -0.01 * r + 0.04 * g + 0.97 * b]
    return np.clip(new, 0, 1)

# 用它来看两组颜色：一组，是常见的红、绿、棕；另一组，是 okabe_ito 里的三种。上面一排，
# 是一般人看到的，下面一排，是算出来的。
# %% [9]
a = ["tab:red", "tab:green", "tab:brown"]
b = ["#0072B2", "#E69F00", "#009E73"]
fig, axes = plt.subplots(1, 2, figsize=(10, 4),
                         layout="constrained")
for ax, cs in zip(axes, [a, b]):
    for i, c in enumerate(cs):
        ax.bar(i, 1, bottom=1.1, color=c)
        ax.bar(i, 1, color=see(c))
    ax.set_xticks([])
    ax.set_yticks([0.5, 1.6], ["估算", "原来"])
axes[0].set_title("红、绿、棕")
axes[1].set_title("okabe_ito 里的三种")
plt.show()

# okabe_ito，是日本的冈部正隆和伊藤启两位学者，专门为这件事挑出来的八种颜色，3.11
# 版起，Matplotlib 自带了。类似的还有 petroff10，十种颜色，
# 也照顾到了色觉不同的人。
# %% [10]
fig, ax = plt.subplots(figsize=(8, 3))
cs = plt.color_sequences["okabe_ito"]
for i, c in enumerate(cs):
    ax.bar(i, 1, width=1, color=c)
ax.axis("off")
plt.show()

# 还有一条更稳妥的办法：不要只靠颜色。线，再加上不同的线型、不同的标记；名字，直接写在旁边。这样，
# 打印成黑白，也分得清。
# %% [11]
styles = {"北京": ("-", "o"), "昆明": ("--", "s"),
          "广州": (":", "^")}
fig, ax = plt.subplots(layout="constrained")
for city, t in temps.items():
    ls, mk = styles[city]
    ax.plot(month, t, color=colors[city],
            linestyle=ls, marker=mk, linewidth=2)
    ax.text(12.4, t[-1], city, va="center",
            color=colors[city])
ax.set(xlabel="月份", ylabel="平均气温（°C）",
       xticks=month)
ax.spines[["top", "right"]].set_visible(False)
plt.show()

# 常见的坑
# 坑一：三个数写成了 0 到 255。设计软件里抄来的 (31, 119, 180)，直接写进去，
# 就报错：要 0 到 1 的数。除以 255 就行，或者用十六进制。
# %% [12]
fig, ax = plt.subplots()
# ax.plot([1, 2], color=(31, 119, 180))

# 练一练
# 第一题：ff 是 255，除以 255，是 1；80，8 乘以 16，是 128，除以 255，
# 约等于 0.5；00，是 0。红最亮，绿一半，没有蓝，是橙色。用代码验证。
# %% [13]
print(mcolors.to_rgb("#ff8000"))

# 第二题：把两种颜色交给 see，比一比三个数。
# %% [14]
print(see("tab:green").round(2))
print(see("tab:orange").round(2))
