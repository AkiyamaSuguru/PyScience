# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 4 集：Dataset：共享坐标的变量容器

Dataset：把气温和湿度两个变量放进同一个容器，共用一套坐标。取变量、一次操作所有变量、增删改名、
把变量叠成一个数组，以及和版本有关的两个坑。数据是直接写出来的 2 个城市 × 4 个时刻的小表。

运行：在本文件夹里 ``uv run --with xarray python ep04_dataset.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 同样的城市和时刻，两份数据
import numpy as np
import xarray as xr

temp = np.array([[-6, -4, 2, 0], [2, 4, 10, 8]])
hum = np.array([[40, 35, 25, 30], [80, 75, 60, 70]])

# %% [2] 建一个 Dataset
ds = xr.Dataset(
    data_vars={
        "temp": (("city", "hour"), temp, {"units": "°C", "long_name": "气温"}),
        "humidity": (("city", "hour"), hum, {"units": "%", "long_name": "相对湿度"}),
    },
    coords={"city": ["Beijing", "Shanghai"], "hour": [0, 6, 12, 18]},
    attrs={"title": "两个城市的小天气表"},
)
print(ds)

# %% [3] 像字典一样取变量
print(ds["temp"])

# %% [4] 点号也能取
print(ds.temp.equals(ds["temp"]))
print(type(ds["temp"]).__name__)
print(type(ds[["temp"]]).__name__)

# %% [5] 名字和方法重名时，点号取到的是方法
clash = ds.rename(temp="mean")
print(type(clash.mean).__name__)
print(clash["mean"].values)

# %% [6] 有哪些数据变量，有哪些坐标
print(list(ds.data_vars))
print(list(ds.coords))
print(ds.sizes)

# %% [7] 一次选，两个变量一起选
print(ds.sel(city="Shanghai"))

# %% [8] 一次平均，两个变量一起算
avg = ds.mean("hour")
print(avg["temp"].values)
print(avg["humidity"].values)

# %% [9] 逐个查看每个变量的单位
for name, var in ds.data_vars.items():
    print(name, var.attrs["long_name"], var.attrs["units"])

# %% [10] 加一个只跟城市有关的变量
ds2 = ds.assign(elevation=("city", [44, 4]))
print(ds2)

# %% [11] elevation 没有 hour，平均时原样保留
print(ds2.mean("hour").elevation.values)

# %% [12] 用等号直接加：会改原来的 Dataset
ds2["feels"] = ds2["temp"] - 2
print(list(ds2.data_vars))
print(ds2["feels"].values)

# %% [13] 删除和改名
print(list(ds2.drop_vars("humidity").data_vars))
print(list(ds.rename(temp="temperature").data_vars))
print(list(ds.data_vars))

# %% [14] 把变量叠成一个 DataArray
arr = ds.to_dataarray()
print(arr)

# %% [15] 取回一层，或者还原成 Dataset
print(arr.sel(variable="humidity").values)
print(list(arr.to_dataset("variable").data_vars))

# %% [16] 版本注意一：查长度用 sizes
print(ds.dims["city"])

# %% [17] 推荐的写法
print(ds.sizes["city"])

# %% [18] 版本注意二：to_array 已经改名
old = ds.to_array()

# %% [19] 常见坑：不能用点号新建变量
try:
    ds.wind = 3
except AttributeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [20] 练一练
hot = ds.assign(is_warm=ds["temp"] > 0)
print(hot["is_warm"].values)
