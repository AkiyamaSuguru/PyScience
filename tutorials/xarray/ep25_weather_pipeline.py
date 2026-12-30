# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 25 集：实战一：两个城市一年的气温

实战一：两个城市一年的气温，从一堆有问题的 CSV 开始，读入、拼接、检查、清洗、分月统计、算距
平、画图、存盘，全部走一遍。原始文件由屏幕上的代码写出。

在本文件夹里运行：
``uv run --with xarray --with netcdf4 --with matplotlib --with bottleneck
python ep25_weather_pipeline.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 导入
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr

# %% [2] 先用 6 个数练习清洗
t6 = xr.DataArray([2.0, np.nan, 4.0, 99.9, 6.0, 7.0], dims="hour", coords={"hour": np.arange(6)})
step1 = t6.where(t6 < 60)
print(step1.values)
print(step1.interpolate_na("hour").values)

# %% [3] 缺口太长，就不补
hole = xr.DataArray([1.0, np.nan, np.nan, np.nan, np.nan, 6.0], dims="hour")
hole = hole.assign_coords(hour=np.arange(6))
print(hole.interpolate_na("hour").values)
print(hole.interpolate_na("hour", max_gap=3).values)

# %% [4] 造原始数据：带着缺失和坏读数
time = pd.date_range("2026-01-01", periods=365, name="date")
n = np.arange(365)
rng = np.random.default_rng(0)
wave = -np.cos(2 * np.pi * (n - 20) / 365)
truth = pd.DataFrame(
    {
        "Beijing": 12 + 15 * wave + rng.normal(0, 2, 365),
        "Shanghai": 17 + 11 * wave + rng.normal(0, 2, 365),
    },
    index=time,
).round(1)
dirty = truth.copy()
dirty.loc["2026-03-10", "Beijing"] = np.nan
dirty.loc["2026-08-05":"2026-08-14", "Shanghai"] = np.nan
dirty.loc["2026-07-20", "Beijing"] = 99.9
dirty.loc["2026-11-02", "Shanghai"] = 99.9

# %% [5] 每个城市每个季度一个文件
Path("weather").mkdir(exist_ok=True)
for city in dirty.columns:
    for q in [1, 2, 3, 4]:
        part = dirty.loc[dirty.index.quarter == q, [city]]
        part.columns = ["temp"]
        part.to_csv(f"weather/{city}_Q{q}.csv")
names = [p.name for p in sorted(Path("weather").glob("*.csv"))]
print(len(names), names[0], names[-1])
print(Path("weather/Beijing_Q1.csv").read_text(encoding="utf-8")[:44])


# %% [6] 读一个文件
def read_one(path):
    """
    读一个文件，城市名取自文件名。

    Parameters
    ----------
    path : pathlib.Path
        文件的位置，文件名像 Beijing_Q1.csv。

    Returns
    -------
    xarray.Dataset
        变量 temp，维度 (city, date)。
    """
    city = path.stem.split("_")[0]
    df = pd.read_csv(path, parse_dates=["date"], index_col="date")
    return df.to_xarray().expand_dims(city=[city])

# %% [7] 第 1 步：读入，拼好
parts = [read_one(p) for p in sorted(Path("weather").glob("*.csv"))]
ds = xr.combine_by_coords(parts, join="exact")
ds.temp.attrs = {"long_name": "temperature", "units": "degC"}
print(ds)

# %% [8] 第 2 步：检查
print(ds.temp.isnull().sum("date").to_series())
print(ds.temp.max("date").to_series())

# %% [9] 有几个明显不对的
bad = ds.temp > 60
print(int(bad.sum()))
print(ds.temp.where(bad, drop=True).date.values)

# %% [10] 第 3 步：清洗
masked = ds.temp.where(ds.temp < 60)
clean = masked.interpolate_na("date", max_gap="3D")
print(clean.isnull().sum("date").to_series())
print(clean.sel(city="Beijing", date="2026-07-20").round(2).values)

# %% [11] 清洗的结果放回同一个 Dataset
ds["clean"] = clean.assign_attrs(long_name="cleaned temperature", units="degC")
print(list(ds.data_vars))

# %% [12] 第 4 步：每个月的平均
monthly = ds.clean.groupby("date.month").mean()
print(monthly.sel(month=[1, 7]).round(1).to_pandas())

# %% [13] 第 5 步：距平
anom = ds.clean.groupby("date.month") - monthly
print(anom.idxmax("date").values)
print(anom.max("date").round(1).values)

# %% [14] 换一个基准：前后 31 天的平均
base31 = ds.clean.rolling(date=31, center=True, min_periods=15).mean()
near = ds.clean - base31
print(near.idxmax("date").values)
print(near.max("date").round(1).values)

# %% [15] 第 6 步：画图
monthly.assign_attrs(long_name="monthly mean", units="degC").plot.line(
    x="month", hue="city", marker="o"
)
plt.show()

# %% [16] 距平图，每个城市一张
anom.assign_attrs(long_name="anomaly", units="degC").plot.line(
    x="date", row="city", figsize=(9, 5)
)
plt.show()

# %% [17] 7 天滑动平均
smooth = ds.clean.rolling(date=7, center=True).mean()
print(smooth.idxmax("date").values)
print(smooth.max("date").round(1).values)

# %% [18] 原始和平滑画在一起
bj = ds.clean.sel(city="Beijing")
fig, ax = plt.subplots(figsize=(10, 5))
plt.plot(bj.date, bj, color="gray", linewidth=1, label="daily")
plt.plot(bj.date, smooth.sel(city="Beijing"), color="tab:red", label="7-day mean")
plt.ylabel("temperature (degC)")
plt.legend()
plt.show()

# %% [19] 第 7 步：存盘
ds["anom"] = anom.drop_vars("month").assign_attrs(long_name="anomaly", units="degC")
ds.attrs = {"title": "daily temperature of two cities, 2026", "source": "simulated data"}
ds.to_netcdf("weather_2026.nc")
with xr.open_dataset("weather_2026.nc") as f:
    print(list(f.data_vars), f.attrs["source"])

# %% [20] 只用 NumPy，同样的距平
raw_np = masked.values
month_id = time.month.values
anom_np = np.empty_like(raw_np)
for i in range(2):
    for k in range(1, 13):
        pick = month_id == k
        anom_np[i, pick] = raw_np[i, pick] - np.nanmean(raw_np[i, pick])
same = masked.groupby("date.month") - masked.groupby("date.month").mean()
print(np.allclose(anom_np, same, equal_nan=True))

# %% [21] 如果不清洗
raw_max = ds.temp.groupby("date.month").max().sel(city="Beijing", month=7)
ok_max = ds.clean.groupby("date.month").max().sel(city="Beijing", month=7)
print(float(raw_max), float(ok_max))

# %% [22] 如果不限制缺口长度
filled = masked.interpolate_na("date").sel(city="Shanghai", date=slice("2026-08-05", "2026-08-14"))
print(filled.round(1).values)
print(truth.loc["2026-08-05":"2026-08-14", "Shanghai"].values)

# %% [23] 如果 where 的条件写反
wrong = ds.temp.where(ds.temp > 60)
print(wrong.count("date").to_series())

# %% [24] 如果直接减 resample 的结果
m2 = ds.clean.resample(date="MS").mean()
print(m2.date.values[:3])
print((ds.clean - m2).sizes)

# %% [25] 练一练
warm = (ds.clean > 25).sum("date")
print(warm.to_series())
