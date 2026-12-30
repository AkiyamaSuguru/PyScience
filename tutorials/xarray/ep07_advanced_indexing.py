# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 7 集：高级索引与掩码：逐点取值、where 与 query

两件事：一次取出好几个不相干的点（向量化索引）；按条件留下或替换数据（掩码、where、isin、
query）。数据是直接写出来的 3 个城市 × 4 个时刻的小气温表。

在本文件夹里运行：
``uv run --with xarray python ep07_advanced_indexing.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 小气温表：3 个城市 × 4 个时刻
import xarray as xr

da = xr.DataArray(
    [[-6, -4, 2, 0], [2, 4, 10, 8], [12, 14, 20, 17]],
    dims=("city", "hour"),
    coords={"city": ["Beijing", "Shanghai", "Guangzhou"], "hour": [0, 6, 12, 18]},
    name="temp",
)
print(da.to_pandas())

# %% [2] 两个列表：取出的是一块
print(da.sel(city=["Beijing", "Shanghai"], hour=[6, 12]).to_pandas())

# %% [3] NumPy 的两个列表：逐个配对
print(da.values[[0, 1], [1, 2]])

# %% [4] xarray 逐点取：两个索引用同一个新维度
city_i = xr.DataArray(["Beijing", "Shanghai", "Guangzhou"], dims="point")
hour_i = xr.DataArray([6, 12, 0], dims="point")
picked = da.sel(city=city_i, hour=hour_i)
print(picked)

# %% [5] 两个索引要一样长
try:
    short = xr.DataArray([6, 12], dims="point")
    da.sel(city=city_i, hour=short)
except IndexError as e:
    print(f"{type(e).__name__}: {e}")

# %% [6] 按位置逐点取也一样
i = xr.DataArray([0, 1, 2], dims="point")
j = xr.DataArray([1, 2, 0], dims="point")
print(da.isel(city=i, hour=j).values)

# %% [7] 只给一个方向逐点
hot = da.idxmax("hour")
print(hot.values)
print(da.sel(hour=hot).values)

# %% [8] 三维数据：没有参与的维度原样保留
temps = xr.DataArray(
    [
        [[-6.2, -7.5, 0.9, -2.8], [-6.3, -8.0, 1.5, -2.1], [-4.8, -6.1, 2.7, -0.9]],
        [[2.1, 1.4, 8.6, 5.2], [2.8, 2.0, 9.3, 5.9], [1.5, 0.9, 7.8, 4.6]],
    ],
    dims=("city", "day", "hour"),
    coords={"city": ["Beijing", "Shanghai"], "day": [1, 2, 3], "hour": [0, 6, 12, 18]},
)

# %% [9] 出差路线：1 日在北京，2 日、3 日在上海
where_city = xr.DataArray(["Beijing", "Shanghai", "Shanghai"], dims="trip")
which_day = xr.DataArray([1, 2, 3], dims="trip")
trip = temps.sel(city=where_city, day=which_day)
print(trip.sizes)
print(trip.values)

# %% [10] 一维的条件，套在三维数据上
cold_day = temps.min("hour") < 1
print(cold_day.values)
print(temps.where(cold_day, drop=True).sizes)

# %% [11] 掩码：每个格子问一次“是不是”
mask = da >= 0
print(mask.to_pandas())
print(int(mask.sum()))

# %% [12] where：留下满足条件的
print(da.where(da >= 0).to_pandas())

# %% [13] 不满足的换成别的数
print(da.where(da >= 0, 0).to_pandas())
print(da.where(da >= 0).dtype, da.where(da >= 0, 0).dtype)

# %% [14] 整行整列都空的去掉
print(da.where(da < 0, drop=True).to_pandas())

# %% [15] 只要有一个满足，整行整列就留着
print(da.where(da > 5, drop=True).to_pandas())

# %% [16] 三选一：条件、是、否
print(xr.where(da < 5, "冷", "暖").to_pandas())

# %% [17] 组合条件：每个条件加括号
print(da.where((da > 0) & (da < 10)).to_pandas())

# %% [18] 用 and 会报错
try:
    da.where((da > 0) and (da < 10))
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [19] 条件里也可以用坐标
print(da.where(da.hour >= 12, drop=True).to_pandas())

# %% [20] 一维掩码可以直接放进 sel
print(da.sel(hour=da.hour > 6).hour.values)

# %% [21] 是不是名单里的一个
south = da.city.isin(["Shanghai", "Guangzhou"])
print(south.values)
print(da.sel(city=south).city.values)

# %% [22] query：把条件写成一句话
print(da.to_dataset().query(hour="hour > 6").hour.values)

# %% [23] 常见坑：where 之后再统计
cold = da.where(da < 0)
print(float(cold.mean()), int(cold.count()), cold.size)

# %% [24] 按条件改值
fixed = xr.where(da > 18, 18, da)
print(fixed.sel(city="Guangzhou").values)

# %% [25] 练一练
print(da.where(da.city != "Beijing", drop=True).max("hour").values)
print((da > 5).sum("hour").values)
