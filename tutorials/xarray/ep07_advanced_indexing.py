# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 7 集：高级索引与掩码 —— 逐点取值、where、isin 与 query

两个列表一起选时，xarray 默认取“外积”（行列交叉的整块）；
想要“逐点”取值，就把索引器做成 DataArray，并给它们起一个共同的新维度名。
where 按条件保留或替换数值；isin 判断是否在一个列表里；query 用一句条件表达式筛选坐标。

本集先用一个能整个看清的小数组（3 个城市 × 4 个时刻）演示，
再换成第 1 集的气温数据 temps（4 个城市 × 31 天 × 24 小时）。

运行（在本文件所在的文件夹里）：
    uv run --with xarray python ep07_advanced_indexing.py
或者装好 xarray 之后：
    python ep07_advanced_indexing.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import numpy as np
import xarray as xr
from pyscience_xr_data import make_temps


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


# %% 1. 小数组：北京、上海、广州 × 0、6、12、18 点
section("1. 小数组")
da = xr.DataArray(
    np.array([[-6, -4, 2, 0],
              [2, 4, 10, 8],
              [12, 14, 20, 17]]),
    dims=("city", "hour"),
    coords={"city": ["Beijing", "Shanghai", "Guangzhou"], "hour": [0, 6, 12, 18]},
    name="temp",
)
print(da.values)

# %% 2. 外积 vs 逐点
section("2. 外积 vs 逐点")
outer = da.isel(city=[0, 1], hour=[1, 2])  # 两个列表：取行和列交叉的整块
print("xarray 两个列表（外积）:")
print(outer.values)
print("NumPy 两个列表（逐点）:", da.values[[0, 1], [1, 2]])

# %% 3. 逐点取值：索引器共用一个新维度 point
section("3. 逐点取值")
ci = xr.DataArray([0, 1], dims="point")  # 第几个城市
hi = xr.DataArray([1, 2], dims="point")  # 第几个时刻
print(da.isel(city=ci, hour=hi))
cities = xr.DataArray(["Beijing", "Shanghai", "Guangzhou"], dims="point")
hours = xr.DataArray([6, 12, 18], dims="point")
pts = da.sel(city=cities, hour=hours)  # 按标签逐点：北京 6 点、上海 12 点、广州 18 点
print("按标签逐点:", pts.values, pts.dims)

# %% 4. where：按条件保留或替换
section("4. where")
print(da.where(da >= 0))  # 条件不成立的位置变成 NaN，整数变成小数
print("da.where(da >= 0, 0):")
print(da.where(da >= 0, 0).values)  # 第二个参数：条件不成立时换成什么
print(da.where(da < 0, drop=True))  # drop=True：去掉整行或整列都不满足的部分
print(xr.where(da < 5, "cold", "warm").values)  # xr.where(条件, 成立时, 不成立时)

# %% 5. isin 和 query
section("5. isin 和 query")
day_hours = da.hour.isin([6, 12])  # hour 是不是 6 或 12
print("hour.isin([6, 12]):", day_hours.values)
print(da.query(hour="hour >= 6 and hour <= 12").hour.values)  # 用条件表达式筛选坐标

# %% 6. 换成正常大小的数据：temps
section("6. temps")
temps = make_temps()
cities = xr.DataArray(["Beijing", "Shanghai", "Guangzhou"], dims="point")
days = xr.DataArray([1, 2, 3], dims="point")
p = temps.sel(city=cities, day=days)  # 北京 1 号、上海 2 号、广州 3 号，各 24 小时
print("逐点取值:", p.dims, p.shape)
d1 = temps.sel(day=1)  # 1 月 1 日：4 个城市 × 24 小时
above = d1.where(d1 >= 0)  # 低于 0 °C 的设为 NaN
print("设为 NaN 的格子数:", int(above.isnull().sum()), "，类型:", above.dtype)
kept = d1.where(d1 >= 0, drop=True)  # 哈尔滨全天低于 0 °C，整行被去掉
print("drop=True 之后:", dict(kept.sizes), kept.city.values)
daytime = temps.query(hour="hour >= 6 and hour <= 18")  # 只要白天 6 点到 18 点
print("白天:", dict(daytime.sizes))
