# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 3 集：DataArray 解剖：数据、维度、坐标与属性

把一个 DataArray 拆开看：数据、维度名、坐标、属性、名字这五样东西；三种坐标（维度坐标、非维度坐标、
标量坐标）；坐标背后的索引；怎么增删坐标。数据是直接写出来的 2 个城市 × 4 个时刻的小气温表。

运行：在本文件夹里 ``uv run --with xarray python ep03_dataarray_anatomy.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 从裸数组开始
import numpy as np
import xarray as xr

small = np.array([[-6, -4, 2, 0], [2, 4, 10, 8]])
print(xr.DataArray(small))

# %% [2] 加上维度名
b = xr.DataArray(small, dims=("city", "hour"))
print(b)

# %% [3] 名字、形状、长度
print(b.dims)
print(b.shape)
print(b.sizes)
print(b.ndim)

# %% [4] 加上坐标
c = xr.DataArray(
    small,
    dims=("city", "hour"),
    coords={"city": ["Beijing", "Shanghai"], "hour": [0, 6, 12, 18]},
)
print(c)

# %% [5] 加上属性和名字：五样东西都齐了
da = xr.DataArray(
    small,
    dims=("city", "hour"),
    coords={"city": ["Beijing", "Shanghai"], "hour": [0, 6, 12, 18]},
    attrs={"units": "°C", "long_name": "气温"},
    name="temp",
)
print(da)

# %% [6] 取出数据
print(type(da.values))
print(type(da.data))
print(type(da.to_numpy()))
print(da.dtype)

# %% [7] 取出名字和属性
print(da.name)
print(da.attrs)
print(da.attrs["units"])

# %% [8] 坐标自己也是一个 DataArray
print(da.coords["city"])

# %% [9] 非维度坐标：每个城市的纬度
da2 = da.assign_coords(lat=("city", [39.9, 31.2]))
print(da2)
print("lat" in da.coords)

# %% [10] 标量坐标：只剩一个值
print(da2.sel(city="Beijing"))

# %% [11] 哪些坐标有索引
print(da2.xindexes)

# %% [12] 索引就是一张查找表
idx = da2.indexes["city"]
print(idx)
print(idx.get_loc("Shanghai"))

# %% [13] 没有索引的坐标也能选
print(da2.sel(lat=31.2).city.values)

# %% [14] 对齐只看有索引的坐标
da3 = da.assign_coords(lat=("city", [40.0, 31.2]))
total = da2 + da3
print(list(total.coords))
print(total.values)

# %% [15] 删掉坐标
print(list(da2.drop_vars("lat").coords))
no_city = da.drop_vars("city")
print(no_city)

# %% [16] 没有标签，就不能按名字选
try:
    no_city.sel(city="Beijing")
except KeyError as e:
    print(f"{type(e).__name__}: {e}")

# %% [17] 一套坐标，多处复用
co = xr.Coordinates({"city": ["Beijing", "Shanghai"], "hour": [0, 6, 12, 18]})
t1 = xr.DataArray(small, dims=("city", "hour"), coords=co)
t2 = xr.DataArray(small + 1, dims=("city", "hour"), coords=co)
print((t2 - t1).values)

# %% [18] 常见坑一：忘了接住结果
da.assign_coords(lat=("city", [39.9, 31.2]))
print(list(da.coords))

# %% [19] 常见坑二：坐标的长度不对
try:
    da.assign_coords(lat=("city", [39.9]))
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [20] 常见坑三：维度名的个数不对
try:
    xr.DataArray(small, dims=("city",))
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [21] 练一练
noon = da2.sel(hour=12)
print(noon)
