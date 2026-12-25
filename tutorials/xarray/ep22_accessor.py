# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 22 集：扩展 xarray（自定义 accessor、.pipe() 与生态）

把常用操作挂到 xarray 对象上，像内置方法一样用点号调用：
    @xr.register_dataarray_accessor("temp")      给 DataArray 加一个 .temp
    class TempAccessor:
        def __init__(self, xarray_obj): ...      xarray 第一次访问 da.temp 时调用
        def to_fahrenheit(self): ...             之后 da.temp.to_fahrenheit()
    @xr.register_dataset_accessor("weather")     给 Dataset 加一个 .weather
    da.pipe(func, 参数)                          把 func(da, 参数) 写成从左往右的链

还演示两个常用扩展：pint-xarray（单位）、cf_xarray（按 CF 标准名找变量）。

运行（在本文件所在的文件夹里）：
    uv run --with xarray --with pint-xarray --with cf_xarray python ep22_accessor.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import warnings

import xarray as xr
from pyscience_xr_data import make_temps, make_weather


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


def to_fahrenheit(da):
    """
    普通函数版本：摄氏度换算成华氏度，并把单位改成 °F。

    Parameters
    ----------
    da : xarray.DataArray
        单位为 °C 的气温。

    Returns
    -------
    xarray.DataArray
        单位为 °F 的气温，坐标不变。
    """
    return (da * 9 / 5 + 32).assign_attrs(units="°F")


@xr.register_dataarray_accessor("temp")
class TempAccessor:
    """
    气温工具箱：注册以后，任何 DataArray 都能用 da.temp.方法名() 调用。

    Parameters
    ----------
    xarray_obj : xarray.DataArray
        点号前面的那个 DataArray，由 xarray 自动传进来。
    """

    def __init__(self, xarray_obj):
        """
        保存点号前面的那个 DataArray，后面的方法都对它操作。

        Parameters
        ----------
        xarray_obj : xarray.DataArray
            点号前面的 DataArray。

        Returns
        -------
        None
        """
        self._obj = xarray_obj

    def to_fahrenheit(self):
        """
        摄氏度换算成华氏度：F = C × 9/5 + 32，单位改成 °F。

        Returns
        -------
        xarray.DataArray
            单位为 °F 的气温。
        """
        return (self._obj * 9 / 5 + 32).assign_attrs(units="°F")

    def daily_range(self):
        """
        每天的日较差：一天里最高温减最低温（沿 hour 维度）。

        Returns
        -------
        xarray.DataArray
            少了 hour 维度的日较差。
        """
        da = self._obj
        return (da.max("hour") - da.min("hour")).rename("daily_range")

    def hot_days(self, threshold=10.0):
        """
        每个城市有几天的最高温超过 threshold。

        Parameters
        ----------
        threshold : float
            温度门槛，单位和数据相同，默认 10。

        Returns
        -------
        xarray.DataArray
            少了 day 和 hour 两个维度，值是天数。
        """
        return (self._obj.max("hour") > threshold).sum("day")

    def hottest_hour(self):
        """
        一天里最热的是几点：沿 hour 找最大值所在的坐标（idxmax）。

        Returns
        -------
        xarray.DataArray
            少了 hour 维度，值是最热的那个小时。
        """
        return self._obj.idxmax("hour")


@xr.register_dataset_accessor("weather")
class WeatherAccessor:
    """
    天气数据工具箱：注册以后，任何 Dataset 都能用 ds.weather.方法名() 调用。

    Parameters
    ----------
    xarray_obj : xarray.Dataset
        点号前面的那个 Dataset，由 xarray 自动传进来。
    """

    def __init__(self, xarray_obj):
        """
        保存点号前面的那个 Dataset。

        Parameters
        ----------
        xarray_obj : xarray.Dataset
            点号前面的 Dataset，需要有 temperature 和 precipitation 两个变量。

        Returns
        -------
        None
        """
        self._obj = xarray_obj

    def summary(self):
        """
        每个城市的全年概况：平均气温和总降水量。

        Returns
        -------
        xarray.Dataset
            两个变量：mean_temp（°C）和 total_precip（mm），维度只剩 city。
        """
        ds = self._obj
        return xr.Dataset({"mean_temp": ds["temperature"].mean("time").round(1),
                           "total_precip": ds["precipitation"].sum("time").round(0).astype(int)})


def pick_city(da, city):
    """
    选出一个城市。

    Parameters
    ----------
    da : xarray.DataArray
        有 city 维度的数据。
    city : str
        城市名，例如 "Harbin"。

    Returns
    -------
    xarray.DataArray
        只剩这个城市的数据。
    """
    return da.sel(city=city)


def first_days(da, n=7):
    """
    取前 n 天。

    Parameters
    ----------
    da : xarray.DataArray
        有 day 维度的数据。
    n : int
        取几天，默认 7。

    Returns
    -------
    xarray.DataArray
        只剩前 n 天。
    """
    return da.isel(day=slice(0, n))


# %% 1. 先看普通函数
section("1. 普通函数")
small = xr.DataArray([[-2.0, 1.0, 6.0, 3.0], [0.0, 4.0, 9.0, 5.0]], dims=("day", "hour"),
                     coords={"day": [1, 2], "hour": [0, 6, 12, 18]},
                     attrs={"units": "°C"}, name="temperature")
print(to_fahrenheit(small).values, to_fahrenheit(small).attrs)

# %% 2. 自己写的 accessor
section("2. accessor")
f_small = small.temp.to_fahrenheit()
print("to_fahrenheit:", f_small.values.tolist(), f_small.attrs)
print("daily_range:", small.temp.daily_range().values.tolist())
print("hottest_hour:", small.temp.hottest_hour().values.tolist())
print("同一个对象，accessor 只建一次:", small.temp is small.temp)
print("accessor 的类型:", type(small.temp).__name__)

# %% 3. 正常大小
section("3. 正常大小")
temps = make_temps()  # (city: 4, day: 31, hour: 24)
rng = temps.temp.daily_range()
print("日较差:", rng.dims, rng.shape)
print("每个城市平均日较差:", rng.mean("day").round(1).values.tolist())
hot = temps.mean("day").temp.hottest_hour()  # 先平均成典型的一天，再找最热的小时
print("典型一天里最热的是几点:", dict(zip(hot.city.values.tolist(), hot.values.tolist())))
print("北京 1 月 1 日 12 点:", float(temps.sel(city="Beijing", day=1, hour=12)), "°C →",
      round(float(temps.temp.to_fahrenheit().sel(city="Beijing", day=1, hour=12)), 2), "°F")

# %% 3b. 方法带参数、连着用
section("3b. 带参数、连着用")
print("最高温超过 10 °C 的天数:", temps.temp.hot_days().values.tolist())
print("最高温超过 20 °C 的天数:", temps.temp.hot_days(threshold=20).values.tolist())
bj_c = temps.temp.daily_range().sel(city="Beijing").mean()
bj_f = temps.temp.to_fahrenheit().temp.daily_range()  # 返回的还是 DataArray，能接着点 temp
bj_f = bj_f.sel(city="Beijing").mean()
print("北京平均日较差:", round(float(bj_c), 1), "°C =", round(float(bj_f), 1), "°F")

# %% 4. Dataset 的 accessor
section("4. Dataset accessor")
weather = make_weather()  # (time: 8760, city: 4)
print(weather.weather.summary())

# %% 5. .pipe()：从左往右读
section("5. pipe")
nested = first_days(pick_city(temps, "Harbin"), n=3).temp.daily_range()  # 嵌套：从里往外读
piped = temps.pipe(pick_city, "Harbin").pipe(first_days, n=3).temp.daily_range()
print("嵌套:", nested.values.round(1).tolist())
print("pipe:", piped.values.round(1).tolist())
print("结果一样:", bool((nested == piped).all()))

# %% 6. 生态：pint-xarray 和 cf_xarray
section("6. pint-xarray")
import pint_xarray  # noqa: E402,F401  导入后 DataArray 就多了 .pint

q = temps.pint.quantify("degC")  # 把数字变成“带单位的量”
print("单位:", q.pint.units)
f = q.pint.to("degF")  # 单位换算由 pint 负责
bj = f.sel(city="Beijing", day=1, hour=12)
print("北京 1 月 1 日 12 点:", round(float(bj.pint.magnitude), 2), f.pint.units)
print("最高减最低的单位:", (q.max("hour") - q.min("hour")).pint.units)
try:
    _ = q + q  # 两个摄氏温度相加，pint 认为没有意义
except Exception as err:
    print("两个摄氏温度相加:", type(err).__name__)
try:
    q.pint.to("m")  # 温度换成米
except Exception as err:
    print("温度换成米:", type(err).__name__, str(err).split(" (")[0])

section("6. cf_xarray")
import cf_xarray  # noqa: E402,F401  导入后 Dataset 就多了 .cf

ds = weather.copy()
temp = ds["temperature"]  # 取出来的变量和 ds 里的共用同一份 attrs
temp.attrs["standard_name"] = "air_temperature"  # CF 约定里的标准名
print("按标准名找到的变量:", ds.cf["air_temperature"].name)
print("标准名列表:", ds.cf.standard_names)

# %% 7. 常见坑
section("7. 常见坑")
try:
    _ = temps.wind  # 没有注册过的名字
except AttributeError as err:
    print("没注册: AttributeError:", err)


@xr.register_dataarray_accessor("strict")
class StrictAccessor:
    """
    只接受单位为 °C 的数据；单位不对时在 __init__ 里报错。

    Parameters
    ----------
    xarray_obj : xarray.DataArray
        点号前面的 DataArray。
    """

    def __init__(self, xarray_obj):
        """
        检查单位，不是 °C 就报错。

        Parameters
        ----------
        xarray_obj : xarray.DataArray
            点号前面的 DataArray。

        Returns
        -------
        None
        """
        if xarray_obj.attrs.get("units") != "°C":
            raise AttributeError("只接受单位为 °C 的数据")
        self._obj = xarray_obj


try:
    _ = xr.DataArray([1.0, 2.0]).strict  # 没有单位
except RuntimeError as err:
    print("__init__ 里报 AttributeError → 变成 RuntimeError:", err)
    print("  原因:", err.__cause__)

with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")

    @xr.register_dataarray_accessor("T")  # T 是内置的转置属性
    class Clash:
        """和内置属性重名的 accessor，只用来演示警告。"""

        def __init__(self, xarray_obj):
            self._obj = xarray_obj

print("和内置属性重名:", type(caught[0].message).__name__)
print("  ", str(caught[0].message).split(" for type")[0], "...")

try:
    class MyDataArray(xr.DataArray):  # 继承 DataArray，但没写 __slots__
        pass
except AttributeError as err:
    print("继承不写 __slots__: AttributeError:", err)
