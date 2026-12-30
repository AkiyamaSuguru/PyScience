# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 22 集：扩展 xarray：accessor、pipe 与生态

给 xarray 加上自己的方法：先写普通函数，再把一组函数放进一个 accessor，像 .plot 那样用点号调
用；用 pipe 从左往右写一串处理；最后看两个现成的扩展，pint-xarray 和 cf-xarray。

在本文件夹里运行：
``uv run --with xarray --with pint-xarray --with cf-xarray python ep22_accessor.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 2 天，每天 4 个时刻
import numpy as np
import xarray as xr

da = xr.DataArray(
    [[-2.0, 1.0, 6.0, 3.0], [0.0, 2.0, 9.0, 4.0]],
    dims=("day", "hour"),
    coords={"day": [1, 2], "hour": [0, 6, 12, 18]},
    attrs={"units": "degC"},
)


# %% [2] 先写普通函数
def to_fahrenheit(x):
    """
    摄氏度换成华氏度。

    Parameters
    ----------
    x : xarray.DataArray
        单位是摄氏度的气温。

    Returns
    -------
    xarray.DataArray
        单位是华氏度的气温。
    """
    return (x * 9 / 5 + 32).assign_attrs(units="degF")

# %% [3] 用一下
f = to_fahrenheit(da)
print(f.values)
print(f.attrs)


# %% [4] 先认识类
class Counter:
    """
    一个会数数的小工具。

    Parameters
    ----------
    start : int
        从几开始数。
    """

    def __init__(self, start):
        self.value = start

    def add(self):
        """
        加 1。

        Returns
        -------
        int
            加完以后的数。
        """
        self.value = self.value + 1
        return self.value

# %% [5] 造两个，各数各的
a = Counter(0)
b = Counter(100)
print(a.add(), a.add(), b.add())


# %% [6] 写一个 accessor
@xr.register_dataarray_accessor("temp")
class TempAccessor:
    """
    气温专用的几个方法，用 da.temp 调用。

    Parameters
    ----------
    da : xarray.DataArray
        点号前面的那个数组，由 xarray 自动传进来。
    """

    def __init__(self, da):
        self.da = da

    def to_fahrenheit(self):
        """
        摄氏度换成华氏度。

        Returns
        -------
        xarray.DataArray
            单位是华氏度的气温。
        """
        return (self.da * 9 / 5 + 32).assign_attrs(units="degF")

    def daily_range(self):
        """
        一天里最高减最低。

        Returns
        -------
        xarray.DataArray
            沿 hour 的最大值减最小值。
        """
        return self.da.max("hour") - self.da.min("hour")

    def hot_days(self, limit=5):
        """
        最高气温超过门槛的天数。

        Parameters
        ----------
        limit : float, optional
            门槛，默认 5 度。

        Returns
        -------
        xarray.DataArray
            天数。
        """
        return (self.da.max("hour") > limit).sum("day")

# %% [7] 像自带的方法一样用
print(da.temp.to_fahrenheit().values)
print(da.temp.daily_range().values)
print(int(da.temp.hot_days()), int(da.temp.hot_days(limit=8)))

# %% [8] 同一个数组，工具箱只建一次
print(type(da.temp).__name__)
print(da.temp is da.temp)

# %% [9] 多一个城市，不用改
two = xr.concat([da, da + 10], dim="city", join="exact")
two = two.assign_coords(city=["Beijing", "Shanghai"])
print(two.temp.daily_range().to_pandas())
print(two.temp.hot_days(limit=8).to_series())


# %% [10] 给 Dataset 也做一个
@xr.register_dataset_accessor("weather")
class WeatherAccessor:
    """
    天气数据专用，用 ds.weather 调用。

    Parameters
    ----------
    ds : xarray.Dataset
        必须有 temp 和 rain 两个变量。
    """

    def __init__(self, ds):
        if "temp" not in ds or "rain" not in ds:
            raise AttributeError("需要 temp 和 rain 两个变量")
        self.ds = ds

    def summary(self):
        """
        平均气温和总降水。

        Returns
        -------
        xarray.Dataset
            变量 temp 是平均，rain 是总和。
        """
        return xr.Dataset({"temp": self.ds.temp.mean(), "rain": self.ds.rain.sum()})

# %% [11] 用一下
ds2 = xr.Dataset({"temp": ("day", [3.0, 5.0, 4.0]), "rain": ("day", [0.0, 6.0, 2.0])})
print(ds2.weather.summary())

# %% [12] 少一个变量
try:
    ds2.drop_vars("rain").weather.summary()
except RuntimeError as e:
    print(f"{type(e).__name__}: {e}")


# %% [13] 从里往外读，和从左往右读
def first_days(x, n):
    """
    取前 n 天。

    Parameters
    ----------
    x : xarray.DataArray
        带有 day 维度的数据。
    n : int
        取几天。

    Returns
    -------
    xarray.DataArray
        前 n 天的数据。
    """
    return x.isel(day=slice(0, n))

# %% [14] 用 pipe 串起来
print(to_fahrenheit(first_days(da, 1)).values)
print(da.pipe(first_days, 1).pipe(to_fahrenheit).values)

# %% [15] pint-xarray：带着单位计算
import pint_xarray  # noqa: F401

q = da.pint.quantify("degC")
print(q.pint.units)
print(q.pint.to("degF").pint.dequantify().values)

# %% [16] 两个摄氏温度相加
try:
    q + q
except Exception as e:
    print(f"{type(e).__name__}: {e}")

# %% [17] 两个摄氏温度相减
print((q.max("hour") - q.min("hour")).pint.units)

# %% [18] 单位不合理，就报错
try:
    length = xr.DataArray([1.0, 2.0], dims="p").pint.quantify("m")
    weight = xr.DataArray([3.0, 4.0], dims="p").pint.quantify("kg")
    length + weight
except Exception as e:
    print(f"{type(e).__name__}: {e}")

# %% [19] 合理的运算，单位自动变
seconds = xr.DataArray([2.0, 4.0], dims="p").pint.quantify("s")
print((length / seconds).pint.units)

# %% [20] cf-xarray：按标准名找变量
import cf_xarray  # noqa: F401

ds = xr.Dataset({"t2m": da.assign_attrs(standard_name="air_temperature")})
print(ds.cf["air_temperature"].name)

# %% [21] 没有登记过的名字
try:
    print(da.wind)
except AttributeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [22] 同一个名字登记两次
again = xr.register_dataarray_accessor("temp")(TempAccessor)

# %% [23] 想用继承代替
try:
    class MyArray(xr.DataArray):
        """想在 DataArray 上直接加方法。"""
except AttributeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [24] 练一练
print(da.temp.to_fahrenheit().temp.daily_range().values)
print(np.array([8.0, 9.0]) * 9 / 5)
