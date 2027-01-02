# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 10 集：为什么改了不生效：写时复制

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 10 集：为什么改了不生效：写时复制
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 重现：改了，却没变
# 先建一张小表，三个学生。
# %% [1]
import pandas as pd
df = pd.DataFrame({"语文": [88, 92, 75], "数学": [92, 85, 58]},
                  index=["小明", "小红", "小刚"])
df

# 很多人会这样改：先取出数学这一列，再取小刚，连着写两个方括号，然后等于 60。
# %% [2]
df["数学"]["小刚"] = 60

# 再看一眼表，小刚果然还是 58。
# %% [3]
df

# 正确的写法，只有一步：loc，行和列写在同一个方括号里。pandas 一次就知道要改谁，
# 直接改在原表上。
# %% [4]
df.loc["小刚", "数学"] = 60
df

# 规则：取出来的，当作副本
# 验证一下。取出数学这一列，起名叫 s，把小刚改成 0。s 变了，df 没有变。
# %% [5]
s = df["数学"]
s["小刚"] = 0
print(s["小刚"])
print(df.loc["小刚", "数学"])

# 反过来也一样，改了 df，先前取出来的 s 也不会跟着变。两边互不影响。
# %% [6]
df.loc["小明", "数学"] = 100
print(df.loc["小明", "数学"])
print(s["小明"])

# 筛选出来的表，同样如此。语文 80 分以上的，取出来叫 top，数学全改成 0；df 一点没动。
# %% [7]
top = df[df["语文"] > 80]
top["数学"] = 0
print(top)
print(df)

# 看内存：先共用，要改才复制
# 能不能亲眼看到？NumPy 有一个函数，叫 np.shares_memory，问两个数组，
# 是不是用着同一块内存。用第 3 集讲过的 to_numpy()，把里面的数组取出来问。
# %% [8]
import numpy as np
s = df["数学"]
np.shares_memory(s.to_numpy(), df["数学"].to_numpy())

# 现在改一下 s，再问一次，变成了 False。就在赋值的那一刻，pandas 先复制了一份，
# 再改。
# %% [9]
s["小刚"] = 0
np.shares_memory(s.to_numpy(), df["数学"].to_numpy())

# 所以第 2 集说的，assign 这样的方法，得到的是新表，并不会把整张表抄一遍，没有改的列，
# 都是和原表共用的。安全，而且不浪费。
# %% [10]
new = df.assign(英语=90)
np.shares_memory(new["数学"].to_numpy(), df["数学"].to_numpy())

# 也有当场就复制的：按条件筛选。挑出来的行，要重新摆成一张表，所以结果是 False，
# 已经抄了一份。不管共用还是抄过，规则都一样：取出来的，当作副本。
# %% [11]
top = df[df["数学"] > 80]
np.shares_memory(top["数学"].to_numpy(), df["数学"].to_numpy())

# 还有一个小地方：从数字列里，用 to_numpy() 拿到的数组，是只读的，直接改它，会报错。
# 因为它可能正被几张表共用。要改，先在后面加上 copy()。
# %% [12]
arr = df["数学"].to_numpy()
# arr[0] = 0

# 旧代码里常见的 df.values，是同样的意思，把整张表的数据取成数组。这张表的列，
# 类型都一样，所以它也是只读的；类型不一样的表，会另外抄成一份新的。
# %% [13]
v = df.values
print(v)
print(v.flags.writeable)

# 起名字、复制，和函数
# 有一种情况，不受这条规则保护：等号。b = df，没有取出任何东西，只是给同一张表，
# 又起了一个名字。所以改 b，就是改 df。
# %% [14]
b = df
b.loc["小红", "数学"] = 0
df.loc["小红", "数学"]

# 想要真正的另一张表，写 df.copy()。这次改 c，df 不受影响。
# %% [15]
c = df.copy()
c.loc["小红", "数学"] = 85
print(c.loc["小红", "数学"])
print(df.loc["小红", "数学"])

# 把表交给函数，也是这个道理。函数的参数 t，就是同一张表的另一个名字。函数里用等号加了一列，
# 外面的 df 也多了一列。
# %% [16]
def add_total(t):
    t["总分"] = t["语文"] + t["数学"]
    return t

result = add_total(df)
df

# 如果不希望函数改到外面的表，就在函数里用 assign，返回一张新表。调用的人，拿到的是结果，
# 自己的表原封不动。
# %% [17]
def add_mean(t):
    return t.assign(平均=t["总分"] / 2)

result = add_mean(df)
print(result.columns.tolist())
print(df.columns.tolist())

# 练一练
# 答案：第一段，不变，x 是取出来的；第二段，会变，y 是另一个名字；第三段，不变，head
# 得到的，也是取出来的。运行一遍，核对一下。
# %% [18]
t = df.copy()
x = t["语文"]
x["小明"] = 0
z = t.head(2)
z["语文"] = 0
print(t["语文"].tolist())
y = t
y["语文"] = 0
print(t["语文"].tolist())
