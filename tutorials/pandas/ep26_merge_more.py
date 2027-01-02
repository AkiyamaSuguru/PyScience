# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 26 集：合并（下）：一对多、核对与按最近时间合并

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 26 集：合并（下）：
# 一对多、核对与按最近时间合并
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 合并以后有几行
# 亲眼看一下。左边，苹果有两行，右边，苹果有三行。合并以后，2 乘 3，变成了 6 行。
# %% [1]
import pandas as pd
m = pd.DataFrame({"商品": ["苹果", "苹果"], "订单": [1, 2]})
n = pd.DataFrame({"商品": ["苹果", "苹果", "苹果"],
                  "仓库": ["A", "B", "C"],
                  "库存": [30, 20, 50]})
m.merge(n, on="商品")

# 所以合并之前，先看键有没有重复。用第 5 集学过的 is_unique，至少有一边，应该是
# True。
# %% [2]
print(m["商品"].is_unique)
print(n["商品"].is_unique)

# 发现两边都重复，怎么办？先问自己：我到底要什么。如果只想知道，苹果一共还有多少库存，
# 仓库就不用分开，先分组，把库存加起来，让右边每种商品只有一行，再合并。
# %% [3]
total = n.groupby("商品", as_index=False)["库存"].sum()
print(total)
m.merge(total, on="商品")

# validate：让 pandas 自动检查
# 每次都手动检查，容易忘。写在合并里，让它自动查：参数叫 validate，验证。
# 先把上一集的学生表和成绩表，再建一遍。
# %% [4]
stu = pd.DataFrame({"学号": [1, 2, 3, 4],
                    "姓名": ["小明", "小红", "小刚", "小丽"]})
sco = pd.DataFrame({"学号": [1, 2, 2, 5],
                    "科目": ["数学", "数学", "语文", "数学"],
                    "分数": [92, 85, 90, 70]})
stu.merge(sco, on="学号", validate="one_to_many")

# 如果写成一对一，就报错了：右边的键，不是唯一的，这不是一对一。下面还列出了，重复的是 2 号。
# %% [5]
# stu.merge(sco, on="学号", validate="one_to_one")

# 三个好用的变化
# 第一个，join。当键就是行标签的时候，用它最短，默认是左连接，左边的全留。
# %% [6]
city = pd.Series(["北京", "上海"], index=[1, 2], name="城市")
stu.set_index("学号").join(city)

# 第二个，反连接，how="left_anti"，anti 是“反”：左边的行，在右边找不到的，
# 才留下。上一集的练习，找没有考试的人，要写两行，现在一步就行。
# %% [7]
stu.merge(sco, on="学号", how="left_anti")

# 只看左边的两列就好，科目和分数，当然全是缺失，因为根本没有配上。反过来，right_anti，
# 找右边有、左边没有的，就是 5 号。
# %% [8]
stu.merge(sco, on="学号", how="right_anti")

# 第三个，how="cross"，交叉，不需要键，左边的每一个，和右边的每一个，都配一次。
# 两种颜色，两种尺码，就得到四种商品。
# %% [9]
color = pd.DataFrame({"颜色": ["红", "蓝"]})
size = pd.DataFrame({"尺码": ["S", "M"]})
color.merge(size, how="cross")

# merge_asof：按最近的时间
# 再看一种，键对不整齐的情况。气温，每个整点记录一次，8 点、9 点、10 点；客人，随时会来：
# 8 点 20、9 点 50、10 点 05。
# %% [10]
temp = pd.DataFrame({
    "时刻": pd.to_datetime(["2026-05-01 08:00",
                            "2026-05-01 09:00",
                            "2026-05-01 10:00"]),
    "气温": [18, 20, 23],
})
visit = pd.DataFrame({
    "时刻": pd.to_datetime(["2026-05-01 08:20",
                            "2026-05-01 09:50",
                            "2026-05-01 10:05"]),
    "客人": ["甲", "乙", "丙"],
})
visit

# merge_asof，as of 的意思是“截至那个时候”：每一行，
# 去找不晚于它、离它最近的那一个，时间正好相等也算。8 点 20 来的，配 8 点的 18 度；
# 9 点 50 来的，配 9 点的 20 度。
# %% [11]
pd.merge_asof(visit, temp, on="时刻")

# 不在乎先后，只要最近的，就写 direction="nearest"，direction
# 是方向，nearest 是最近。这回，乙配上了 23 度。
# %% [12]
pd.merge_asof(visit, temp, on="时刻", direction="nearest")

# 隔得太久的，也不该硬配。tolerance，容忍的范围，这里写 30 分钟，乙和 9 点，差了
# 50 分钟，就不配了，空着。
# %% [13]
pd.merge_asof(visit, temp, on="时刻",
              tolerance=pd.Timedelta("30min"))

# pd.Timedelta，是一段时间的长度，第 29 集会细讲。还有一个要求：两张表，
# 都要先按时间排好顺序，不然会报错。
# %% [14]
back = visit.sort_values("时刻", ascending=False)
# pd.merge_asof(back, temp, on="时刻")

# update：用新值改旧表
# 最后一个小工具。价格表里，苹果涨价了，只有一张很小的新表，怎样把新的值，写进旧表？
# %% [15]
old = pd.DataFrame({"单价": [5, 12]}, index=["苹果", "牛奶"])
new = pd.DataFrame({"单价": [6]}, index=["苹果"])
old.update(new)
old

# 常见的坑
# 坑二，键里有缺失值。pandas 里，缺失值和缺失值，在合并的时候，算是相等的，会配在一起，
# 如果两边都有很多空的键，行数也会突然变多，所以先把键缺失的行，处理掉。
# %% [16]
p = pd.DataFrame({"k": [1, None], "a": [1, 2]})
q = pd.DataFrame({"k": [1, None], "b": [3, 4]})
p.merge(q, on="k")

# 练一练
# 第一题：把成绩表放在左边，用 left_anti。是 5 号。
# %% [17]
sco.merge(stu, on="学号", how="left_anti")

# 第二题：苹果，3 乘 2，是 6 行；牛奶，1 乘 2，是 2 行；一共 8 行。
# %% [18]
x = pd.DataFrame({"商品": ["苹果"] * 3 + ["牛奶"]})
y = pd.DataFrame({"商品": ["苹果"] * 2 + ["牛奶"] * 2})
print(len(x.merge(y, on="商品")))
