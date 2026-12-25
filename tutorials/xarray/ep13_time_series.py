# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 13 集：时间序列（datetime 坐标、.dt 与 resample）

时间放在坐标里，就能按时间选、按时间取成分、按时间重采样：
    sel(time="2026-12-02")          按字符串选一整天
    da.time.dt.hour                 取出“几点”
    resample(time="1D").mean()      降采样：逐小时 → 逐日
    resample(time="6h").asfreq()    升采样：留出空位（NaN）
    interpolate_na("time")          按时间把空位补上

本集先用小数组演示，再换成第 2 集的全年天气 make_weather()。

运行（在本文件所在的文件夹里）：
    uv run --with xarray python ep13_time_series.py
或者装好 xarray 之后：
    python ep13_time_series.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import warnings

import numpy as np
import pandas as pd
import xarray as xr
from pyscience_xr_data import make_weather
from xarray.groupers import TimeResampler


def section(title):
    """
    打印一个分节标题，让输出更容易对照视频。

    Parameters
    ----------
    title : str
        分节标题。

    Returns
    -------
    None
    """
    print(f"\n===== {title} =====")


# %% 1. 时间坐标：构造和选取
section("1. 时间坐标")
time = xr.date_range("2026-12-01", periods=6, freq="12h")  # 从 12 月 1 日起，每 12 小时一个
print(time)
small = xr.DataArray([2.0, 5.0, 1.0, 6.0, 3.0, 7.0], dims="time", coords={"time": time},
                     name="temp")
print("sel 一整天:", small.sel(time="2026-12-02").values)  # 字符串部分匹配：这一天的所有时刻
print("sel 一个时刻:", small.sel(time="2026-12-01T12").values)
print("sel 一段:", small.sel(time=slice("2026-12-01T12", "2026-12-02T12")).values)  # 两头都包含
print("推断频率:", xr.infer_freq(small.time))

# %% 2. .dt：取出时间的成分
section("2. .dt")
print("hour:", small.time.dt.hour.values)
print("day:", small.time.dt.day.values)
print("dayofweek:", small.time.dt.dayofweek.values)  # 周一是 0，2026-12-01 是周二
iso = small.time.dt.isocalendar()  # ISO 年、周、星期几（周一是 1）
print("ISO 周:", iso["week"].values, "ISO 星期:", iso["weekday"].values)

# %% 3. resample：降采样
section("3. 降采样")
daily = small.resample(time="1D").mean()  # 每天一个格子，格子里求平均
print("每天平均:", daily.values, "时间:", daily.time.dt.strftime("%m-%d").values)
print("每天最高:", small.resample(time=TimeResampler("1D")).max().values)  # Grouper 写法

# %% 4. resample：升采样
section("4. 升采样")
up = small.resample(time="6h").asfreq()  # 每 6 小时一个格子，原来没有的位置是 NaN
print("asfreq:", up.values)
print("interpolate:", small.resample(time="6h").interpolate("linear").values)  # 线性插值

# %% 5. 正常大小：逐小时 → 逐日、逐月
section("5. 逐日、逐月")
temp = make_weather()["temperature"]  # (time: 8760, city: 4)
print("推断频率:", xr.infer_freq(temp.time))
day_mean = temp.resample(time="1D").mean()
print(day_mean.dims, day_mean.shape)
bj_day = day_mean.sel(city="Beijing").isel(time=slice(0, 3))
print("北京 1 月 1–3 日 日平均:", bj_day.round(1).values)
month_mean = temp.resample(time="1ME").mean()  # ME：按月，标签是每月最后一天
print(month_mean.shape, "标签:", month_mean.time.dt.strftime("%Y-%m-%d").values[:2])
rain_day = make_weather()["precipitation"].resample(time="1D").sum()  # 降水：每天求总量
wettest = rain_day.sel(city="Shanghai")
print("上海雨最多的一天:", wettest.idxmax("time").dt.strftime("%Y-%m-%d").item(),
      round(float(wettest.max()), 1), "mm")
by_month = temp.groupby("time.month").mean()
print("和 groupby('time.month') 数值一样:", bool(np.allclose(month_mean.values, by_month.values)))

# %% 6. 每天下午 2 点的气温
section("6. 每天下午 2 点")
at14 = temp.sel(time=temp.time.dt.hour == 14)  # 用 .dt 做一个布尔条件，再用 sel 选
print(at14.dims, at14.shape)
print("北京 1 月 1–3 日 14 点:", at14.sel(city="Beijing").isel(time=slice(0, 3)).values)

# %% 7. 补齐丢失的几个小时
section("7. 补齐丢失的小时")
bj = temp.sel(city="Beijing", time="2026-03-01")  # 北京 3 月 1 日的 24 个小时
lost = bj.drop_sel(time=pd.to_datetime(["2026-03-01 05:00", "2026-03-01 06:00",
                                        "2026-03-01 07:00"]))  # 模拟丢了 3 条记录
print("丢了以后:", lost.sizes["time"], "条，推断频率:", xr.infer_freq(lost.time))
step = lost.time.diff("time")  # 相邻两条记录隔了多久
gap = step.where(step > np.timedelta64(1, "h"), drop=True)
print("缺口:", gap.time.dt.strftime("%H:%M").values, "之前隔了",
      (gap / np.timedelta64(1, "h")).values, "小时")
full = lost.resample(time="1h").asfreq()  # 补回完整的逐小时时间轴，缺的位置是 NaN
print("补回时间轴:", full.sizes["time"], "条，3–9 点:", full.values[3:10])
filled = full.interpolate_na("time")  # 按时间线性插值
print("插值以后 3–9 点:", filled.values[3:10].round(3))
print("原来的真实值 5–7 点:", bj.values[5:8] + 0.0)  # + 0.0 把 -0.0 显示成 0.0

# %% 8. 常见坑
section("8. 常见坑")
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    xr.cftime_range("2026-01-01", periods=3)  # 已弃用
print(caught[0].category.__name__, str(caught[0].message))
print(xr.date_range("2026-01-01", periods=3, use_cftime=True))  # 新写法
try:
    _ = small.time.dt.week  # 已移除
except AttributeError as err:
    print("dt.week:", err)
try:
    temp.resample(time="1M").mean()  # 月份要写 ME，不能写 M
except ValueError as err:
    print("1M:", str(err)[:120])
