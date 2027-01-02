# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 32 集：滑动窗口、时区与时段

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 32 集：滑动窗口、时区与时段
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 滑动窗口：rolling
# 写成代码，非常短。rolling(3)，窗口的大小，3 行，这个参数的名字，就叫 window，
# 窗口；后面接 mean()，每个窗口，算一次平均。
# %% [1]
import pandas as pd
days = pd.date_range("2026-01-29", periods=8)
s = pd.Series([100, 120, 90, 110, 130, 80, 95, 105],
              index=days, name="销售额")
s.rolling(3).mean().round(1)

# 如果不够三天，有几天算几天，也可以，写上 min_periods=1，最少要有 1 个数。
# 第一天，就是它自己；第二天，是两天的平均，110。
# %% [2]
s.rolling(3, min_periods=1).mean().round(1)

# 默认，窗口是往回看的：今天，和前两天。写上 center=True，就变成以今天为中心：
# 昨天、今天、明天。这样画出来的线，不会往后拖，但是，它用到了“明天”，所以，只能用来回顾过去，
# 不能用来预测。
# %% [3]
s.rolling(3, center=True).mean().round(1)

# 除了平均，别的统计也行，sum、max、min、std，或者用 agg 一次算几个。
# %% [4]
s.rolling(3).agg(["min", "max"])

# 再来一个细节：3 行，和 3 天，不一定一样。这份数据，缺了两天。写数字 3，是最近三行，
# 不管隔了多久；写文字 "3D"，是最近三天，按日期算。
# %% [5]
t = s.drop(pd.to_datetime(["2026-01-31", "2026-02-02"]))
pd.DataFrame({
    "销售额": t,
    "最近3行": t.rolling(3).mean().round(1),
    "最近3天": t.rolling("3D").mean().round(1),
})

# 另外两种窗口
# 第二种，expanding，是“扩展”。窗口的开头不动，结尾一直往后，越来越长，所以它算的是：
# 从第一天，到今天为止。
# %% [6]
pd.DataFrame({
    "销售额": s,
    "到今天的平均": s.expanding().mean().round(1),
    "到今天的最高": s.expanding().max(),
})

# 运行一下。
# %% [7]
s.ewm(span=3).mean().round(1)

# 时区
# 换一个话题。一场线上会议，写着：3 月 10 号，晚上 8 点。问题来了：这是哪里的晚上 8
# 点？
# %% [8]
a = pd.Timestamp("2026-03-10 20:00")
a

# 这样的时间，没有写地方，叫“没有时区的时间”。第一步，先说明，它是哪里的时间，用
# tz_localize，tz 是 time zone，时区；Asia/Shanghai，
# 就是中国的时间。打印出来，后面多了“+08:00”，意思是，比世界标准时间，早 8 个小时。
# %% [9]
b = a.tz_localize("Asia/Shanghai")
print(b)

# 第二步，再换算成别的地方，用 tz_convert，convert 是转换。同一个时刻，伦敦，
# 是中午 12 点；纽约，是早上 8 点；UTC，就是世界标准时间，所有时区，都以它为准。
# %% [10]
print(b.tz_convert("Europe/London"))
print(b.tz_convert("America/New_York"))
print(b.tz_convert("UTC"))

# 整列的时候，前面加上 .dt，用法一样。
# %% [11]
meet = pd.to_datetime(pd.Series(["2026-03-10 20:00",
                                 "2026-03-11 09:00"]))
sh = meet.dt.tz_localize("Asia/Shanghai")
pd.DataFrame({
    "上海": sh,
    "伦敦": sh.dt.tz_convert("Europe/London"),
})

# 时段：Period
# 最后一样，Period，时段。Timestamp，是一个点，某一刻；Period，是一段，比如，
# 整个二月。
# %% [12]
p = pd.Period("2026-02", freq="M")
print(p)
print(p.start_time)
print(p.end_time)
print(p + 1)

# pd.period_range，造出一串时段，用法和 date_range 一样。这里转成文字，
# 再打印出来看。
# %% [13]
months = pd.period_range("2026-01", "2026-04", freq="M")
print(list(months.astype("str")))

# 最实用的，是 to_period，把日期，归到它所在的时段，然后分组，
# 标签就是干干净净的“2026-01”，很适合做报表。
# %% [14]
s.groupby(s.index.to_period("M")).sum()

# 常见的坑
# 坑一，还没说明是哪里的时间，就想换算。报错：没有时区的时间，不能换算，请先用
# tz_localize。
# %% [15]
# a.tz_convert("UTC")

# 坑二，一个有时区，一个没有，放在一起减，也会报错。要么都有，要么都没有。
# %% [16]
# b - a

# 坑三，移动平均，是滞后的。看刚才的结果：销售额，在 2 月 3 号，已经跌到 80，三天平均，
# 却还有 106.7，要再过两天，才降到 93.3。窗口越大，线越平滑，反应也越慢。
# %% [17]
r = pd.DataFrame({"销售额": s, "3天平均": s.rolling(3).mean()})
r.round(1).tail(4)

# 练一练
# 第一题，窗口是 2，min_periods 写 1，再求和；第二题，expanding 求和，
# 和第 18 集的 cumsum，结果一样。
# %% [18]
pd.DataFrame({
    "两天合计": s.rolling(2, min_periods=1).sum(),
    "到今天": s.expanding().sum(),
    "cumsum": s.cumsum(),
})

# 第三题：先说明是东京的时间，再换算成上海，早上 8 点。
# %% [19]
x = pd.Timestamp("2026-03-10 09:00").tz_localize("Asia/Tokyo")
print(x.tz_convert("Asia/Shanghai"))
