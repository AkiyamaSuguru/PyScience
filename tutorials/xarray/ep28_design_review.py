# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 28 集：回望设计理念（上）：名字、标签与对齐

回望设计理念（上）：把第 1 集的裸数组和现在的写法并排再写一遍，看四条理念各自挡住了哪种错误；
再看代价：对齐的意外、小数组上的额外开销，以及不适合用 xarray 的数据。

在本文件夹里运行：
``uv run --with xarray python ep28_design_review.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 第 1 集的裸数组
import timeit

import numpy as np
import pandas as pd
import xarray as xr

arr = np.arange(24).reshape(2, 3, 4)
print(arr.mean(axis=1))
print(arr.mean(axis=0).shape)

# %% [2] 顺序换了，代码没换
other = arr.transpose(1, 0, 2)
print(other.mean(axis=1).shape)

# %% [3] 理念一：维度有名字
da = xr.DataArray(
    arr,
    dims=("city", "day", "hour"),
    coords={"city": ["Beijing", "Shanghai"], "day": [1, 2, 3], "hour": [0, 6, 12, 18]},
    attrs={"units": "degC", "long_name": "temperature"},
)
print(da.mean("day").values)
print(da.transpose("day", "city", "hour").mean("day").equals(da.mean("day")))

# %% [4] 名字写错，马上报错
try:
    da.mean("days")
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [5] 理念二：坐标即标签
a = xr.DataArray([10, 20], dims="city", coords={"city": ["Beijing", "Shanghai"]})
b = xr.DataArray([2, 1], dims="city", coords={"city": ["Shanghai", "Beijing"]})
print(a.values - b.values)
print((a - b).values)

# %% [6] 理念三：元数据随数据走
print(da.mean("hour").attrs)
f = (da * 9 / 5 + 32).assign_attrs(units="degF")
print((da + f).attrs)

# %% [7] 不想保留说明
with xr.set_options(keep_attrs=False):
    print(da.mean("hour").attrs)

# %% [8] 理念四：操作按名字进行
print(da.mean(["day", "hour"]).values)
print(da.max("hour").idxmax("day").values)

# %% [9] 3 个城市 5 天，NumPy 直接减
try:
    days5 = np.arange(15.0).reshape(3, 5)
    days5 - days5.mean(axis=1)
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [10] 按名字减
d5 = xr.DataArray(days5, dims=("city", "day"))
print((d5 - d5.mean("day")).values)

# %% [11] 形状碰巧对得上，最危险
sq = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]])
print(sq - sq.mean(axis=1))
table = xr.DataArray(sq, dims=("city", "day"))
print((table - table.mean("day")).values)

# %% [12] 同一个问题，两种写法
hours = [0, 6, 12, 18]
bare_way = arr[1, :, hours.index(12)] - arr[1].mean(axis=1)
print(bare_way)
sh = da.sel(city="Shanghai")
name_way = sh.sel(hour=12) - sh.mean("hour")
print(name_way.values)

# %% [13] 对齐的意外：悄悄变短
main = xr.DataArray([3.0, 5.0, 4.0, 6.0, 7.0], dims="day", coords={"day": [1, 2, 3, 4, 5]})
backup = xr.DataArray([4.5, 3.5, 5.5], dims="day", coords={"day": [2, 3, 4]})
diff = main - backup
print(diff.day.values, diff.values)

# %% [14] 想马上知道，就用 exact
try:
    with xr.set_options(arithmetic_join="exact"):
        main - backup
except xr.AlignmentError as e:
    print(f"{type(e).__name__}: {e}")

# %% [15] 想看清楚少了什么，用 outer
m, k = xr.align(main, backup, join="outer")
print((m - k).values)

# %% [16] 代价：小数组上慢很多
small = np.arange(24.0)
xs = xr.DataArray(small, dims="x")
tn = min(timeit.repeat(lambda: small + small, number=1000, repeat=5))
tx = min(timeit.repeat(lambda: xs + xs, number=1000, repeat=5))
print("24 个数，xarray 慢 20 倍以上：", tx > 20 * tn)

# %% [17] 大数组上，差别就不明显了
large = np.ones(20_000_000)
xl = xr.DataArray(large, dims="x")
tn = min(timeit.repeat(lambda: large + 1, number=1, repeat=5))
tx = min(timeit.repeat(lambda: xl + 1, number=1, repeat=5))
print("2000 万个数，慢不到 1 倍：", tx < 2 * tn)

# %% [18] 小数组要循环很多次：先取出来
v = xs.values.copy()
for _ in range(1000):
    v = v * 0.5 + 1
done = xs.copy(data=v)
print(done.dims, done.values[:3])

# %% [19] 不适合的数据：长短不一
rec = pd.DataFrame(
    {
        "student": ["A01", "A01", "A02", "A02", "A02", "A02", "A03"],
        "test": [1, 2, 1, 2, 3, 4, 1],
        "score": [80, 92, 75, 80, 84, 85, 95],
    }
)
grid = rec.set_index(["student", "test"])["score"].to_xarray()
print(grid.to_pandas())
print(int(grid.isnull().sum()), "个空格，一共", grid.size, "格")

# %% [20] 这种数据，留在 pandas
print(rec.groupby("student")["score"].mean())

# %% [21] 练一练
print(da.sel(city="Shanghai", hour=12).mean("day").values, arr[1, :, 2].mean())
