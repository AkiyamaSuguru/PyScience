# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 1 集：裸数组的烦恼：为什么需要 xarray

同一份“城市 × 日期 × 时刻”的小气温数据（24 个数），分别用 NumPy 数组、pandas 长表和 xarray 的
DataArray 来表示，比较“求 3 天平均”和“取 12 点的气温”这两件事在三者里怎么写、写错了会怎样。

运行：在本文件夹里 ``uv run --with xarray python ep01_why_xarray.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 导入三个库，查看版本
import numpy as np
import pandas as pd
import xarray as xr

print(np.__version__, pd.__version__, xr.__version__)

# %% [2] 一个小到能整个看清的三维数组
small = np.arange(24).reshape(2, 3, 4)
print(small)
print(small.shape)

# %% [3] 每个城市、每个时刻的 3 天平均
print(small.mean(axis=1))
print(small.mean(axis=1).shape)

# %% [4] 手一滑，写成 axis=0
print(small.mean(axis=0))
print(small.mean(axis=0).shape)

# %% [5] 取 12 点的气温
hours = [0, 6, 12, 18]
i = hours.index(12)
print(i)
print(small[:, :, i])

# %% [6] 轴的顺序变了
other = small.transpose(1, 0, 2)
print(other.shape)
print(other.mean(axis=1))

# %% [7] 和刚才写错的结果比一比
print(np.array_equal(other.mean(axis=1), small.mean(axis=0)))

# %% [8] 把数组改写成一行一条记录的长表
cities = ["Beijing", "Shanghai"]
days = [1, 2, 3]
rows = []
for c, city in enumerate(cities):
    for d, day in enumerate(days):
        for h, hour in enumerate(hours):
            rows.append([city, day, hour, small[c, d, h]])
df = pd.DataFrame(rows, columns=["city", "day", "hour", "temp"])
print(df.head(6))
print(len(df))

# %% [9] 用 pandas 求 3 天平均
avg = df.groupby(["city", "hour"])["temp"].mean()
print(avg)

# %% [10] 把 hour 立起来变成列
print(avg.unstack("hour"))

# %% [11] 各占多少内存（字节）
print(small.nbytes)
print(df.memory_usage(deep=True).sum())

# %% [12] 用 xarray 给每个轴起名字
da = xr.DataArray(
    small,
    dims=("city", "day", "hour"),
    coords={"city": cities, "day": days, "hour": hours},
    name="temp",
)
print(da)

# %% [13] 按名字求平均
print(da.mean("day"))

# %% [14] 名字写错，当场报错
try:
    da.mean("days")
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [15] 换了轴的顺序，结果也不会错
other_da = da.transpose("day", "city", "hour")
print(other_da.dims)
print(other_da.mean("day").sel(city="Beijing").values)

# %% [16] 按标签取数据
print(da.sel(hour=12).values)
print(da.sel(city="Shanghai", day=2, hour=12).values)

# %% [17] 练一练
print(da.mean("hour"))
print(da.sel(day=3, hour=18).values)
