# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 12 集：groupby 与 Grouper（拆分—应用—合并）

groupby 三步：按标签把数据拆成几组 → 每组各算一次 → 把结果拼回去。
分组依据就是坐标：groupby("season")、groupby("time.month")；
按数值区间分组用 groupby_bins 或 BinGrouper；
同时按多个变量分组：groupby(a=UniqueGrouper(), b=BinGrouper(...))。
分组以后还能 map（每组跑一个函数）和做分组算术（比如减去各组平均，得到距平）。

本集先用小数组演示，再换成第 2 集的全年天气 make_weather()
和第 5 集的成绩长表 make_scores_long()。

运行（在本文件所在的文件夹里）：
    uv run --with xarray python ep12_groupby.py
或者装好 xarray 之后：
    python ep12_groupby.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import warnings

import numpy as np
import xarray as xr
from pyscience_xr_data import make_scores_long, make_weather
from xarray.groupers import BinGrouper, UniqueGrouper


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


def value_range(x):
    """
    返回一组数据的极差（最大值减最小值），给 groupby(...).map 用。

    Parameters
    ----------
    x : xarray.DataArray
        一组数据。

    Returns
    -------
    xarray.DataArray
        沿 time 维度的最大值减最小值。
    """
    return x.max("time") - x.min("time")


# %% 1. 拆分—应用—合并：小数组
section("1. 拆分—应用—合并")
small = xr.DataArray(
    np.array([3.0, 5.0, 4.0, 6.0, 9.0, 8.0]),
    dims="day",
    coords={"day": [1, 2, 3, 4, 5, 6], "week": ("day", ["W1", "W1", "W1", "W2", "W2", "W2"])},
    name="temp",
)
g = small.groupby("week")  # 按 week 坐标的值分组，这一步还没有计算
print(g)
print("每组的位置:", {k: list(v) for k, v in g.groups.items()})
for label, part in g:  # 拆分：一组一组拿出来看
    print(label, part.values)
weekly = g.mean()  # 应用 + 合并：每组求平均，拼成新数组
print("mean:", weekly.values, "维度:", weekly.dims)
print("max:", g.max().values, "count:", g.count().values)

# %% 2. 正常大小：按季节求每个城市的平均气温
section("2. 按季节")
temp = make_weather()["temperature"]  # (time: 8760, city: 4)
print("season 坐标:", temp.season.dims, temp.season.values[[0, 2000, 4500, 7000]])
by_season = temp.groupby("season").mean()
print(by_season.dims, by_season.shape)
print("默认顺序:", by_season.season.values)  # 分组标签按排序排列
by_season = by_season.sel(season=["春", "夏", "秋", "冬"])  # 用 sel 排成想要的顺序
print(by_season.round(1).to_pandas())
weather = make_weather()
ds_season = weather.groupby("season").mean()  # 整个 Dataset 一起分组：三个变量都算
print("Dataset 分组后的变量:", list(ds_season.data_vars))
rain = weather["precipitation"].groupby("season").sum().sel(season=["春", "夏", "秋", "冬"])
print("广州各季节降水总量:", rain.sel(city="Guangzhou").round(1).values)

# %% 3. 不用先建坐标：time.month
section("3. time.month")
by_month = temp.groupby("time.month").mean()  # 直接按时间里的月份分组
print(by_month.dims, by_month.shape)
print("北京 1、7 月:", by_month.sel(city="Beijing", month=[1, 7]).round(1).values)

# %% 4. 分箱：按总分分高、中、低三档
section("4. 分箱")
scores = make_scores_long().set_index(["student", "subject", "exam"])["score"].to_xarray()
total = scores.sum("subject", min_count=3).sel(exam=1)  # 第 1 次考试三科总分
print("总分:", dict(zip(total.student.values.tolist(), total.values.tolist())))
bins = [0, 210, 240, 300]  # 区间 (0, 210]、(210, 240]、(240, 300]
gb = total.groupby_bins(total, bins, labels=["低", "中", "高"])
print("人数:", gb.count().values, "平均分:", gb.mean().round(1).values)
print("结果维度:", gb.mean().dims)
same = total.assign_coords(total=total).groupby(
    total=BinGrouper(bins=bins, labels=["低", "中", "高"]))  # 用 Grouper 写同一件事
print("BinGrouper 人数:", same.count().values)

# %% 5. 多重分组：季节 × 时段
section("5. 多重分组")
temp_h = temp.assign_coords(hour=temp.time.dt.hour)  # 每个时刻是几点
part = BinGrouper(bins=[0, 6, 12, 18, 24], right=False, labels=["夜里", "上午", "下午", "晚上"])
grid = temp_h.groupby(season=UniqueGrouper(), hour=part).mean()
print(grid.dims, grid.shape)
print(grid.sel(city="Beijing", season=["春", "夏", "秋", "冬"]).round(1).to_pandas())

# %% 6. map 和分组算术（距平）
section("6. map 与距平")
rng = temp.groupby("season").map(value_range)  # 每组跑一次自己的函数
print(rng.dims, "北京各季节气温极差:",
      rng.sel(city="Beijing", season=["春", "夏", "秋", "冬"]).round(1).values)
q90 = temp.groupby("season").quantile(0.9, dim="time")  # 现成的方法也能直接接在后面
print("北京各季节 0.9 分位数:", q90.sel(city="Beijing", season=["春", "夏", "秋", "冬"]).values)
monthly = temp.groupby("time.month").mean()
anom = temp.groupby("time.month") - monthly  # 每个时刻减去它所在月份的平均
print(anom.dims, anom.shape)
check = anom.groupby("time.month").mean()  # 距平按月再平均，应该几乎是 0
print("距平的月平均最大绝对值:", float(abs(check).max()) < 1e-9)
t0 = {"city": "Beijing", "time": "2026-01-01 15:00"}
print("北京 1 月 1 日 15 点:", float(temp.sel(t0)), "1 月平均:",
      round(float(monthly.sel(city="Beijing", month=1)), 2), "距平:", round(float(anom.sel(t0)), 2))

# %% 7. 常见坑
section("7. 常见坑")
try:
    temp.groupby("seasons")  # 名字写错
except KeyError as err:
    print("名字写错:", repr(err))
try:
    temp.groupby("season", False)  # 第二个参数不能按位置传
except TypeError as err:
    print("位置参数:", err)
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    temp.groupby("season").mean(keepdims=True)  # keepdims 已弃用，会被忽略
print("keepdims:", caught[0].category.__name__, str(caught[0].message)[:60])
print("use_flox:", xr.get_options()["use_flox"])  # 装了 flox 就自动用它加速
