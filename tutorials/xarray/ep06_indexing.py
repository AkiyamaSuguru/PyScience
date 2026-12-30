# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 6 集：索引四件套：isel、sel、loc 与 []

选数据的四种写法：isel 按位置、sel 按标签、[] 和 loc 按方向的顺序。切片时标签包含两端、位置
不包含末端； method="nearest" 取最接近的，tolerance 限制最远能差多少；怎样改值，哪些写法会改
原数组。

在本文件夹里运行：
``uv run --with xarray python ep06_indexing.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 小气温表：2 个城市 × 3 天 × 4 个时刻
import xarray as xr

temps = xr.DataArray(
    [
        [[-6.2, -7.5, 0.9, -2.8], [-6.3, -8.0, 1.5, -2.1], [-4.8, -6.1, 2.7, -0.9]],
        [[2.1, 1.4, 8.6, 5.2], [2.8, 2.0, 9.3, 5.9], [1.5, 0.9, 7.8, 4.6]],
    ],
    dims=("city", "day", "hour"),
    coords={"city": ["Beijing", "Shanghai"], "day": [1, 2, 3], "hour": [0, 6, 12, 18]},
    name="temp",
)
print(temps.sizes)

# %% [2] 方括号：按方向的顺序写位置
print(temps[1, 0, 2].values)

# %% [3] isel：写名字，给位置
print(temps.isel(city=1, day=0, hour=2).values)
print(temps.isel(hour=2, city=1, day=0).values)
print(temps.isel(hour=-1).values)

# %% [4] sel：写名字，给标签
print(temps.sel(city="Shanghai", day=1, hour=12).values)
print(temps.sel(city="Shanghai").sizes)

# %% [5] 维度名放在变量里
which = "hour"
print(temps.sel({"day": 1, which: 12}).values)

# %% [6] loc：按方向的顺序写标签
print(temps.loc["Shanghai", 1, 12].values)
print(temps.loc[dict(city="Shanghai", hour=12)].values)

# %% [7] 一次选好几个
print(temps.sel(hour=[0, 12]).sizes)
print(temps.isel(day=[2, 0]).day.values)

# %% [8] 按位置切片：不包含末端
print(temps.isel(hour=slice(0, 2)).hour.values)

# %% [9] 按标签切片：两端都包含
print(temps.sel(hour=slice(0, 12)).hour.values)
print(temps.sel(hour=slice(5, 13)).hour.values)

# %% [10] 同样两天，两种写法
print(temps.sel(day=slice(2, 3)).day.values)
print(temps.isel(day=slice(1, 3)).day.values)

# %% [11] 从某处开始，或者每隔几个取一个
print(temps.sel(hour=slice(6, None)).hour.values)
print(temps.isel(hour=slice(None, None, 2)).hour.values)

# %% [12] 没有 14 点这个标签
try:
    temps.sel(hour=14)
except KeyError as e:
    print(f"{type(e).__name__}: {e}")

# %% [13] 取最接近的
print(temps.sel(hour=14, method="nearest").hour.values)
print(temps.sel(hour=[1, 8, 16], method="nearest").hour.values)

# %% [14] 只往前找
print(temps.sel(hour=17, method="ffill").hour.values)

# %% [15] 太远的也会取到
print(temps.sel(hour=100, method="nearest").hour.values)

# %% [16] 限制最远能差多少
try:
    temps.sel(hour=100, method="nearest", tolerance=3)
except KeyError as e:
    print(f"{type(e).__name__}: {e}")

# %% [17] 标签没排好序，切片可能报错
try:
    mixed = temps.isel(hour=[2, 0, 3, 1])
    mixed.sel(hour=slice(5, 13))
except KeyError as e:
    print(f"{type(e).__name__}: {e}")

# %% [18] 先排好序再切
print(mixed.sortby("hour").sel(hour=slice(5, 13)).hour.values)

# %% [19] 从大到小排的坐标，切片也要倒着写
rev = temps.sortby("hour", ascending=False)
print(rev.hour.values)
print(rev.sel(hour=slice(6, 12)).hour.values)
print(rev.sel(hour=slice(12, 6)).hour.values)

# %% [20] 几个省事的写法
print(temps.head(day=2).day.values)
print(temps.tail(hour=1).hour.values)
print(temps.drop_sel(hour=[0, 6]).hour.values)

# %% [21] 改值：用 loc 写在等号左边
new = temps.copy()
new.loc[dict(city="Beijing", day=1, hour=0)] = -5.0
print(new.sel(city="Beijing", day=1).values)
print(temps.sel(city="Beijing", day=1).values)

# %% [22] Dataset 一样能选
ds = temps.to_dataset()
print(ds.sel(city="Beijing", day=3).temp.values)

# %% [23] 练一练
print(temps.sel(day=slice(2, 3), hour=12).values)
print(temps.isel(day=0).sel(hour=18).values)
