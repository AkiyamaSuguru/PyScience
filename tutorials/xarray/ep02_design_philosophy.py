# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 2 集：设计哲学初见：四条设计理念

xarray 的四条设计理念：维度有名字、坐标即标签、元数据随数据走、操作按名字进行。
每条理念都用同一份 2 个城市 × 4 个时刻的小气温数据演示，并和只用 NumPy 的写法比较。

运行：在本文件夹里 ``uv run --with xarray --with matplotlib python ep02_design_philosophy.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 8 个数的小数组
import numpy as np
import xarray as xr

small = np.array([[-6, -4, 2, 0], [2, 4, 10, 8]])
print(small)

# %% [2] 把含义写进数据里
da = xr.DataArray(
    small,
    dims=("city", "hour"),
    coords={"city": ["Beijing", "Shanghai"], "hour": [0, 6, 12, 18]},
    name="temp",
    attrs={"units": "°C", "long_name": "气温"},
)
print(da)

# %% [3] 理念一：维度有名字
print(small.mean(axis=1))
print(da.mean("hour").values)

# %% [4] 有哪些维度，各有多长
print(da.dims)
print(da.sizes)
print(da.sizes["hour"])

# %% [5] 理念二：坐标即标签——选数据
cities = ["Beijing", "Shanghai"]
hours = [0, 6, 12, 18]
print(small[cities.index("Shanghai"), hours.index(12)])
print(da.sel(city="Shanghai", hour=12).values)

# %% [6] 一份顺序不同的偏差表
bias = xr.DataArray([1, -1], dims="city", coords={"city": ["Shanghai", "Beijing"]})
print(bias)

# %% [7] NumPy 只按位置减
bias_np = np.array([1, -1])
print(small - bias_np[:, None])

# %% [8] xarray 按标签对齐以后再减
fixed = da - bias
print(fixed.values)
print(fixed.city.values)

# %% [9] 理念三：元数据随数据走
print(da.attrs)
print(da.sel(city="Beijing").attrs)
print(da.mean("hour").attrs)
print((da + 1).attrs)

# %% [10] 数值换了单位，要自己改 units
f = da * 9 / 5 + 32
f.attrs["units"] = "°F"
print(f.sel(city="Shanghai").values)
print(f.attrs)

# %% [11] 单位不一样的两个数组相加
print((da + f).attrs)

# %% [12] 让图里能显示中文
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC"]
plt.rcParams["axes.unicode_minus"] = False

# %% [13] 坐标轴的文字是自动写上去的
da.sel(city="Shanghai").plot(marker="o")
plt.show()

# %% [14] 理念四：操作按名字进行——广播
base = xr.DataArray([-2, 6], dims="city", coords={"city": cities})
swing = xr.DataArray([-4, -2, 4, 2], dims="hour", coords={"hour": hours})
print(base + swing)

# %% [15] NumPy 要自己补方向
base_np = np.array([-2, 6])
swing_np = np.array([-4, -2, 4, 2])
print(base_np[:, None] + swing_np[None, :])

# %% [16] 另一个气象站的数据，方向的顺序相反
other = xr.DataArray(
    [[-4, 4], [-2, 6], [4, 12], [2, 10]],
    dims=("hour", "city"),
    coords={"hour": hours, "city": cities},
)
print(other.shape)

# %% [17] 只看位置，形状对不上
try:
    (small + other.values) / 2
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [18] 按名字，直接就能算
both = (da + other) / 2
print(both.dims)
print(both.values)

# %% [19] 常见坑：维度名写得不统一
wrong = da + other.rename(hour="hours")
print(wrong.sizes)

# %% [20] 练一练
print(da.max("hour").values)
print((da - da.mean("hour")).values)
