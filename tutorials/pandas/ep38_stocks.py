# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 38 集：实战三：真实数据，三十年的月度股价

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 38 集：实战三：真实数据，三十年的月度股价
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 认识数据
# 这份数据，是画图的库 Matplotlib，安装的时候自带的，不用下载。
# cbook.get_sample_data，sample data，是示例数据，它告诉我们，
# 文件放在哪里。asfileobj=False，意思是，只要文件的路径，不要直接打开。
# %% [1]
from pathlib import Path
from matplotlib import cbook
path = cbook.get_sample_data("Stocks.csv", asfileobj=False)
lines = Path(path).read_text().splitlines()
print(lines[1])
print(lines[4])

# 读进来。comment="#"，井号开头的行，是注释，跳过；parse_dates，
# 把日期读成时间；index_col，直接把日期，设成标签。
# %% [2]
import pandas as pd
df = pd.read_csv(path, comment="#",
                 parse_dates=["Date"], index_col="Date")
df[["IBM", "AAPL", "MSFT", "GOOGL"]].head()

# 看一看整体。524 行，从 1990 年 1 月，到 2022 年 6 月。三十二年半，
# 每月一行，应该是 390 行，怎么多出一百多行？
# %% [3]
print(df.shape)
print(df.index.min(), df.index.max())
print(df.index.is_monotonic_increasing, df.index.is_unique)

# 清理：空行与重复的月份
# 把整行都空着的，挑出来。isna()，每一格是不是空的；all(axis=1)，横着看，
# 是不是全都空。一共 133 行。
# %% [4]
empty = df.isna().all(axis=1)
print(empty.sum())
print(df.index[empty][:5].strftime("%Y-%m-%d").tolist())

# dropna(how="all")，整行全空，才删。千万不能写成默认的，只要有一格空就删：
# 戴尔的价格，2016 年 9 月才有，默认的写法，会把它前面的二十多年，全部删光，只剩 71
# 行。
# %% [5]
s = df.dropna(how="all")
print(len(df), len(s), len(df.dropna()))

# 剩下 391 行，还是比 390 多一行。多在哪里？把日期，归到月份，看看哪个月，出现了两次。
# to_period("M")，第 32 集讲过。
# %% [6]
month = s.index.to_period("M")
s[month.duplicated(keep=False)][["IBM", "AAPL", "MSFT"]]

# 每个月，只留第一行。波浪号，是取反，不是重复的，留下。现在，正好 390 行，三十二年半，
# 一个月不少。
# %% [7]
s = s[~month.duplicated()]
print(len(s), 32 * 12 + 6)

# 收益率与累计收益
# 取三家公司，画出来看看。价格相差太大，从不到一美元，到三百多美元，所以，纵轴用对数坐标，
# logy=True。对数坐标，每往上一大格，是乘以 10，不是加 10；同样的高度，
# 代表同样的倍数。
# %% [8]
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = "Noto Sans CJK SC"
plt.rcParams["font.size"] = 14
t = s[["IBM", "AAPL", "MSFT"]]
ax = t.plot(logy=True, figsize=(10, 5),
            title="三家公司的月度股价（对数坐标）")

# 想看清某一段，用时间取段：.loc["1999":"2002"]，四年，48 个月，两头都包含。
# 再加一条 12 个月的移动平均，rolling(12)，第 32 集讲过，每个月，和它前面的
# 11 个月，一起求平均，短期的起伏，就被抹平了。注意，要先在全部数据上算移动平均，再取段；
# 反过来，前 11 个月，就会是空的。
# %% [9]
m = t["MSFT"]
x = pd.DataFrame({"月度": m, "12 个月平均": m.rolling(12).mean()})
ax = x.loc["1999":"2002"].plot(figsize=(10, 5),
                                title="微软，1999 到 2002")

# 算出来，再看统计。苹果，平均每个月，涨百分之 2.4；可是，标准差是 0.123，波动很大，
# 三个月里，就有一个多月，涨跌超过百分之十；最差的一个月，跌了百分之 58。
# %% [10]
r = t.pct_change()
r.describe().loc[["mean", "std", "min", "max"]].round(3)

# 验证一下。cumprod，累积的连乘，取最后一行；直接用最后的价格，除以最开始的。完全一样：
# IBM，变成 12.9 倍；苹果，566.7 倍；微软，635.2 倍。
# %% [11]
a = (1 + r).cumprod().iloc[-1]
b = t.iloc[-1] / t.iloc[0]
pd.DataFrame({"连乘": a, "首尾相除": b}).round(1)

# 算出来：IBM，每年百分之 8.2；苹果，百分之 21.6；微软，百分之 22。
# 而如果用平均月收益，乘以 12，苹果会得到百分之 29，明显偏高。苹果的波动最大，偏得也最多。
# %% [12]
years = (len(t) - 1) / 12
pd.DataFrame({"年化": b ** (1 / years) - 1,
              "月平均×12": r.mean() * 12}).round(3)

# 最大回撤；相关
# 只看结果，涨了几百倍，很诱人。可是，中间的过程呢？看一个指标，叫最大回撤：从历史最高点，跌下来，
# 最多跌了多少。cummax，到当时为止的最高价；现在的价格，除以它，再减 1，就是离最高点，
# 跌了多少。
# %% [13]
down = t / t.cummax() - 1
pd.DataFrame({"最大回撤": down.min().round(2),
              "最低点": down.idxmin().dt.strftime("%Y-%m")})

# 苹果，最惨的时候，跌掉了百分之 80。一百块，只剩二十块。画出来，看看每一个月，离最高点有多远。
# %% [14]
ax = down["AAPL"].plot.area(figsize=(10, 5), alpha=0.5,
                            title="苹果：离历史最高点跌了多少")

# 最后看，三家公司的涨跌，有没有关系，用收益率，求相关系数，第 18 集讲过。都在 0.3 到
# 0.5 之间，是中等的正相关：大家常常一起涨，一起跌，但是，又不完全同步。
# %% [15]
r.corr().round(2)

# 为什么用收益率，不用价格？因为价格，三十年里，总的来说都在往上，两样东西，只要长期都在涨，
# 相关系数往往就很高，哪怕毫无关系。试一下，用价格算，微软和苹果，变成了 0.99。
# %% [16]
t.corr().round(2)

# 练一练
# 第一题，重采样，YE，按年分段，last()，取最后一个，再 pct_change。2008
# 年，金融危机，苹果跌了一半多。
# %% [17]
year = t.resample("YE").last().pct_change()
year.loc["2007":"2009"].round(2)

# 第二题，大于 0，得到一列真假，再求平均，就是比例。第一个月没有收益率，要先去掉。
# %% [18]
(r.dropna() > 0).mean().round(2)
