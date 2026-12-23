# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 4 集：Dataset —— 共享坐标的变量容器

Dataset 可以先理解成“共用一套坐标的一组 DataArray”，用起来像一个字典：
    键   —— 变量名，例如 "temp"、"humidity"
    值   —— 一个 DataArray，带着自己的维度、数据和属性
所有变量共用 coords 里的坐标；每个变量可以只用其中的一部分维度。

本集先用一个能整个看清的小例子（2 个城市 × 4 个时刻，气温和湿度两个变量），
再换成 4 个城市 2026 年全年逐小时的天气数据 weather。

运行（在本文件所在的文件夹里）：
    uv run --with xarray python ep04_dataset.py
或者装好 xarray 之后：
    python ep04_dataset.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import warnings

import numpy as np
import xarray as xr
from pyscience_xr_data import make_weather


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


# %% 1. 建一个 Dataset：两个变量共用一套坐标
section("1. 建一个 Dataset")
temp = np.array([[-6, -4, 2, 0],
                 [2, 4, 10, 8]])  # 气温（°C），北京、上海 × 0、6、12、18 点，虚构
hum = np.array([[40, 35, 25, 30],
                [80, 75, 60, 70]])  # 相对湿度（%），同样的城市和时刻，虚构
ds = xr.Dataset(
    # 每个变量写成：变量名: (维度名, 数据, 属性)
    data_vars={
        "temp": (("city", "hour"), temp, {"units": "°C", "long_name": "气温"}),
        "humidity": (("city", "hour"), hum, {"units": "%", "long_name": "相对湿度"}),
    },
    coords={"city": ["Beijing", "Shanghai"], "hour": [0, 6, 12, 18]},  # 所有变量共用
    attrs={"title": "两个城市的小天气表"},  # 整个 Dataset 的属性
)
print(ds)

# %% 2. 像字典一样取变量
section("2. 取变量")
print(ds["temp"])  # 方括号 + 变量名：取出一个 DataArray，带着自己的属性
print("ds.temp 和 ds['temp'] 一样:", ds.temp.equals(ds["temp"]))  # 也可以用点号
print("数据变量:", list(ds.data_vars))
print("坐标    :", list(ds.coords))

# %% 3. 一次操作所有变量
section("3. 一次操作所有变量")
print(ds.sel(city="Shanghai"))  # 一次 sel，两个变量一起选
print(ds.mean("hour"))  # 一次 mean，两个变量一起按 hour 平均

# %% 4. 增、删、改名：都返回新的 Dataset
section("4. assign / drop_vars / rename")
ds2 = ds.assign(elevation=("city", [44.0, 4.0]))  # 新变量：海拔，只沿 city 这一维
print(ds2)
print("elevation 的维度:", ds2["elevation"].dims, " temp 的维度:", ds2["temp"].dims)
print(ds2.mean("hour"))  # elevation 没有 hour 这一维，平均时原样保留
print("删掉 humidity:", list(ds2.drop_vars("humidity").data_vars))
print("temp 改名    :", list(ds.rename(temp="temperature").data_vars))
print("原来的 ds    :", list(ds.data_vars))  # 原来的 ds 没变

# %% 5. 换成正常大小的数据：weather
section("5. weather")
weather = make_weather()
print(weather)
print("weather.sizes:", weather.sizes)
for name, var in weather.data_vars.items():  # 逐个看变量的单位和中文名
    print(f"{name:14s} units={var.attrs['units']!r:6s} long_name={var.attrs['long_name']}")
print(weather.mean("time").round(1))  # 每个城市全年的平均值，三个变量一起算

# %% 6. to_dataarray：把所有变量叠成一个 DataArray
section("6. to_dataarray")
arr = ds.to_dataarray()  # 多出一个维度 variable，坐标是变量名
print(arr)
print(arr.sel(variable="humidity").values)

# %% 7. 常见坑与版本注意
section("7. 常见坑")
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    n_city = ds.dims["city"]  # 旧写法：现在会给出 FutureWarning
print("ds.dims['city'] =", n_city, "警告:", caught[0].category.__name__)
print("推荐 ds.sizes['city'] =", ds.sizes["city"])
print("ds.dims 当成集合用 :", sorted(ds.dims))  # 将来 ds.dims 只给维度名
print("2026.12.0 计算后属性默认保留:", (ds.temp + 1).attrs)
with xr.set_options(keep_attrs=False):  # 不想要属性时，可以临时关掉
    print("keep_attrs=False 时        :", (ds.temp + 1).attrs)
