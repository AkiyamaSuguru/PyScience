# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 11 集：归约、加权与累积

归约（沿一个维度把很多数变成一个数）、缺失值怎么处理、最大值出现在哪里、加权平均、一路累加。
数据是直接写出来的小气温表、成绩表和每月降水量。

在本文件夹里运行：
``uv run --with xarray python ep11_reduce_weight_cumulative.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 2 个城市 × 3 天的气温
import numpy as np
import xarray as xr

small = xr.DataArray(
    [[3.0, 5.0, 4.0], [6.0, 9.0, 8.0]],
    dims=("city", "day"),
    coords={"city": ["Beijing", "Shanghai"], "day": [1, 2, 3]},
    name="temp",
)
print(small.to_pandas())

# %% [2] 沿 day 求平均，或者沿 city 求平均
print(small.mean("day").values)
print(small.mean("city").values)

# %% [3] 换了方向，NumPy 的意思就变了
flip = small.transpose("day", "city")
print(np.mean(small.values, axis=1).round(2))
print(np.mean(flip.values, axis=1).round(2))
print(flip.mean("day").round(2).values)

# %% [4] 维度名写错
try:
    small.mean("days")
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [5] 其他归约，写法都一样
print(small.max("day").values, small.min("day").values)
print(small.sum("day").values, small.median("day").values)
print(small.std("day").round(2).values)
print(small.mean().values)

# %% [6] 一次沿两个维度，或者“除了谁”
print(small.mean(["city", "day"]).values)
print(small.mean(...).values)

# %% [7] 算完以后，单位还在
tagged = small.assign_attrs(units="degC")
print(tagged.mean("day").attrs)
print(tagged.mean("day", keep_attrs=False).attrs)
print(tagged.var("day").attrs)

# %% [8] 有缺失值的表
gap = xr.DataArray(
    [[3.0, np.nan, 4.0], [np.nan, np.nan, np.nan]],
    dims=("city", "day"),
    coords={"city": ["Beijing", "Shanghai"], "day": [1, 2, 3]},
)
print(gap.mean("day").values)
print(gap.mean("day", skipna=False).values)
print(gap.count("day").values)

# %% [9] NumPy 默认不跳过
print(np.mean(gap.values, axis=1))
print(np.nanmean(gap.values[:1], axis=1))

# %% [10] 求和的坑：全缺也给 0
print(gap.sum("day").values)
print(gap.sum("day", min_count=1).values)

# %% [11] 最大值在哪里：位置，还是标签
print(small.argmax("day").values)
print(small.idxmax("day").values)

# %% [12] 全表最大的在哪里
best = small.argmax(["city", "day"])
print({k: int(v) for k, v in best.items()})
print(small.isel(best).coords["city"].values, small.isel(best).coords["day"].values)

# %% [13] 直接要标签
top = small.idxmax(["city", "day"])
print({k: v.item() for k, v in top.items()})

# %% [14] 一整行都缺，argmax 会报错
try:
    gap.argmax("day")
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [15] idxmax 给出 NaN
print(gap.idxmax("day").values)

# %% [16] 分位数
s = xr.DataArray([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0], dims="n")
print(s.quantile(0.5).values)
print(s.quantile([0.1, 0.9]).values)

# %% [17] 成绩和学分
score = xr.DataArray(
    [[86.0, 64.0, 70.0], [90.0, 75.0, np.nan]],
    dims=("student", "subject"),
    coords={"student": ["A01", "A02"], "subject": ["Chinese", "English", "Math"]},
)
credit = xr.DataArray([4, 5, 3], dims="subject", coords={"subject": ["Chinese", "Math", "English"]})

# %% [18] 先手算一次加权平均
one = score.sel(student="A01")
print((one * credit).values)
print(float((one * credit).sum("subject")), int(credit.sum()))
print(float((one * credit).sum("subject") / credit.sum()))

# %% [19] 一句话写完
print(score.weighted(credit).mean("subject").round(2).values)
print(score.mean("subject").round(2).values)

# %% [20] 加权求和，和用到的权重之和
print(score.weighted(credit).sum("subject").values)
print(score.weighted(credit).sum_of_weights("subject").values)

# %% [21] 三门都缺考
absent = score.copy()
absent.loc["A02"] = np.nan
print(absent.weighted(credit).mean("subject").round(2).values)

# %% [22] 权重里不能有缺失值
try:
    score.weighted(credit.where(credit > 3)).mean("subject")
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [23] 一路累加
rain = xr.DataArray(
    [[3, 5, 8, 21, 34, 78], [51, 57, 98, 90, 95, 180]],
    dims=("city", "month"),
    coords={"city": ["Beijing", "Shanghai"], "month": [1, 2, 3, 4, 5, 6]},
)
print(rain.cumsum("month").to_pandas())

# %% [24] 一路连乘
rate = xr.DataArray([1.1, 1.2, 0.9], dims="year", coords={"year": [2024, 2025, 2026]})
print(rate.cumprod("year").round(3).values)

# %% [25] 到目前为止的最大、平均
print(rain.sel(city="Shanghai").cumulative("month").max().values)
print(rain.sel(city="Shanghai").cumulative("month").mean().round(1).values)

# %% [26] 反过来：相邻两个的差
total = rain.sel(city="Beijing").cumsum("month")
print(total.diff("month").values)
print(total.diff("month").month.values)

# %% [27] 练一练
print(rain.idxmax("month").values)
print((rain.sum("month") / rain.sum()).round(3).values)
