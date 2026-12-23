# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 6 集：索引四件套 —— isel、sel、loc 与 []

两种“找数据”的方式：
    按位置（第几个）：isel(维度名=位置)、方括号 da[...]
    按标签（坐标值）：sel(维度名=标签)、da.loc[...]
isel 和 sel 写维度名，不用记维度顺序；[] 和 loc 按维度顺序写，和 NumPy、pandas 一样。

本集先用一个能整个看清的小数组（2 个城市 × 4 个时刻）演示，
再换成第 1 集的气温数据 temps（4 个城市 × 31 天 × 24 小时）。

运行（在本文件所在的文件夹里）：
    uv run --with xarray python ep06_indexing.py
或者装好 xarray 之后：
    python ep06_indexing.py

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


# %% 1. 小数组：北京、上海 × 0、6、12、18 点
section("1. 小数组")
da = xr.DataArray(
    np.array([[-6, -4, 2, 0],
              [2, 4, 10, 8]]),
    dims=("city", "hour"),
    coords={"city": ["Beijing", "Shanghai"], "hour": [0, 6, 12, 18]},
    name="temp",
)
print(da)

# %% 2. 按位置：isel 和 []
section("2. 按位置")
print("da.isel(city=1)        :", da.isel(city=1).values)  # city 这一维的第 1 个（从 0 数）
print("da[1]                  :", da[1].values)  # 方括号：第 0 轴的第 1 个，和 NumPy 一样
print("da.isel(city=0, hour=2):", da.isel(city=0, hour=2).values)  # 两个维度一起写
print("da[0, 2]               :", da[0, 2].values)  # 方括号要按维度顺序写

# %% 3. 按标签：sel 和 loc
section("3. 按标签")
print('da.sel(city="Shanghai")        :', da.sel(city="Shanghai").values)
print('da.loc["Shanghai"]             :', da.loc["Shanghai"].values)  # loc：按维度顺序写标签
print('da.sel(city="Beijing", hour=12):', da.sel(city="Beijing", hour=12).values)
print('da.loc["Beijing", 12]          :', da.loc["Beijing", 12].values)
print("用字典一次写多个维度          :", da.sel({"city": "Beijing", "hour": 12}).values)

# %% 4. 切片和列表
section("4. 切片和列表")
by_label = da.sel(hour=slice(6, 12))  # 标签切片：两端都包含
by_pos = da.isel(hour=slice(1, 3))  # 位置切片：不含末端
print("sel(hour=slice(6, 12)) 的 hour :", by_label.hour.values)
print("isel(hour=slice(1, 3)) 的 hour :", by_pos.hour.values)
print("sel(hour=[0, 12])              :")
print(da.sel(hour=[0, 12]).values)  # 列表：挑出几个标签

# %% 5. 最近邻：method="nearest" 和 tolerance
section("5. 最近邻")
try:
    da.sel(hour=14.5)  # 没有 14 点半这个标签
except KeyError as err:
    print("KeyError:", err)
near = da.sel(hour=14.5, method="nearest")  # 离 14.5 最近的标签：12（差 2.5）
print('sel(hour=14.5, method="nearest") 的 hour:', near.hour.values)
print('sel(hour=100, method="nearest") 的 hour :', da.sel(hour=100, method="nearest").hour.values)
print("加 tolerance=3:", da.sel(hour=14.5, method="nearest", tolerance=3).hour.values)
try:
    da.sel(hour=100, method="nearest", tolerance=3)  # 最近的 18 点也差 82 小时
except KeyError as err:
    print("hour=100, tolerance=3 时 KeyError:", err)


# %% 6. 换成正常大小的数据：temps
section("6. temps")
temps = make_temps()
print("temps.dims:", temps.dims, temps.shape)
sh = temps.sel(city="Shanghai")  # 上海的全部数据
print("上海:", sh.dims, sh.shape)
mid = temps.sel(day=slice(10, 20))  # 1 月 10 日到 20 日，两端都包含
print("10 日到 20 日:", mid.sizes["day"], "天")
print("同样的位置切片 isel(day=slice(9, 20)):", temps.isel(day=slice(9, 20)).sizes["day"], "天")
afternoon = temps.sel(city="Harbin", day=1, hour=slice(12, 18))  # 哈尔滨 1 月 1 日下午
print("哈尔滨 1 月 1 日 12–18 点:", afternoon.values)

# %% 7. 常见坑：降序的坐标
section("7. 降序坐标")
rev = da.sortby("hour", ascending=False)  # 把 hour 排成 18、12、6、0
print("rev.hour             :", rev.hour.values)
print("sel(hour=slice(6, 12)):", rev.sel(hour=slice(6, 12)).hour.values)  # 空的！
print("sel(hour=slice(12, 6)):", rev.sel(hour=slice(12, 6)).hour.values)  # 降序坐标要写降序切片
