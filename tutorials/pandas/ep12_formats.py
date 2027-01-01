# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 12 集：Excel、JSON、Parquet 与数据库

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 12 集：Excel、JSON、Parquet
# 与数据库
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 准备一张表
# 先准备一张表，特意放进四种内容：带 0 的学号，文字，整数，还有日期。看一下类型，
# 等会儿就拿它来对照。
# %% [1]
import pandas as pd
df = pd.DataFrame({
    "学号": ["001", "002", "003"],
    "姓名": ["小明", "小红", "小刚"],
    "数学": [92, 85, 58],
    "日期": pd.to_datetime(["2026-04-20", "2026-04-20", "2026-04-21"]),
})
df.dtypes

# Excel：给人看
# 写成 Excel，和 CSV 一样，也要 index=False，不然会多一列编号。它用的是第
# 1 集装好的 openpyxl。再读回来，看看类型。
# %% [2]
df.to_excel("scores.xlsx", index=False)
pd.read_excel("scores.xlsx").dtypes

# 日期还是日期，这一点比 CSV 好。可是学号，又变成了整数。文件里存的其实还是文字“001”，
# 是 pandas 读的时候，自作主张转成了数字。所以，照样要写 dtype。
# %% [3]
pd.read_excel("scores.xlsx", dtype={"学号": "str"})

# Excel 的一个文件里，能放好几张工作表。要写进同一个文件，就用
# pd.ExcelWriter。with 开头的这种写法，意思是：在这一段里打开文件，
# 做完自动关好。sheet_name，是工作表的名字。
# %% [4]
with pd.ExcelWriter("two.xlsx") as writer:
    df.to_excel(writer, sheet_name="期中", index=False)
    df.head(2).to_excel(writer, sheet_name="期末", index=False)

# 读的时候，也用 sheet_name 指定哪一张。不写，就读第一张。写 None，
# 就把所有的表一起读进来，得到一个字典，键是工作表的名字，值是一张一张的表。
# %% [5]
book = pd.read_excel("two.xlsx", sheet_name=None)
print(list(book))
book["期末"]

# JSON：程序之间传数据
# JSON 是一种文字格式，网页和程序之间传数据，常用它。它的样子，很像 Python
# 的字典和列表。这里只打印开头一段。写的时候，有几个参数要说明。
# %% [6]
from pathlib import Path
df.to_json("scores.json", orient="records", force_ascii=False,
           date_format="iso", indent=2)
print(Path("scores.json").read_text(encoding="utf-8")[:88])

# 读回来，学号又变成整数，日期也成了文字。JSON 本身，只认得数字、文字、真假和空，
# 没有日期这种类型。学号用 dtype 指定，日期读完以后，用 pd.to_datetime
# 转换。
# %% [7]
j = pd.read_json("scores.json", dtype={"学号": "str"})
j["日期"] = pd.to_datetime(j["日期"])
j.dtypes

# Parquet：类型不丢，又小又快
# Parquet，是专门给数据分析设计的格式。写和读，都只要一个文件名，什么参数也不用写。
# 四列的类型，一个都没有丢。
# %% [8]
df.to_parquet("scores.parquet")
pd.read_parquet("scores.parquet").dtypes

# 这样有两个好处。只要两列的时候，就真的只读两列，别的不用碰；同一列的数据很像，压缩起来更小。
# %% [9]
pd.read_parquet("scores.parquet", columns=["姓名", "数学"])

# 来比一比文件的大小。先造一张十万行的表：编号、城市、数值。星号是重复：两个城市，重复五万遍。
# %% [10]
big = pd.DataFrame({
    "编号": range(100_000),
    "城市": ["北京", "上海"] * 50_000,
    "数值": [1.5, 2.25] * 50_000,
})
big.to_csv("big.csv", index=False)
big.to_json("big.json", orient="records", force_ascii=False)
big.to_parquet("big.parquet")
for name in ["big.csv", "big.json", "big.parquet"]:
    print(name, Path(name).stat().st_size // 1024, "KB")

# 数据库：用 SQL 取一部分
# sqlite3.connect，连接到一个数据库文件，没有就新建。to_sql 把表存进去，
# 第一个参数，是它在数据库里的名字；if_exists="replace"，意思是已经有了就替换。
# 显示的 3，是写进去 3 行。
# %% [11]
import sqlite3
con = sqlite3.connect("school.db")
df.to_sql("scores", con, index=False, if_exists="replace")

# 取数据，要用 SQL，这是数据库通用的语言。读起来很像英语：SELECT，选哪些列；FROM，
# 从哪张表；WHERE，满足什么条件。
# %% [12]
sql = "SELECT 姓名, 数学 FROM scores WHERE 数学 > 80"
pd.read_sql(sql, con)

# 筛选是在数据库里做的，只有符合条件的两行，传到了 pandas 里。表有几亿行的时候，
# 这一点非常重要。想要所有的列，就写一个星号。
# %% [13]
a = pd.read_sql("SELECT * FROM scores", con,
                parse_dates=["日期"])
a.dtypes

# SQLite 也没有日期类型，所以读的时候，写上 parse_dates。学号是文字，没有丢。
# 用完以后，把连接关掉。
# %% [14]
con.close()

# 常见的坑
# 坑二，把 JSON 的文字，直接交给 read_json。它以为这是一个文件名，去找文件，
# 当然找不到。要先用 StringIO 包一下，把文字假装成一个文件。
# %% [15]
from io import StringIO
pd.read_json(StringIO('[{"姓名": "小明", "数学": 92}]'))

# 坑三，往数据库的语句里，直接拼接别人输入的文字，有安全风险。正确的做法，是在语句里写问号，
# 把值放进 params。
# %% [16]
con = sqlite3.connect("school.db")
r = pd.read_sql("SELECT 姓名 FROM scores WHERE 数学 > ?",
                con, params=(60,))
con.close()
r

# 练一练
# 第一题：先筛选，再写，再读。行标签也一起存进去了，还是 0 和 1。
# %% [17]
df[df["数学"] >= 60].to_parquet("pass.parquet")
pd.read_parquet("pass.parquet")

# 第二题：文字的比较里，可以用 LIKE，意思是“像”；百分号，代表后面随便是什么。所以意思是，
# 以 2026-04-20 开头的。有两个人。
# %% [18]
con = sqlite3.connect("school.db")
sql = "SELECT 姓名 FROM scores WHERE 日期 LIKE '2026-04-20%'"
r = pd.read_sql(sql, con)
con.close()
r
