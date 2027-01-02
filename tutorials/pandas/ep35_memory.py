# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 35 集：打开表格看里面：内存怎么存

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 35 集：打开表格看里面：内存怎么存
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 按类型分块
# 先建一张小表，三种类型：姓名是文字，语文和数学是整数，身高是小数。
# %% [1]
import numpy as np
import pandas as pd
df = pd.DataFrame({
    "姓名": ["小明", "小红", "小刚"],
    "语文": [88, 92, 75],
    "数学": [92, 85, 58],
    "身高": [1.70, 1.62, 1.75],
})
df

# 可以亲眼看一看。_mgr，是表格内部的管家，manager 的缩写。blocks，
# 就是它管的那几块；shape，是形状。
# %% [2]
for b in df._mgr.blocks:
    print(b.dtype, b.shape)

# 共用一份数据
# 取出语文这一列，数据要不要再抄一份？用 np.shares_memory 检查，shares
# 是“共用”，memory 是“内存”。结果是 True：取出来的，和原来的，是同一份，
# 一个数都没有抄。
# %% [3]
s = df["语文"]
print(np.shares_memory(s.to_numpy(), df["语文"].to_numpy()))

# 别的操作呢？改列名、重置标签，这样的操作，都没有动数据本身，所以新表和旧表，也共用同一份。
# %% [4]
new = df.rename(columns={"语文": "Chinese"})
a = new["Chinese"].to_numpy()
print(np.shares_memory(a, df["语文"].to_numpy()))

# 什么时候会真的抄一份？一种，是筛选、排序这样的操作，行要重新挑、重新排，只好另外摆一份；另一种，
# 是明确说要抄，比如 copy()。两个结果，都是 False。
# %% [5]
f = df[df["语文"] > 80]
c = df.copy()
print(np.shares_memory(f["语文"].to_numpy(), df["语文"].to_numpy()))
print(np.shares_memory(c["语文"].to_numpy(), df["语文"].to_numpy()))

# 写时复制是怎么做到的
# 用代码验证。改之前，共用，True；改之后，分开了，False；原来的表，还是 88。
# %% [6]
s = df["语文"]
print(np.shares_memory(s.to_numpy(), df["语文"].to_numpy()))
s.iloc[0] = 0
print(np.shares_memory(s.to_numpy(), df["语文"].to_numpy()))
print(s.tolist(), df["语文"].tolist())

# 复制的时候，也很节省，只抄要改的那一块，别的块，继续共用。这里改了身高，身高抄了一份；语文，
# 还是共用的。
# %% [7]
t = df.reset_index(drop=True)
t.loc[0, "身高"] = 1.80
print(np.shares_memory(t["身高"].to_numpy(), df["身高"].to_numpy()))
print(np.shares_memory(t["语文"].to_numpy(), df["语文"].to_numpy()))

# 两种存法：NumPy 与 PyArrow
# 代码对比一下。默认，变成了 float64；类型写成 int64[pyarrow]，
# 缺失值显示成 <NA>，类型还是整数。
# %% [8]
print(pd.Series([1, None, 3]))
print(pd.Series([1, None, 3], dtype="int64[pyarrow]"))

# 这一类的类型，统称 pd.ArrowDtype。想整张表都换过去，读文件的时候，写上
# dtype_backend="pyarrow"；backend，是后台的意思。
# %% [9]
df.to_csv("身高.csv", index=False)
pd.read_csv("身高.csv", dtype_backend="pyarrow").dtypes

# 常见的坑
# 坑一，从数字列里，用 to_numpy() 拿到的数组，是只读的。因为它和表格，共用一份数据，
# 不让你改，是怕把表格也改了。要改，就写上 copy=True，抄一份自己的。
# %% [10]
a = df["语文"].to_numpy()
# a[0] = 0

# %% [11]
a = df["语文"].to_numpy(copy=True)
a[0] = 0
print(a.tolist(), df["语文"].tolist())

# 坑二，整张表一起转。数组，只能有一种类型，整数和小数放一起，全变成小数；再加上文字，就成了
# object，又慢，又大。所以，先选出需要的几列，再转；也可以用 dtype，说明要什么类型。
# %% [12]
print(df[["语文", "身高"]].to_numpy().dtype)
print(df.to_numpy().dtype)
print(df[["语文", "数学"]].to_numpy(dtype="float32").dtype)

# 坑三，在循环里，一列一列地加。每加一列，就多一个小块。加了 30 列，就有 31 块，越来越碎，
# 越来越慢；超过一百块，pandas 还会给出警告。
# %% [13]
d = pd.DataFrame({"a": range(3)})
for i in range(30):
    d[f"c{i}"] = i
print(len(d._mgr.blocks))

# 更好的办法，是先把所有的列，放进一个字典，最后，一次做成表，只有一块。
# %% [14]
cols = {"a": range(3)}
for i in range(30):
    cols[f"c{i}"] = [i] * 3
print(len(pd.DataFrame(cols)._mgr.blocks))

# 练一练
# 第一题，两块，两列整数，虽然中间隔着一列，还是合在一起。
# %% [15]
e = pd.DataFrame({"x": [1, 2], "y": [0.5, 1.5], "z": [3, 4]})
print(len(e._mgr.blocks))

# 第二题，共用。这两列，本来就挨在同一块里，直接圈出来就行，不用抄；如果东挑一列，西挑一列，
# 就可能要抄了。第三题，不共用，加 1，算出了新的数，当然要放在新的地方。
# %% [16]
two = df[["语文", "数学"]]
print(np.shares_memory(two["语文"].to_numpy(), df["语文"].to_numpy()))
plus = df["数学"] + 1
print(np.shares_memory(plus.to_numpy(), df["数学"].to_numpy()))
