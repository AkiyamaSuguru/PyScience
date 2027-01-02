# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 24 集：拼接：把表接起来

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 24 集：拼接：把表接起来
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 上下接
# 两个班，两张成绩表，列名一样，都是姓名和数学。
# %% [1]
import pandas as pd
a = pd.DataFrame({"姓名": ["小明", "小红"], "数学": [92, 85]})
b = pd.DataFrame({"姓名": ["小刚", "小丽"], "数学": [58, 78]})
print(a)
print(b)

# pd.concat，是 concatenate，连接的意思。把要接的表，放进一个列表里，交给它。
# b 的行，就接到了 a 的下面。
# %% [2]
pd.concat([a, b])

# 标签重复，会惹麻烦。取标签为 0 的行，一下子得到两个人。
# %% [3]
pd.concat([a, b]).loc[0]

# 如果行标签没有特别的意思，就加上 ignore_index=True，重新编号，0 到 3，
# 一般都要这样写。
# %% [4]
pd.concat([a, b], ignore_index=True)

# 记住来自哪里
# 办法一，keys=，给每张表起个名字，名字成了外面一层的行标签。
# %% [5]
ab = pd.concat([a, b], keys=["一班", "二班"])
ab

# 上次见过两层的标签，是第 22 集，取外面一层，就得到原来的那张表。
# %% [6]
ab.loc["二班"]

# 办法二，更常用：接之前，给每张表，加一列。用第 2 集的 assign，班级就成了普通的列，
# 以后筛选、分组，都方便。
# %% [7]
pd.concat([a.assign(班级="一班"), b.assign(班级="二班")],
          ignore_index=True)

# 列名不一致，会怎么样
# 三班的表，列的顺序不同，还多了一列英语。接起来看看。
# %% [8]
c = pd.DataFrame({"数学": [70], "姓名": ["小华"], "英语": [88]})
pd.concat([a, c], ignore_index=True)

# 这又是理念二：先按标签对齐。默认的规则，是所有出现过的列，都要，没有的填空。只想要大家都有的列，
# 写 join="inner"，inner 是“里面的”，取共同的部分。
# %% [9]
pd.concat([a, c], ignore_index=True, join="inner")

# 再看一种情况，列名写得不一样：一个叫“数学”，一个叫“数学成绩”。pandas
# 不知道它们是同一个意思，就成了两列，各有一半是空的。
# %% [10]
d = pd.DataFrame({"姓名": ["小华"], "数学成绩": [70]})
pd.concat([a, d], ignore_index=True)

# 接完，发现莫名其妙多了很多缺失值，多半就是列名没有统一。先用 rename 改成一样的，再接。
# %% [11]
pd.concat([a, d.rename(columns={"数学成绩": "数学"})],
          ignore_index=True)

# 左右接
# 同一批人，语文一张表，数学一张表，要并排放在一起，就是左右接，加上 axis=1。
# %% [12]
x = pd.DataFrame({"语文": [88, 92, 75]}, index=["小明", "小红", "小刚"])
y = pd.DataFrame({"数学": [85, 92, 70]}, index=["小红", "小明", "小华"])
pd.concat([x, y], axis=1)

# 把两个月的文件接起来
# 现在来做开头的事。先写出两个小文件，一月和二月，写法第 11 集讲过。
# %% [13]
from pathlib import Path
Path("1月.csv").write_text("商品,销量\n苹果,10\n牛奶,5\n", encoding="utf-8")
Path("2月.csv").write_text("商品,销量\n苹果,12\n牛奶,7\n", encoding="utf-8")
print(Path("1月.csv").read_text(encoding="utf-8"))

# 三步。第一步，准备一个空列表；第二步，循环，读一个文件，加上月份这一列，放进列表；第三步，
# 循环结束以后，一次接好。
# %% [14]
parts = []
for m in ["1月", "2月"]:
    t = pd.read_csv(f"{m}.csv")
    parts.append(t.assign(月份=m))

sale = pd.concat(parts, ignore_index=True)
sale

# 十二个月，只要把名单写长一点。如果文件很多，可以让 Path 自己去找，
# glob("*月.csv")，星号代表任意的字，找出所有符合的文件。方括号里写一个循环，
# 叫“列表推导”：把每个文件的名字，依次收进一个列表。
# %% [15]
files = sorted(Path(".").glob("*月.csv"))
print([p.name for p in files])

# 接好以后，上两集学的分组，马上就能用。每种商品，两个月一共卖了多少。
# %% [16]
sale.groupby("商品")["销量"].sum()

# 为什么要最后一次接
# 量一下时间，五百张小表。一边循环一边接，和最后一次接，差了很多倍，表越多，差得越多。
# %% [17]
def slow(tables):
    out = tables[0]
    for t in tables[1:]:
        out = pd.concat([out, t])
    return out

many = [pd.DataFrame({"n": [i]}) for i in range(500)]
# %timeit slow(many)  # 笔记本专用命令，在 Jupyter 里运行
# %timeit pd.concat(many)  # 笔记本专用命令，在 Jupyter 里运行

# 常见的坑
# 坑一，旧教程里的 df.append，早就去掉了，会报错，改用 pd.concat。
# %% [18]
# a.append(b)

# 坑二，接完以后，类型变了。一张表里，数学是数字，另一张，是文字“70”，接在一起，整列就成了
# object，没法计算。接之前，先检查每张表的类型。
# %% [19]
e = pd.DataFrame({"姓名": ["小华"], "数学": ["70"]})
pd.concat([a, e], ignore_index=True).dtypes

# 坑三，同一个文件，接了两遍。销量就翻倍了，还不容易发现。接完以后，数一数行数，
# 是不是等于各张表的行数，加起来。
# %% [20]
print(len(sale) == sum(len(t) for t in parts))

# 练一练
# 第一题：三张表，放进同一个列表，join 写 inner。
# %% [21]
pd.concat([a, b, c], join="inner", ignore_index=True)

# 第二题：一张的标签是姓名，另一张的标签是 0、1，一个也对不上，所以变成五行，各缺一半。
# 先给它们同样的标签，再接。
# %% [22]
pd.concat([x, a[["数学"]]], axis=1)
