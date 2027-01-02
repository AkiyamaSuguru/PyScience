# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 34 集：让代码更快、更省内存

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 34 集：让代码更快、更省内存
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 先会量：时间和内存
# 要比快慢，数据得多一点。这里用 numpy 的随机数，造二十万笔订单。第 20 集用过它：
# default_rng(0)，0 是种子，种子一样，每次造出来的数都一样；choice，
# 是从列表里随便挑；integers，是随便取整数，从 1 到 9，和从 5 到 49。
# %% [1]
import numpy as np
import pandas as pd
rng = np.random.default_rng(0)
n = 200_000
df = pd.DataFrame({
    "城市": rng.choice(["北京", "上海", "广州", "深圳"], n),
    "数量": rng.integers(1, 10, n),
    "单价": rng.integers(5, 50, n).astype("float64"),
})
df.head(3)

# 量时间，用 %timeit，写在一行代码的前面，这是笔记本的功能。它会把这行代码，重复跑很多遍，
# 再告诉你，平均一遍用多久。每台电脑的结果都不同，所以后面，只看倍数。
# %% [2]
# %timeit df["数量"] * df["单价"]  # 笔记本专用命令，在 Jupyter 里运行

# 量内存，用 memory_usage，deep=True，是连文字本身，也算进去。单位是字节，
# B；一百万字节，大约 1 兆，MB。
# %% [3]
df.memory_usage(deep=True)

# 几种写法比速度
# 同一件事，数量乘单价，用几种写法各写一遍。为了不让大家等太久，只取前五千行。第一种，
# 最直白的循环，iterrows，一行一行地拿出来。
# %% [4]
small = df.head(5000)

def by_iterrows(t):
    out = []
    for i, row in t.iterrows():
        out.append(row["数量"] * row["单价"])
    return out

# %timeit by_iterrows(small)  # 笔记本专用命令，在 Jupyter 里运行

# 第二种，也是循环，itertuples，每一行，做成一个简单的元组，用点，取出每一列。它轻得多，
# 所以快了十几倍。
# %% [5]
def by_itertuples(t):
    out = []
    for row in t.itertuples():
        out.append(row.数量 * row.单价)
    return out

# %timeit by_itertuples(small)  # 笔记本专用命令，在 Jupyter 里运行

# 第三种，apply，按行走，axis=1。看起来没有循环，其实，里面还是一行一行地做，所以也慢。
# %% [6]
# %timeit small.apply(lambda r: r["数量"] * r["单价"], axis=1)  # 笔记本专用命令，在 Jupyter 里运行

# 第四种，整列相乘。只有几十微秒。一毫秒，等于一千微秒。
# %% [7]
# %timeit small["数量"] * small["单价"]  # 笔记本专用命令，在 Jupyter 里运行

# 还有一个写法，叫 eval，把算式写成一段文字。列很多、算式很长的时候，读起来更清楚。
# 想让它更快，还要另外装一个叫 numexpr 的库，而且只对特别大的表有用；平时，
# 把它当成一种更好读的写法，就行了。
# %% [8]
df.eval("数量 * 单价").head(3)

# 给表格瘦身
# 内存也能省。思路很简单：给每一列，换一个够用的、最小的类型。城市，只有四种，来回重复，改成类别，
# 第 16 集讲过，只存编号。数量，最大才 9，不用 64 位的大整数，8 位就够了。单价，改成
# 32 位的小数。
# %% [9]
t = pd.DataFrame({
    "城市": df["城市"].astype("category"),
    "数量": pd.to_numeric(df["数量"], downcast="integer"),
    "单价": df["单价"].astype("float32"),
})
print(t.dtypes)

# 看看省了多少。原来 6 兆，现在 1.2 兆，只有五分之一。
# %% [10]
a = df.memory_usage(deep=True).sum() / 1e6
b = t.memory_usage(deep=True).sum() / 1e6
print(round(a, 2), round(b, 2))

# 大文件：只读需要的，分块读
# 读文件的时候，就可以省。先把二十万行，存成 CSV，当作一个大文件。再读回来，写三件事：
# usecols，只读哪几列；dtype，读的时候，就用什么类型。
# %% [11]
df.to_csv("订单.csv", index=False)
r = pd.read_csv("订单.csv",
                usecols=["城市", "数量"],
                dtype={"城市": "category", "数量": "int8"})
print(round(r.memory_usage(deep=True).sum() / 1e6, 2))

# 如果文件实在太大，一次装不下呢？用 chunksize，一块一块地读，chunk 是“一大块”。
# 每次拿到五万行，算完这一块，把结果加起来，这一块就可以扔掉了。
# %% [12]
total = 0
for part in pd.read_csv("订单.csv", chunksize=50_000):
    total += (part["数量"] * part["单价"]).sum()
print(total)
print((df["数量"] * df["单价"]).sum())

# 另外，读 CSV 的时候，写上 engine="pyarrow"，就换成 PyArrow 来读，
# 它会用电脑的好几个核心，一起读。这一次，两种差得不多，能快多少，要看文件有多大，电脑有几个核心。
# 所以，还是那句话：量一量，再决定。
# %% [13]
# %timeit -r 3 pd.read_csv("订单.csv")  # 笔记本专用命令，在 Jupyter 里运行
# %timeit -r 3 pd.read_csv("订单.csv", engine="pyarrow")  # 笔记本专用命令，在 Jupyter 里运行

# 常见的坑
# 坑一，小的类型，会溢出。两个 100，都是 int8，相加应该是 200，结果是负 56。因为
# int8 最大只到 127，超过了，就绕回到负数那一头，而且，不报错。所以，
# 只在存放的时候用小类型，要相加、相乘之前，先换回大的。
# %% [14]
x = pd.Series([100, 100], dtype="int8")
print((x + x).tolist())
print((x.astype("int64") + x).tolist())

# 坑二，float32，精度变低了，只有大约七位有效数字。算钱，别用它。
# %% [15]
y = pd.Series([1234567.89])
print(y.astype("float32").astype("float64").tolist())

# 练一练
# 第一题，用第 9 集讲过的 where：满足条件的留下，不满足的，换成后面的。这里，不超过
# 30 的留下，其余的，乘 0.9。
# %% [16]
p = df["单价"]
p.where(p <= 30, p * 0.9).head(3)

# 第二题，int8，最大 127，放得下。第三题，每一块，数出北京有几行，再加起来，和一次数完的，
# 一样。
# %% [17]
k = 0
for part in pd.read_csv("订单.csv", chunksize=50_000):
    k += (part["城市"] == "北京").sum()
print(k, (df["城市"] == "北京").sum())
