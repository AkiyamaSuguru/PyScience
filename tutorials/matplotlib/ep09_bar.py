# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 9 集：柱状图：比大小

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 9 集：柱状图：比大小
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 一组柱子
# 开头这几行，照旧。数据是四种水果一个月的销量，单位是公斤。np.array 里，也可以放文字；
# 后面要给它们排序，用数组方便。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# %% [2]
fruit = np.array(["苹果", "香蕉", "橙子", "葡萄"])
sales = np.array([320, 450, 280, 390])

# 画柱状图，用 ax.bar，bar 就是长条。先给名字，再给高度。名字会自动写在横轴上，
# 一个名字，一根柱子。
# %% [3]
fig, ax = plt.subplots()
ax.bar(fruit, sales)
ax.set_ylabel("销量（公斤）")
plt.show()

# 排序、上色、标数
# 刚才的柱子，高高低低，不好比。没有特别的次序时，按大小排好，一眼就看出名次。第 7 集用过
# np.argsort，给出从小到大的次序；后面加 [::-1]，是把次序倒过来，就成了从大到小。
# %% [4]
order = np.argsort(sales)[::-1]
print(order)
fruit = fruit[order]
sales = sales[order]
print(fruit, sales)

# 再画一次，这回多做两件事。第一件，上色：color 可以给一个列表，一根柱子一个颜色。
# 想突出第一名，就让它鲜明，其余用浅灰。第二件，在柱子上标数。
# %% [5]
colors = ["tab:orange", "lightgray",
          "lightgray", "lightgray"]
fig, ax = plt.subplots()
bars = ax.bar(fruit, sales, color=colors)
ax.bar_label(bars, padding=3)
ax.margins(y=0.1)
plt.show()

# 横过来画
# 名字很长的时候，竖着的柱子，下面的字会挤在一起。比如五个部门的名字，每个都有八个字。这时候，
# 把图横过来：ax.barh，h 是 horizontal，水平的。
# %% [6]
dept = ["产品设计与研发部", "市场推广与品牌部",
        "客户服务与售后部", "人力资源与行政部",
        "财务与法律事务部"]
staff = [86, 54, 47, 21, 15]

# 参数的次序一样：先名字，再长度。名字写在左边，有多长都放得下。
# %% [7]
fig, ax = plt.subplots(layout="constrained")
bars = ax.barh(dept, staff)
ax.bar_label(bars, padding=3)
ax.invert_yaxis()
ax.margins(x=0.1)
ax.set_xlabel("人数")
plt.show()

# 分组
# 现在有三个季度，每个季度，四种水果各卖了多少。想把它们放在一起比，就要“分组”：
# 同一种水果的三根柱子，挨在一起。
# %% [8]
q = {"一季度": [320, 450, 280, 390],
     "二季度": [350, 420, 310, 360],
     "三季度": [300, 480, 330, 410]}
kinds = ["苹果", "香蕉", "橙子", "葡萄"]

# Matplotlib 3.11 加了一个新方法，ax.grouped_bar，grouped
# 是分好组的。把字典交给它，tick_labels 是每一组下面写的字。颜色、位置、宽度，
# 它全都算好了；字典里的名字，就是图例里的名字。
# %% [9]
fig, ax = plt.subplots()
ax.grouped_bar(q, tick_labels=kinds)
ax.set_ylabel("销量（公斤）")
ax.margins(y=0.25)
ax.legend(ncols=3)
plt.show()

# 网上的代码，多半是旧的写法：自己算位置。道理也不难。每组的中心在 0、1、2、3，三根柱子，
# 每根宽 0.25：第一根，往左挪 0.25；第二根，不动；第三根，往右挪 0.25。
# %% [10]
x = np.arange(4)
w = 0.25
fig, ax = plt.subplots()
ax.bar(x - w, q["一季度"], width=w, label="一季度")
ax.bar(x, q["二季度"], width=w, label="二季度")
ax.bar(x + w, q["三季度"], width=w, label="三季度")
ax.set_xticks(x, kinds)
ax.margins(y=0.25)
ax.legend(ncols=3)
plt.show()

# 堆叠
# base，是已经堆到的高度，一开始，四种水果都是 0，np.zeros(4)，就是四个 0。
# 每画一段，就把这一段的高度加进去，下一段就从新的高度开始。
# %% [11]
base = np.zeros(4)
fig, ax = plt.subplots()
for name, v in q.items():
    b = ax.bar(kinds, v, bottom=base,
               label=name)
    ax.bar_label(b, label_type="center")
    base = base + v
ax.margins(y=0.25)
ax.legend(ncols=3)
plt.show()

# 如果图要打印成黑白，颜色就分不清了。可以加花纹，参数是 hatch，就是用线条填充："//"
# 是斜线，".." 是点，"xx" 是交叉。
# %% [12]
fig, ax = plt.subplots()
ax.bar(["一季度", "二季度", "三季度"],
       [1440, 1440, 1520],
       color="white", edgecolor="black",
       hatch=["//", "..", "xx"])
plt.show()

# 从 0 开始
# 最后讲那个会骗人的地方。两家店的满意度，一家 96 分，一家 98 分，差 2 分。同样的数，
# 画两张图。
# %% [13]
shops = ["甲店", "乙店"]
rate = [96, 98]
fig, axes = plt.subplots(1, 2, figsize=(9, 4),
                         layout="constrained")
axes[0].bar(shops, rate)
axes[1].bar(shops, rate)
axes[1].set_ylim(95.5, 98.2)
axes[0].set_title("从 0 开始")
axes[1].set_title("从 95.5 开始")
plt.show()

# 常见的坑
# 坑一：想画两组，直接写了两次 ax.bar。位置一样，后画的盖住先画的。先画的要是矮，
# 就全被盖住了；要是高，也只露出上面一截。要么分组，要么堆叠，先想好要比什么。
# %% [14]
fig, ax = plt.subplots()
ax.bar(kinds, q["一季度"])
ax.bar(kinds, q["二季度"])
plt.show()

# 练一练
# 第一步，算总数。np.sum 是求和，把字典里的三组数变成一张三行四列的表，axis=0，
# 是把几行合成一行，也就是上下相加，得到四个总数。
# %% [15]
total = np.sum(list(q.values()), axis=0)
order = np.argsort(total)[::-1]
print(total, order)

# 第二步，排序、上色、画图。颜色列表：第一个是橙色，后面三个浅灰，["lightgray"] *
# 3，就是重复三遍。别忘了 invert_yaxis，让第一名在最上面。
# %% [16]
names = np.array(kinds)[order]
colors = ["tab:orange"] + ["lightgray"] * 3
fig, ax = plt.subplots()
bars = ax.barh(names, total[order],
               color=colors)
ax.bar_label(bars, fmt="{:.0f} 公斤",
             padding=3)
ax.invert_yaxis()
ax.margins(x=0.25)
plt.show()
