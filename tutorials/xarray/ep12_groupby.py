# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 12 集：groupby 与 Grouper：拆分、应用、合并

groupby：按标签拆成几组，每组各算一次，再拼回来。先用 6 天的小数组看清三步，再用公式造一年的
逐日气温，按季节、按月份、按区间分组，同时按两样东西分组，每组跑自己的函数，以及减去各组平均
（距平）。

运行：在本文件夹里 ``uv run --with xarray python ep12_groupby.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 6 天的气温，每天贴一个“第几周”的标签
import numpy as np
import pandas as pd
import xarray as xr

small = xr.DataArray(
    [3.0, 5.0, 4.0, 6.0, 9.0, 8.0],
    dims="day",
    coords={"day": [1, 2, 3, 4, 5, 6], "week": ("day", ["W1", "W1", "W1", "W2", "W2", "W2"])},
)
print(small)

# %% [2] 拆分
g = small.groupby("week")
print(g.groups)
for label, part in g:
    print(label, part.values)

# %% [3] 应用，再合并
print(g.mean())

# %% [4] 换一种算法
print(g.max().values, g.count().values)

# %% [5] 用公式造一年的逐日气温
time = pd.date_range("2026-01-01", periods=365, name="time")
n = np.arange(365)
wave = xr.DataArray(-np.cos(2 * np.pi * (n - 20) / 365), dims="time", coords={"time": time})
mean = xr.DataArray([12.0, 17.0], dims="city", coords={"city": ["Beijing", "Shanghai"]})
swing = xr.DataArray([15.0, 11.0], dims="city", coords={"city": ["Beijing", "Shanghai"]})
rng = np.random.default_rng(0)
noise = xr.DataArray(rng.normal(0, 2, (365, 2)), dims=("time", "city"))
temp = (mean + swing * wave + noise).round(1).transpose("time", "city")
print(temp.sizes)
print(temp.sel(time="2026-01-01").values, temp.sel(time="2026-07-20").values)

# %% [6] 每天贴上季节
names = ["冬", "冬", "春", "春", "春", "夏", "夏", "夏", "秋", "秋", "秋", "冬"]
label = [names[m - 1] for m in time.month]
temp = temp.assign_coords(season=("time", label))
print(temp.season.values[[0, 100, 200, 300]])

# %% [7] 按季节求平均
by_season = temp.groupby("season").mean()
print(by_season.sizes)
print(by_season.sel(season=["春", "夏", "秋", "冬"]).round(1).to_pandas())

# %% [8] 没有月份坐标，也能按月份分
by_month = temp.groupby("time.month").mean()
print(by_month.sizes)
print(by_month.sel(month=[1, 7]).round(1).to_pandas())

# %% [9] 按区间分组
bj = temp.sel(city="Beijing", drop=True)
level = bj.groupby_bins(bj, [-20, 0, 10, 20, 40], labels=["冷", "凉", "舒适", "热"])
print(level.count().to_series())

# %% [10] 同样的事，用 Grouper 写
from xarray.groupers import BinGrouper, UniqueGrouper

cut = BinGrouper(bins=[-20, 0, 10, 20, 40], labels=["冷", "凉", "舒适", "热"])
print(bj.assign_coords(level=bj).groupby(level=cut).count().values)

# %% [11] 同时按两样东西分组
kind = ["周末" if d >= 5 else "工作日" for d in time.day_of_week]
t2 = temp.assign_coords(kind=("time", kind))
two = t2.groupby(season=UniqueGrouper(), kind=UniqueGrouper())
print(two.count().sel(city="Beijing").to_pandas())
print(two.mean().sel(city="Beijing").round(1).to_pandas())


# %% [12] 每组跑自己的函数
def value_range(x):
    """
    求一组数据的最高减最低。

    Parameters
    ----------
    x : xarray.DataArray
        一组数据，带有 time 维度。

    Returns
    -------
    xarray.DataArray
        沿 time 的最大值减最小值。
    """
    return x.max("time") - x.min("time")


print(temp.groupby("season").map(value_range).round(1).to_pandas())

# %% [13] 减去各组的平均
anom = temp.groupby("time.month") - by_month
print(anom.sizes)
print(temp.sel(time="2026-01-01", city="Beijing").values)
print(by_month.sel(month=1, city="Beijing").round(2).values)
print(anom.sel(time="2026-01-01", city="Beijing").round(2).values)

# %% [14] 检查：每组的距平平均应该是 0
print(float(abs(anom.groupby("time.month").mean()).max()) < 1e-9)

# %% [15] 名字写错
try:
    temp.groupby("seasons")
except KeyError as e:
    print(f"{type(e).__name__}: {e}")

# %% [16] 练一练
print(temp.groupby("season").max().sel(season="夏").values)
print(temp.groupby("time.day_of_week").mean().sizes)
