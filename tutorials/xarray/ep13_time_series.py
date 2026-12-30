# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 13 集：时间序列：时间坐标、.dt 与 resample

时间放进坐标以后能做什么：用文字按时间选，用 .dt 取出几点、星期几，用 resample 把密的变疏、
疏的变密，找出并补上丢失的记录。先用 6 个时刻的小数组，再用公式造 60 天的逐小时气温。

在本文件夹里运行：
``uv run --with xarray --with scipy python ep13_time_series.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 每 12 小时一个，一共 6 个
import numpy as np
import pandas as pd
import xarray as xr

time = pd.date_range("2026-12-01", periods=6, freq="12h")
small = xr.DataArray([2.0, 5.0, 1.0, 6.0, 3.0, 7.0], dims="time", coords={"time": time})
print(small.time.values)

# %% [2] 用文字选一天、选一个时刻
print(small.sel(time="2026-12-02").values)
print(small.sel(time="2026-12-01T12").values)
print(small.sel(time="2026-12").sizes)

# %% [3] 选一段
print(small.sel(time=slice("2026-12-01T12", "2026-12-02")).values)

# %% [4] 从时间里取出成分
print(small.time.dt.hour.values)
print(small.time.dt.day.values)
print(small.time.dt.day_of_week.values)
print(small.time.dt.strftime("%m月%d日").values[:3])

# %% [5] 文字先变成时间
text = ["2026/12/1 8:00", "2026/12/1 9:30"]
when = pd.to_datetime(text)
print(when)
print(when[1] - when[0])

# %% [6] 密的变疏：每天一个平均
print(small.resample(time="1D").mean())

# %% [7] 换成每天最高
print(small.resample(time="1D").max().values)

# %% [8] 降水要求总和
rain = xr.DataArray([0.0, 2.0, 5.0, 1.0, 0.0, 0.0], dims="time", coords={"time": time})
print(rain.resample(time="1D").sum().values)
print(rain.resample(time="1D").mean().values)
print(rain.resample(time="1D").sum().idxmax().values)

# %% [9] 疏的变密：先留空
up = small.resample(time="6h").asfreq()
print(up.values)

# %% [10] 按比例补上，或者沿用前一个
print(small.resample(time="6h").interpolate("linear").values)
print(small.resample(time="6h").ffill().values)

# %% [11] 用公式造 60 天的逐小时气温
hours = pd.date_range("2026-03-01", periods=60 * 24, freq="h")
k = np.arange(60 * 24)
trend = 5 + 10 * k / k.size
daily = 4 * np.sin(2 * np.pi * (k % 24 - 9) / 24)
temp = xr.DataArray((trend + daily).round(1), dims="time", coords={"time": hours}, name="temp")
print(temp.sizes)
print(temp[:24].values)

# %% [12] 逐日平均
day = temp.resample(time="1D").mean()
print(day.sizes)
print(day[:3].round(2).values)

# %% [13] 逐月平均
month = temp.resample(time="1ME").mean()
print(month.time.values)
print(month.round(2).values)

# %% [14] 两年的数据：resample 和 groupby 不一样
days = pd.date_range("2025-01-01", "2026-12-31")
v = xr.DataArray(days.year - 2024.0, dims="time", coords={"time": days})
each = v.resample(time="1ME").mean()
print(each.sizes, each[[0, 12]].values)
same_month = v.groupby("time.month").mean()
print(same_month.sizes, same_month[0].values)

# %% [15] 换间隔，其实也是一种分组
from xarray.groupers import TimeResampler

same = temp.groupby(time=TimeResampler("1D")).mean()
print(same.equals(day))

# %% [16] 每天下午 2 点
two = temp.sel(time=temp.time.dt.hour == 14)
print(two.sizes)
print(two[:3].values)

# %% [17] 模拟丢了 3 条记录
one = temp.sel(time="2026-03-01")
bad = one.drop_sel(time=pd.date_range("2026-03-01T05", periods=3, freq="h"))
print(one.sizes, bad.sizes)
print(xr.infer_freq(one.time), xr.infer_freq(bad.time))

# %% [18] 缺口在哪里
gap = bad.time.diff("time")
print(gap.where(gap > np.timedelta64(1, "h"), drop=True).time.values)

# %% [19] 补回完整的时间轴，再补上数
full = bad.resample(time="1h").asfreq()
print(full[3:10].values)
fixed = full.interpolate_na("time")
print(fixed[3:10].round(2).values)
print(one[3:10].values)

# %% [20] 按月要写 ME
try:
    temp.resample(time="1M").mean()
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [21] 文字没有变成时间，就不能用 .dt
try:
    s = xr.DataArray([1, 2], dims="time", coords={"time": ["2026-12-01", "2026-12-02"]})
    print(s.time.dt.hour)
except AttributeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [22] dt.week 已经去掉了
try:
    print(small.time.dt.week)
except AttributeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [23] 第几周，用 isocalendar
iso = small.time.dt.isocalendar()
print(iso.week.values)
print(iso.weekday.values)

# %% [24] 练一练
print(temp.groupby("time.hour").mean().idxmax().values)
print(temp.sel(time="2026-04").resample(time="1D").max().idxmax().values)
