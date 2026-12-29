# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 8 集：形状变换：转置、增减维度、stack 与 unstack

改变形状：transpose 调换维度顺序，expand_dims 和 squeeze 增减长度为 1 的维度，swap_dims 换一
个坐标当维度， stack 和 unstack 把几个维度叠成一个再拆开。数据是直接写出来的小气温表。

运行：在本文件夹里 ``uv run --with xarray python ep08_reshape.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 小气温表：2 个城市 × 3 天 × 4 个时刻
import numpy as np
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
print(temps.dims, temps.shape)

# %% [2] 先看一天，二维好看清
da = temps.sel(day=1, drop=True)
print(da.to_pandas())

# %% [3] 调换维度的顺序
t = da.transpose("hour", "city")
print(t.dims, t.shape)
print(t.to_pandas())

# %% [4] 简写，和省略号
print(da.T.dims)
print(temps.transpose("hour", ...).dims)

# %% [5] 顺序不同，照样能算
print((da + t).dims)
print((da + t).equals(da * 2))

# %% [6] 只有数的时候就不行了
try:
    da.values + t.values
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [7] 加一个长度为 1 的维度
y = da.expand_dims(year=[2026])
print(y.dims, y.shape)
print(y.year.values)

# %% [8] 去掉长度为 1 的维度
back = y.squeeze("year")
print(back.dims)
print(back.coords["year"].values)

# %% [9] 长度不是 1 的去不掉
try:
    da.squeeze("city")
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [10] 想保留维度，就用列表选
print(da.sel(city="Beijing").dims)
print(da.sel(city=["Beijing"]).dims)

# %% [11] 换一个坐标来当维度
c = da.assign_coords(clock=("hour", ["零点", "清晨", "中午", "傍晚"]))
w = c.swap_dims(hour="clock")
print(w.dims)
print(w.sel(clock="中午").values)
print(w.hour.dims)

# %% [12] 把两个维度叠成一个
s = temps.stack(time=("day", "hour"))
print(s.dims, s.shape)
print(s.time.values[:5])

# %% [13] 叠起来以后，还能按原来的名字选
print(s.sel(day=2).values)
print(s.sel(time=(2, 12)).values)

# %% [14] 交给只认二维表的工具
r = np.corrcoef(s.values)
print(r.round(3))

# %% [15] 再拆开
u = s.unstack("time")
print(u.dims)
print(u.equals(temps))

# %% [16] 叠的顺序决定谁先变
s2 = temps.stack(time=("hour", "day"))
print(s2.time.values[:5])

# %% [17] 把多层索引变成普通坐标
flat = s.reset_index("time")
print(list(flat.coords), list(flat.xindexes))

# %% [18] 一个维度拆成两个：第几天、几点
line = xr.DataArray(np.arange(8), dims="step", coords={"step": np.arange(8)})
table = line.assign_coords(
    day=("step", [1, 1, 1, 1, 2, 2, 2, 2]),
    hour=("step", [0, 6, 12, 18, 0, 6, 12, 18]),
)
print(table.set_index(step=["day", "hour"]).unstack("step").to_pandas())

# %% [19] 常见坑：transpose 不是换名字
print(da.transpose("hour", "city").sel(city="Beijing").values)
print(da.rename(city="hour", hour="city").dims)

# %% [20] 练一练
print(temps.stack(place_day=("city", "day")).sizes)
print(temps.mean("hour").T.to_pandas())
