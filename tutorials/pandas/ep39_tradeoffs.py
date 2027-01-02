# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 39 集：回望设计哲学（上）：四个想法的好处和代价

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 39 集：回望设计哲学（上）：
# 四个想法的好处和代价
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 想法一：数据带着标签走
# 代价，是标签必须写对，一个字符都不能差。看一个例子：水果店的单价，和卖出的数量。仔细看，
# 数量里的“牛奶”，后面多了一个空格。
# %% [1]
import numpy as np
import pandas as pd
price = pd.Series({"苹果": 6, "牛奶": 12, "面包": 8})
count = pd.Series({"面包": 5, "苹果": 10, "牛奶 ": 3})
price * count

# 怎么提前发现？用两边标签的差别：symmetric_difference，对称差，意思是，
# 只在其中一边出现的标签。结果是空的，就说明，两边完全对得上；现在，冒出了两个牛奶，马上就知道，
# 问题在哪里。
# %% [2]
price.index.symmetric_difference(count.index).tolist()

# 修好它：第 15 集的 str.strip()，去掉两头的空格，标签也能用。
# %% [3]
fixed = count.copy()
fixed.index = fixed.index.str.strip()
price * fixed

# 想法二：先对齐，再计算
# 代价，是对不上的时候，它不报错，而是悄悄留一个空，NaN。更危险的，是下一步：求和，
# 默认跳过空的。总额，100，看起来很正常，其实，少算了牛奶的 36 块。
# %% [4]
print((price * count).sum())
print((price * fixed).sum())

# 所以，我们要养成习惯：求和以前，先数一数，有几个空的。这里是 2，就应该停下来，查一查。
# %% [5]
(price * count).isna().sum()

# 对齐，还会在意想不到的地方，发生。成绩表，标签是名字。给每个人加分，5 分，5 分，写成一个
# Series。加进去，整列都是空的！
# %% [6]
df = pd.DataFrame({"语文": [88, 92], "数学": [95, 78]},
                  index=["小明", "小红"])
bonus = pd.Series([5, 5])
df.assign(加分=bonus)

# 原因是，bonus 的标签，是 0 和 1，表的标签，是小明和小红，一个都对不上。如果你确定，
# 顺序是对的，不需要对齐，就用 .to_numpy()，只留下数，去掉标签。或者，直接写一个列表。
# %% [7]
df.assign(加分=bonus.to_numpy())

# 想法三：一列一种类型，整列一起算
# 看，1，2，加一个带引号的 3。类型，变成了 object，第 6 集讲过，意思是，
# 什么都可以装。再求和，报错：整数和文字，不能相加。
# %% [8]
mixed = pd.Series([1, 2, "3"])
print(mixed.dtype)
# mixed.sum()

# 就算不报错，也会变慢。np.arange(1_000_000)，造出从 0 开始的一百万个整数，
# 一列是整数类型，一列是 object。
# %% [9]
x = pd.Series(np.arange(1_000_000))
y = x.astype(object)
# %timeit x.sum()  # 笔记本专用命令，在 Jupyter 里运行
# %timeit y.sum()  # 笔记本专用命令，在 Jupyter 里运行

# 第三个代价：整列快，单独取一格，却很慢。一千行一千列的数，取正中间的一个。
# %% [10]
grid = pd.DataFrame(np.random.default_rng(0).random((1000, 1000)))
a = grid.to_numpy()
# %timeit grid.iloc[500, 500]  # 笔记本专用命令，在 Jupyter 里运行
# %timeit a[500, 500]  # 笔记本专用命令，在 Jupyter 里运行

# 想法四：每一步得到一张新表
# 代价，最容易忘的，就是存下来。做了一通，不写等号，结果就丢了。
# %% [11]
df.sort_values("数学")
df

# 第二个代价，是隔了一层去改，不生效。第 10 集讲过，两个方括号连着写，改的是中间那张新表。
# 现在，pandas 会提醒一句，可是，原来的表，不会变。要改，就用一个 loc，一步到位。
# %% [12]
df.loc["小明", "数学"] = 100
df

# 什么时候不该用 pandas
# 估一估，也很简单：一个整数，或者小数，占 8 个字节。五百万行，两列，就是八千万字节，80 兆。
# %% [13]
big = pd.DataFrame({"a": np.arange(5_000_000),
                    "b": np.arange(5_000_000)})
print(big.memory_usage().sum() / 1e6, "MB")

# 练一练
# 第一题：先看对称差，咖啡和面包，只在一边出现。这里，没有记录，就是没有卖，所以，可以当作 0。
# 用第 17 集的 add，写上 fill_value=0。
# %% [14]
jan = pd.Series({"苹果": 30, "牛奶": 20, "面包": 10})
feb = pd.Series({"牛奶": 25, "苹果": 28, "咖啡": 12})
print(jan.index.symmetric_difference(feb.index).tolist())
jan.add(feb, fill_value=0)
