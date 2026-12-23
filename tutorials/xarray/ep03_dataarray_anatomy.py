# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 3 集：DataArray 解剖 —— 数据、维度、坐标与属性

一个 DataArray 由五样东西组成：
    data   —— 数据本身，底下就是一个 NumPy 数组
    dims   —— 每个轴的名字
    coords —— 坐标，每个位置的标签（还分维度坐标、非维度坐标、标量坐标三种）
    attrs  —— 属性，一个普通字典，记单位、说明
    name   —— 这个数组的名字

本集先用一个能整个看清的小数组（2 个城市 × 4 个时刻）从零一层层搭出 DataArray，
再换成第 1 集的气温数据 temps（4 个城市 × 31 天 × 24 小时）。

运行（在本文件所在的文件夹里）：
    uv run --with xarray python ep03_dataarray_anatomy.py
或者装好 xarray 之后：
    python ep03_dataarray_anatomy.py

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


# %% 1. 只有数据：维度名是自动起的 dim_0、dim_1
section("1. 只有数据")
small = np.array([[-6, -4, 2, 0],
                  [2, 4, 10, 8]])  # 北京、上海在 0、6、12、18 点的气温（°C），虚构
a = xr.DataArray(small)
print(a)

# %% 2. 加上维度名 dims
section("2. 加上 dims")
b = xr.DataArray(small, dims=("city", "hour"))  # 按轴的顺序起名：第 0 轴 city，第 1 轴 hour
print(b)
print("b.dims :", b.dims)  # 维度名，按顺序
print("b.shape:", b.shape)  # 每个轴的长度，按顺序（和 NumPy 一样）
print("b.sizes:", b.sizes)  # 每个维度的长度，按名字查；Frozen 表示只读
print("b.ndim :", b.ndim)  # 一共几个维度

# %% 3. 加上坐标 coords
section("3. 加上 coords")
c = xr.DataArray(
    small,
    dims=("city", "hour"),
    # 键是维度名，值是这一维每个位置的标签
    coords={"city": ["Beijing", "Shanghai"], "hour": [0, 6, 12, 18]},
)
print(c)

# %% 4. 加上属性 attrs 和名字 name：一个完整的 DataArray
section("4. 加上 attrs 和 name")
da = xr.DataArray(
    small,
    dims=("city", "hour"),
    coords={"city": ["Beijing", "Shanghai"], "hour": [0, 6, 12, 18]},
    attrs={"units": "°C", "long_name": "气温"},  # 属性：普通字典
    name="temp",  # 名字
)
print(da)

# %% 5. 把五样东西一样一样取出来
section("5. 取出各个部分")
print("type(da.values)     :", type(da.values))  # 底下的 NumPy 数组
# .data：原样的数组（这里也是 NumPy；用 Dask 时不一样，第 20 集讲）
print("type(da.data)       :", type(da.data))
print("type(da.to_numpy()) :", type(da.to_numpy()))  # 明确要一个 NumPy 数组
print("da.name             :", da.name)
print("da.attrs            :", da.attrs)
print('da.attrs["units"]   :', da.attrs["units"])
print(da.coords["city"])  # 坐标本身也是一个 DataArray

# %% 6. 三种坐标：维度坐标、非维度坐标、标量坐标
section("6. 非维度坐标 lat")
da2 = da.assign_coords(lat=("city", [39.9, 31.2]))  # (沿哪个维度, 数值)：每个城市的纬度
print(da2)
print('"lat" in da.coords :', "lat" in da.coords)  # assign_coords 返回新数组，原来的 da 不变

section("6b. 标量坐标")
bj = da2.sel(city="Beijing")  # 选出北京：city 这一维没了，只剩一个值
print(bj)

# %% 7. 坐标背后的索引
section("7. 索引")
print(da2.xindexes)  # 带 * 号的坐标才有索引；lat 没有
print(da2.indexes["city"])  # 取出 city 的索引：就是一个 pandas Index
# 2026.12.0 里，sel 也能用没有索引的一维坐标：临时建一个索引来查
print(da2.sel(lat=31.2).city.values)

section("7b. 对齐只看索引")
da3 = da.assign_coords(lat=("city", [40.0, 31.2]))  # 同样的城市，北京纬度写成了 40.0
s = da2 + da3  # 按 city 索引对齐后相加；两边 lat 不一样，结果里就不保留 lat
print(s)

# %% 8. 增删坐标
section("8. drop_vars")
print(da2.drop_vars("lat"))  # 删掉非维度坐标 lat
print(da.drop_vars("city"))  # 删掉维度坐标 city：维度还在，但没有标签了

section("8b. xr.Coordinates：一套坐标，多处复用")
co = xr.Coordinates({"city": ["Beijing", "Shanghai"], "hour": [0, 6, 12, 18]})
print(co)
print(co.xindexes)  # 建好时就带着索引
t1 = xr.DataArray(small, dims=("city", "hour"), coords=co, name="temp")
t2 = xr.DataArray(small + 1, dims=("city", "hour"), coords=co, name="temp_plus1")
print("t1.city.values:", t1.city.values, " t2.city.values:", t2.city.values)

# %% 9. 常见坑：坐标的长度要和维度一样长
section("9. 常见坑")
try:
    da.assign_coords(lat=("city", [39.9]))  # city 有 2 个，纬度只给了 1 个
except ValueError as err:  # 报的是 AlignmentError，它是 ValueError 的子类
    print(type(err).__name__, ":", err)
try:
    xr.DataArray(small, dims=("city",))  # 数据是 2 维，dims 只给了 1 个名字
except ValueError as err:
    print(type(err).__name__, ":", err)

# %% 10. 换成正常大小的数据：temps
section("10. temps")
temps = make_temps()
print(temps)
temps2 = temps.assign_coords(lat=("city", [39.9, 31.2, 23.1, 45.8]))  # 4 个城市的纬度
one = temps2.sel(city="Beijing", day=1)  # 北京 1 月 1 日
print(one)
print("one.dims:", one.dims, " one.shape:", one.shape)
