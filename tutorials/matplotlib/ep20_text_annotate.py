# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 20 集：文字、公式与标注：把重点指给人看

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 20 集：文字、公式与标注：
# 把重点指给人看
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 写字和对齐
# 开头这几行，照旧。ax.text，第 8 集见过：给横坐标、纵坐标，和要写的字。问题是，
# 字有长有宽，坐标只是一个点，到底是字的哪里，对准这个点？
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# 画出来看最清楚。三个红点，横坐标都是 0.5，字用三种水平对齐。
# %% [2]
fig, ax = plt.subplots()
ys = [0.8, 0.5, 0.2]
for y, h in zip(ys, ["left", "center", "right"]):
    ax.plot(0.5, y, "ro")
    ax.text(0.5, y, f"ha={h}", ha=h,
            va="bottom", fontsize=22)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
plt.show()

# 字的样子，也能改：fontsize 大小，color 颜色，fontweight 粗细，第 5
# 集见过；rotation 转多少度，正数是逆时针；bbox 是底框，给一个字典。
# %% [3]
fig, ax = plt.subplots()
ax.text(0.1, 0.7, "斜着写", rotation=30,
        fontsize=24, color="tab:blue")
ax.text(0.5, 0.3, "带底框", fontsize=24,
        bbox={"boxstyle": "round",
              "facecolor": "lightyellow",
              "edgecolor": "gray"})
plt.show()

# 带箭头的标注
# 数据是一家小店 12 个月的销售额，单位是万元，编的数。8 月只有 21，比前后都低很多。
# %% [4]
month = np.arange(1, 13)
sales = np.array([42, 38, 45, 47, 50, 53,
                  52, 21, 49, 55, 61, 68])

# arrowprops 里，最要紧的是 arrowstyle："->"，就是一个普通的箭头，
# 写法本身就像箭头。不写 arrowprops，就只有字，没有箭头。
# %% [5]
fig, ax = plt.subplots()
ax.plot(month, sales, marker="o")
ax.annotate("8 月停业装修", xy=(8, 21),
            xytext=(3, 25),
            arrowprops={"arrowstyle": "->"})
ax.set_xticks(month)
plt.show()

# 箭头的样子，还有几种："-"，只有线，没有头；"-|>"，实心的头；"<->"，两头都有，
# 用来标一段距离；"fancy"，胖胖的大箭头。
# %% [6]
styles = ["-", "->", "-|>", "<->", "fancy"]
fig, ax = plt.subplots()
for i, s in enumerate(styles):
    ax.annotate("", xy=(0.9, i), xytext=(0.4, i),
                arrowprops={"arrowstyle": s,
                            "mutation_scale": 25})
    ax.text(0.05, i, s, va="center", fontsize=18)
ax.set_ylim(-0.5, 4.5)
ax.axis("off")
plt.show()

# 箭头要绕开数据，可以画成弯的：connectionstyle，连接的样子，写
# "arc3,rad=0.3"：arc 是弧，rad 越大弯得越厉害，正负决定往哪边弯。
# %% [7]
fig, ax = plt.subplots()
ax.plot(month, sales, marker="o")
ax.annotate("8 月停业装修", xy=(8, 21),
            xytext=(3, 25),
            arrowprops={
                "arrowstyle": "->",
                "connectionstyle": "arc3,rad=0.3"})
ax.set_xticks(month)
plt.show()

# 离点固定几磅
# 再让电脑自己找到最低点：np.argmin，给出最小的数在第几个。这样，换了数据，
# 箭头还是指着最低点，字还是在它旁边。
# %% [8]
i = np.argmin(sales)
print(i, month[i], sales[i])
fig, ax = plt.subplots()
ax.plot(month, sales, marker="o")
ax.annotate(f"最低：{sales[i]} 万",
            xy=(month[i], sales[i]),
            xytext=(-120, 20),
            textcoords="offset points",
            arrowprops={"arrowstyle": "->"})
ax.set_xticks(month)
plt.show()

# 给每个点标数，也用这一招：每个点往上 8 磅，水平居中，不要箭头。数再大再小，字和点的距离，
# 永远一样。
# %% [9]
fig, ax = plt.subplots()
ax.plot(month, sales, marker="o")
for x, y in zip(month, sales):
    ax.annotate(y, xy=(x, y), xytext=(0, 8),
                textcoords="offset points",
                ha="center")
ax.margins(y=0.15)
plt.show()

# 数学公式
# 写在图上看看。注意，字符串前面有一个字母 r。
# %% [10]
fs = [r"$y = x^2$",
      r"$S = \pi r^2$",
      r"$c = \sqrt{a^2 + b^2}$",
      r"$\bar{x} = \frac{1}{n}\sum_{i=1}^{n} x_i$"]
fig, ax = plt.subplots()
for i, s in enumerate(fs):
    ax.text(0.5, 0.9 - 0.25 * i, s,
            ha="center", fontsize=26)
ax.axis("off")
plt.show()

# 公式和普通的字，可以写在一起：美元符号外面，是普通的字，可以有中文；里面，是公式，不能有中文。
# 比如，把它用在标题和图例里。
# %% [11]
x = np.linspace(-3, 3, 100)
fig, ax = plt.subplots()
ax.plot(x, x**2, label=r"$y = x^2$")
ax.plot(x, x**2 / 2,
        label=r"$y = \frac{1}{2}x^2$")
ax.set_title(r"抛物线 $y = ax^2$")
ax.legend(fontsize=18)
plt.show()

# 合在一起
# 一共四样：灰色的虚线，是“如果没有停业”，连着 7 月和 9 月；两头的箭头，标出差距；
# 带底框的字，写原因；标题，写结论。
# %% [12]
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(month, sales, marker="o", linewidth=3)
ax.plot([7, 9], [52, 49], color="gray",
        linestyle="--")
ax.annotate("", xy=(8, 21), xytext=(8, 50.5),
            arrowprops={"arrowstyle": "<->",
                        "color": "tab:red"})
ax.text(8.2, 36, "约 30 万", color="tab:red")
ax.annotate("停业装修", xy=(8, 21),
            xytext=(-130, 10),
            textcoords="offset points",
            bbox={"boxstyle": "round",
                  "facecolor": "lightyellow"},
            arrowprops={"arrowstyle": "->"})
ax.set_title("8 月停业，少卖了约 30 万", loc="left")
ax.set(xlabel="月份", ylabel="销售额（万元）",
       xticks=month)
plt.show()

# 常见的坑
# 坑一：公式忘了写 r。\frac 的开头 \f，在普通字符串里是换页符，
# 公式就成了一串看不懂的东西，直接报错。
# %% [13]
fig, ax = plt.subplots()
ax.set_title("$\frac{1}{2}$")
# fig.savefig("half.png")

# 练一练
# 看答案。x 取 201 个点，正好能取到 1。找到最低点是第几个，再用它取出横坐标和纵坐标。
# %% [14]
x = np.linspace(-1, 3, 201)
y = x**2 - 2 * x
i = np.argmin(y)
fig, ax = plt.subplots()
ax.plot(x, y)
ax.annotate(f"最低点 ({x[i]:.1f}, {y[i]:.1f})",
            xy=(x[i], y[i]), xytext=(0, 80),
            textcoords="offset points",
            ha="center",
            arrowprops={"arrowstyle": "->"})
ax.set_title(r"$y = x^2 - 2x$")
plt.show()
