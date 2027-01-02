# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 11 集：读写 CSV 文件

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 11 集：读写 CSV 文件
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# CSV 到底是什么
# CSV，是 comma separated values，用逗号隔开的值。
# 它就是一个纯文字的文件，用记事本就能打开：一行文字，是表的一行；逗号，把各列隔开；第一行，
# 通常是列名。
# 文件 `scores.csv`：
# ```text
# 学号,姓名,数学,英语
# 1,小明,92,79
# 2,小红,85,90
# 3,小刚,58,66
# ```
# 为了能跟着做，我们自己写出这个文件。Path 是 Python 自带的工具，用来表示文件的位置；
# write_text，把一段文字写进文件，encoding="utf-8"
# 说明文字用什么方式存，最后会讲。
# %% [1]
import pandas as pd
from pathlib import Path

text = """学号,姓名,数学,英语
1,小明,92,79
2,小红,85,90
3,小刚,58,66
"""
Path("scores.csv").write_text(text, encoding="utf-8")

# 读进来，只要一行：pd.read_csv，括号里写文件名。第一行自动成了列名，
# 数字也自动认成了数字。
# %% [2]
pd.read_csv("scores.csv")

# 一个参数一个参数地读对
# 真实的文件，往往没有这么规矩。看这一个：第一行是说明文字，不是列名；各列之间，用的是分号，
# 不是逗号；学号前面有 0；小刚的英语，写着“缺考”；小丽的数学，空着。
# 文件 `raw.csv`：
# ```text
# 期中成绩导出
# 学号;姓名;数学;英语;考试日期
# 001;小明;92;79;2026-04-20
# 002;小红;85;90;2026-04-20
# 003;小刚;58;缺考;2026-04-21
# 004;小丽;;88;2026-04-21
# ```
# 同样的办法，把它写出来。
# %% [3]
raw = """期中成绩导出
学号;姓名;数学;英语;考试日期
001;小明;92;79;2026-04-20
002;小红;85;90;2026-04-20
003;小刚;58;缺考;2026-04-21
004;小丽;;88;2026-04-21
"""
Path("raw.csv").write_text(raw, encoding="utf-8")

# 直接读，所有的内容，都挤在一列里。因为 pandas 在找逗号，一个也没找到。
# %% [4]
pd.read_csv("raw.csv")

# 第一步，sep=";"。sep 是 separator，分隔符，告诉它用分号隔开。第二步，
# skiprows=1，跳过开头的一行，这样第一行就是列名了。
# %% [5]
pd.read_csv("raw.csv", sep=";", skiprows=1)

# 样子对了，还要看类型，这是第 6 集的教训。学号成了整数，001 变成了 1；
# 英语因为有“缺考”两个字，整列都是文字；考试日期，也只是文字。
# %% [6]
pd.read_csv("raw.csv", sep=";", skiprows=1).dtypes

# 第三步，na_values=["缺考"]。告诉它，看到“缺考”，就当作缺失。空着的格子，
# 本来就会当作缺失，不用写。NA、null、None 这些常见的写法，也会自动认出来。
# %% [7]
pd.read_csv("raw.csv", sep=";", skiprows=1,
            na_values=["缺考"])

# 第四步，dtype={"学号": "str"}，指定学号这一列当文字读，0 就保住了。第五步，
# parse_dates=["考试日期"]，parse 是“解析”，把这一列读成日期。
# %% [8]
df = pd.read_csv("raw.csv", sep=";", skiprows=1,
                 na_values=["缺考"],
                 dtype={"学号": "str"},
                 parse_dates=["考试日期"])
df

# 再看类型，全都对了。这五个参数，能解决大部分文件的问题。
# %% [9]
df.dtypes

# 只读几列；没有表头
# 文件很大的时候，不必全读。usecols，只读哪几列；nrows，只读前几行，先看看样子，
# 很省时间。
# %% [10]
pd.read_csv("raw.csv", sep=";", skiprows=1,
            usecols=["姓名", "数学"], nrows=2)

# index_col，把某一列直接当行标签，等于读完以后，再做一次 set_index。
# %% [11]
pd.read_csv("scores.csv", index_col="姓名")

# 有的文件没有列名，第一行就是数据。直接读，小明会被当成列名，少了一个人。写上
# header=None，说明没有表头，再用 names 给出列名。
# %% [12]
Path("nohead.csv").write_text("小明,92\n小红,85\n", encoding="utf-8")
pd.read_csv("nohead.csv")

# %% [13]
pd.read_csv("nohead.csv", header=None,
            names=["姓名", "数学"])

# 写回文件
# 整理好的表，用 to_csv 写成文件。写完以后，用 read_text，把文件里的字，
# 原样读出来，看一看。
# %% [14]
df.to_csv("clean.csv")
print(Path("clean.csv").read_text(encoding="utf-8"))

# 最左边，多了一列 0、1、2、3，这是行标签，默认也会写进去。再读回来，就会多出一列，名字叫
# Unnamed，没有名字。
# %% [15]
pd.read_csv("clean.csv").head(2)

# 行标签只是编号、没有意义的时候，写上 index=False，就不写它了。
# %% [16]
df.to_csv("clean.csv", index=False)
print(Path("clean.csv").read_text(encoding="utf-8"))

# 还有一点很重要：CSV 只有文字，不会记住类型。刚才辛苦弄好的学号和日期，再读一次，
# 又变回了整数和文字。所以每次读，都要重新写那几个参数。想连类型一起存，下一集讲别的格式。
# %% [17]
pd.read_csv("clean.csv").dtypes

# 常见的坑
# 坑一，中文乱码，或者报 UnicodeDecodeError。文字存进文件，要先变成数字，
# 这套对照规则，叫“编码”。现在通用的是 UTF-8，有些老软件存的中文，用的是 GBK。
# 两边规则不一样，就读不出来。
# %% [18]
Path("old.csv").write_text(text, encoding="gbk")
# pd.read_csv("old.csv")

# 知道是哪一种，写上 encoding="gbk"，就好了。
# %% [19]
pd.read_csv("old.csv", encoding="gbk")

# 坑二，某一行多了一个逗号，列数对不齐，报 ParserError。它会告诉你是第几行：第 3
# 行，本来该有 2 列，却看到 3 列。打开文件，改那一行就行。
# %% [20]
Path("bad.csv").write_text("a,b\n1,2\n3,4,5\n")
# pd.read_csv("bad.csv")

# 坑三，找不到文件，报 FileNotFoundError。多半是文件不在笔记本的文件夹里。用
# Path.cwd() 看看，现在的文件夹是哪一个。
# %% [21]
# pd.read_csv("没有.csv")

# 练一练
# 轮到你了。有这样一个文件，用竖线隔开，价格里的“暂无”表示没有。第一题：把它读对，
# 编号要保留前面的 0。第二题：只留有价格的行，写成不带行标签的 CSV。先暂停，自己写一写。
# %% [22]
text2 = """编号|商品|价格
007|苹果|5.5
008|牛奶|暂无
"""
Path("goods.csv").write_text(text2, encoding="utf-8")

# 第一题：三个参数，分隔符、缺失的写法、编号的类型。
# %% [23]
goods = pd.read_csv("goods.csv", sep="|", na_values=["暂无"],
                    dtype={"编号": "str"})
goods

# 第二题：notna() 挑出有价格的行，再写文件。
# %% [24]
goods[goods["价格"].notna()].to_csv("ok.csv", index=False)
print(Path("ok.csv").read_text(encoding="utf-8"))
