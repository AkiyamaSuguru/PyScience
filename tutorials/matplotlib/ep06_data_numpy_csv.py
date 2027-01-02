# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Matplotlib 系列 第 6 集：数据从哪里来：列表、NumPy 数组和 CSV 文件

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Matplotlib 3.11.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · Matplotlib 系列 第 6 集：数据从哪里来：列表、NumPy
# 数组和 CSV 文件
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Matplotlib
# 3.11.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# NumPy 数组
# 先运行开头这几行。从第二行往下，是上一集讲的字体和字号，最上面，多了一行：import
# numpy as np。
# %% [1]
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC",
    "Hiragino Sans GB", "Noto Sans CJK SC"]
plt.rcParams["font.family"] = ["sans-serif", "DejaVu Sans"]
plt.rcParams["font.size"] = 14

# np.array，把一个列表变成数组。打印出来，和列表很像，只是数和数之间没有逗号。
# %% [2]
temps = np.array([18, 21, 25, 24, 19, 16, 20])
print(temps)

# 那它和列表有什么不同？最大的不同，是计算。列表乘以 2，是把列表重复两遍；数组乘以 2，
# 是里面的每一个数，都乘以 2。
# %% [3]
print([18, 21] * 2)
print(np.array([18, 21]) * 2)

# 一个式子，整排一起算，不用写循环。比如把摄氏度换成华氏度，公式是：F 等于 C 乘以 9，除以
# 5，再加 32。C 是摄氏度，F 是华氏度。代码里，直接把 temps 写进公式，
# 七个数一次算完。
# %% [4]
print(temps * 9 / 5 + 32)

# 造一排数
# 数组不一定要从列表来，还可以直接造。第一个工具，np.arange：从几开始，到几为止，
# 每次加几。
# %% [5]
np.arange(0, 10, 2)

# 第二个工具，np.linspace，lin 是 linear，space 是隔开：均匀地隔开。
# 三个数的意思是：从 0 开始，到 10 结束，一共要 5 个数。间隔是多少，由它来算。
# %% [6]
np.linspace(0, 10, 5)

# 画一条光滑的曲线
# 先用 8 个点来画。x，从 0 到 2π，取 8 个数；np.sin(x)，把 8
# 个数一次全算好；再画成线，加上圆点。
# %% [7]
x = np.linspace(0, 2 * np.pi, 8)
y = np.sin(x)
fig, ax = plt.subplots()
ax.plot(x, y, marker="o")
ax.set_title("8 个点")
plt.show()

# 把 8 改成 200，再画。还是用直线连，可是每一段都很短，眼睛看上去，就是光滑的了。所以，
# 曲线光不光滑，要看点够不够多，一般几百个就够。
# %% [8]
x = np.linspace(0, 2 * np.pi, 200)
y = np.sin(x)
fig, ax = plt.subplots()
ax.plot(x, y)
ax.set_title("200 个点")
plt.show()

# 数组里有多少个数，可以问它的形状，shape。x.shape，得到括号里一个 200，意思是：
# 一排，200 个。后面多出来的逗号，是 Python 的规定：只有一个数的时候，要加逗号，
# 表示它是一组数。
# %% [9]
x.shape

# 数组也可以有行有列，像一张表。这里有两行，每行三个数，形状就是 2 和 3：先说行数，再说列数。
# 后面画图像、画等高线，用的就是这种数组。
# %% [10]
table = np.array([[1, 2, 3],
                  [4, 5, 6]])
table.shape

# 随机数
# 学画图，常常需要一批“像真的”数据。这时候，可以用随机数来造。第一行，
# np.random.default_rng(0)：random 是随机，rng 是
# random number generator，随机数发生器。
# %% [11]
rng = np.random.default_rng(0)
rng.integers(1, 7, size=10)

# 再造一批身高。很多东西的分布，都是中间多、两头少，比如身高。这样的分布，叫正态分布，英文是
# normal。三个数：平均值 170，标准差 6，一共 200 个。标准差，说的是数据有多分散：
# 大约三分之二的人，在平均值上下 6 厘米以内。
# %% [12]
heights = rng.normal(170, 6, 200)
print(heights[:5])

# 方括号冒号 5，看前 5 个。把 200 个身高画成点，看一看。
# linestyle="none"，line style 是线的样子，none 是没有：不连线，
# 只画点。
# %% [13]
fig, ax = plt.subplots()
ax.plot(heights, marker="o", linestyle="none")
ax.set_title("200 个随机身高")
ax.set_xlabel("第几个人")
ax.set_ylabel("身高（厘米）")
plt.show()

# 读 CSV 文件
# 我们当场写一个。第一行，%%writefile，是笔记本的命令：把这一格的内容，写进一个文件；
# 后面是文件名，weather.csv。
# %% [14]
from pathlib import Path

Path("weather.csv").write_text("""\
day,high,low
1,18,9
2,21,11
3,25,13
4,,12
5,19,10
6,16,8
7,20,9
""", encoding="utf-8")

# 现在读进来。np.genfromtxt，gen 是 generate，生成；from text，
# 从文本：从文本文件，生成一个数组。第一个参数，是文件名；delimiter，是分隔符，
# 这里是逗号；names=True，表示第一行是名字，不是数据。
# %% [15]
data = np.genfromtxt("weather.csv",
                     delimiter=",", names=True)
print(data["day"])
print(data["high"])

# 把最高、最低气温都画出来。label 是每条线的名字，ax.legend()，把名字列成图例，
# 第 3 集讲过。
# %% [16]
fig, ax = plt.subplots()
ax.plot(data["day"], data["high"],
        marker="o", label="最高")
ax.plot(data["day"], data["low"],
        marker="o", label="最低")
ax.set_xlabel("第几天")
ax.set_ylabel("气温（°C）")
ax.legend()
plt.show()

# 常见的坑
# 坑一：arange 配小数，个数可能和你想的不一样。从 1 到 1.3，每次加 0.1，照规则，
# 不含 1.3，应该是三个数；结果却有四个，1.3 也在里面。因为电脑里的小数有极小的误差。
# 有小数的时候，用 linspace，要几个，就给几个。
# %% [17]
np.arange(1, 1.3, 0.1)

# 坑二：文件找不到。报错最后一行写着 FileNotFoundError，没有找到文件。
# 先看文件名有没有拼错，这里就是少了一个字母 a；再看文件是不是和笔记本放在同一个文件夹。
# %% [18]
# np.genfromtxt("wether.csv", delimiter=",")

# 坑三：读的时候，忘了写 names=True。表头也被当成了数据，文字变不成数，第一行就全是
# nan；而且，也不能再用列的名字来取了。
# %% [19]
wrong = np.genfromtxt("weather.csv", delimiter=",")
print(wrong[:3])

# 练一练
# 第一题。linspace 的终点，写 4 * np.pi；画两次 plot，各写一个
# label。4π 是两圈，所以每条线都走了两个来回。
# %% [20]
x = np.linspace(0, 4 * np.pi, 400)
fig, ax = plt.subplots()
ax.plot(x, np.sin(x), label="sin")
ax.plot(x, np.cos(x), label="cos")
ax.legend()
plt.show()

# 第二题。两列直接相减，七天一次算完。第 4 天的最高气温是 nan，减出来还是 nan，
# 所以线在这里也断开了。
# %% [21]
diff = data["high"] - data["low"]
fig, ax = plt.subplots()
ax.plot(data["day"], diff, marker="o")
ax.set_title("每天的温差（°C）")
plt.show()
