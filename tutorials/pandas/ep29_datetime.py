# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 29 集：日期与时间：从文字到时间

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 29 集：日期与时间：从文字到时间
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 一个时刻：Timestamp
# 先看，为什么文字不行。文字比大小，是一个字一个字地比：前面的“2026-3-”都一样，接着，9
# 和 1 比，9 更大，所以它认为，9 号在 15 号后面，结果是 False，错了。
# %% [1]
print("2026-3-9" < "2026-3-15")

# pd.Timestamp，把一段文字，变成一个真正的时刻。里面记的，是年、月、日、时、分、秒，
# 不再是一串字。
# %% [2]
import pandas as pd
t = pd.Timestamp("2026-03-15 14:30")
t

# 再比一次，就对了，9 号更早。
# %% [3]
a = pd.Timestamp("2026-3-9")
b = pd.Timestamp("2026-3-15")
print(a < b)

# 一个时刻，可以把每一部分，单独取出来：年、月、日、时、分，都是它的属性，不带括号。
# day_name()，是星期几的英文，带括号，星期日。day_of_week，是数字，
# 从星期一开始数，星期一是 0，所以星期日是 6。
# %% [4]
print(t.year, t.month, t.day, t.hour, t.minute)
print(t.day_name(), t.day_of_week)

# 文字变时间：to_datetime
# 现在看整列。三张账单，到期日这一列，看上去是日期，一查类型，是 str，还是文字。
# %% [5]
bill = pd.DataFrame({
    "账单": ["水费", "电费", "房租"],
    "到期日": ["2026-03-20", "2026-04-05", "2026-04-01"],
    "金额": [60, 150, 2000],
})
bill.dtypes

# pd.to_datetime，把整列，一次变成时间，再存回原来的列。类型变成了
# datetime64[us]：datetime64，是日期时间；us，是微秒，百万分之一秒，
# 说明它能记到多细。
# %% [6]
bill["到期日"] = pd.to_datetime(bill["到期日"])
bill.dtypes

# 打印出来，和原来差不多，可它已经是时间了。可以排序，可以比较，可以相减。
# %% [7]
bill

# 比如，中文的写法。格式里，%Y，代表四位数的年；%m，代表月；%d，代表日；其他的字，
# 年、月、日，原样写上。
# %% [8]
s = pd.Series(["2026年3月15日", "2026年11月2日"])
pd.to_datetime(s, format="%Y年%m月%d日")

# 如果一列里，混着好几种写法呢？默认会报错：它按第一个的格式，去读后面的，读不通。报错的最后，
# 它也给了建议。
# %% [9]
mix = pd.Series(["2026-03-15", "2026/03/16"])
# pd.to_datetime(mix)

# 写上，format="mixed"，混合的，就会一个一个地猜。
# %% [10]
pd.to_datetime(mix, format="mixed")

# 还有的写法，会有歧义。03/04/2026，是三月四日，还是四月三日？默认，按美国的习惯，
# 月在前，三月四日。加上 dayfirst=True，意思是，日在前，就是四月三日。
# %% [11]
print(pd.to_datetime("03/04/2026"))
print(pd.to_datetime("03/04/2026", dayfirst=True))

# 最后，遇到根本不是日期的，怎么办？“不知道”，读不懂；2 月 30 号，根本没有这一天。
# 默认会报错，停下来。写上 errors="coerce"，就把读不懂的，变成 NaT。
# %% [12]
bad = pd.Series(["2026-03-15", "不知道", "2026-02-30"])
pd.to_datetime(bad, errors="coerce")

# 取出年、月、日、星期：.dt
# 一列时间，怎么取年份？和文字列用 .str 一样，时间列，用 .dt，dt 就是
# datetime。后面的名字，和刚才一个时刻的，完全一样。
# %% [13]
d = bill["到期日"]
pd.DataFrame({
    "月": d.dt.month,
    "日": d.dt.day,
    "星期": d.dt.day_of_week,
    "英文": d.dt.day_name(),
})

# 想要中文的星期，用第 14 集学过的 map，写一个对照的字典就行。
# %% [14]
week = {0: "周一", 1: "周二", 2: "周三", 3: "周四",
        4: "周五", 5: "周六", 6: "周日"}
d.dt.day_of_week.map(week)

# 取出来的月份，可以用来筛选，四月到期的账单；也可以用来分组，每个月，一共要付多少钱。
# %% [15]
print(bill[d.dt.month == 4])
print(bill.groupby(d.dt.month)["金额"].sum())

# 反过来，把时间，写成想要的文字，用 strftime。格式的符号，和刚才一样。注意，写完以后，
# 它又变回文字了，所以，计算全都做完，最后展示的时候，才用它。
# %% [16]
d.dt.strftime("%m月%d日")

# 还有 .dt.date，只留日期，去掉时分秒。不过，它变成了普通的 Python 对象，类型是
# object，又慢，又用不了 .dt，少用。要去掉时分秒，更好的是
# .dt.normalize()，时间归零，类型不变。
# %% [17]
print(d.dt.date.dtype)
print(d.dt.normalize().dtype)

# 时间差：还有几天
# 两个时间相减，得到的是时间差。假设今天是 2026 年 3 月 15 号，每张账单，
# 还有几天到期？整列减去一个时刻，水费 5 天，电费 21 天，房租 17 天。
# %% [18]
today = pd.Timestamp("2026-03-15")
d - today

# 它的类型，叫 timedelta64，delta，是“差”的意思。想要普通的整数天数，再用
# .dt.days。这样，就能加到表里，再排序，先付最急的。
# %% [19]
bill["还有几天"] = (d - today).dt.days
bill.sort_values("还有几天")

# 时间差，也可以自己造，用 pd.Timedelta。到期日，都往后推 30 天，直接加就行。
# %% [20]
d + pd.Timedelta(days=30)

# 那么，“三十天以后”，和“一个月以后”，一样吗？不一样。1 月 31 号，加 30 天，是 3
# 月 2 号，一天一天地数；加一个月，用 pd.DateOffset，offset 是“偏移”，
# 得到 2 月 28 号。
# %% [21]
a = pd.Timestamp("2026-01-31")
print(a + pd.Timedelta(days=30))
print(a + pd.DateOffset(months=1))

# 还有一个常见的需要：这个月的最后一天，是哪天？用 pd.offsets.MonthEnd(0)。
# Month End，是月末；写 0，表示“走到本月的月末，已经是月末，就不动”。三月是 31
# 号，四月是 30 号，不用自己记。
# %% [22]
d + pd.offsets.MonthEnd(0)

# 常见的坑
# 坑一，忘了转换，就去相减。文字减不了时间，报类型错误。拿到数据，先看一眼类型，是不是
# datetime64。
# %% [23]
# pd.Series(["2026-03-20"]) - today

# 坑二，用整数写的日期。20260315，直接转换，变成了 1970 年，因为它把这个数，
# 当成了从 1970 年开始，过了多少纳秒。
# %% [24]
print(pd.to_datetime(20260315))
print(pd.to_datetime(str(20260315), format="%Y%m%d"))

# 坑三，03/04 这样的写法，不报错，但可能读反了。只要见到斜线，就先问清楚，数据是哪国的习惯，
# 再用 format 写死，不要让它去猜。
# %% [25]
print(pd.to_datetime("03/04/2026", format="%d/%m/%Y"))

# 练一练
# 轮到你了。三个人的生日，是文字。第一题，变成时间，写清楚格式。第二题，算出每个人，
# 是星期几出生的。第三题，到 2026 年 3 月 15 号，每个人活了多少天？先暂停，写一写。
# %% [26]
p = pd.DataFrame({
    "姓名": ["小明", "小红", "小刚"],
    "生日": ["2010.05.20", "2011.01.03", "2010.12.31"],
})
p

# 第一题：用点隔开，格式里，也原样写点。
# %% [27]
p["生日"] = pd.to_datetime(p["生日"], format="%Y.%m.%d")
p.dtypes

# 第二题：用 .dt.day_of_week，再用刚才的字典，换成中文。第三题：今天减去生日，
# 再取天数。
# %% [28]
p["星期"] = p["生日"].dt.day_of_week.map(week)
p["天数"] = (today - p["生日"]).dt.days
p
