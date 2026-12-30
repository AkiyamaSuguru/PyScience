# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 29 集：回望设计理念（下）：xarray 在生态里的位置

回望设计理念（下）：把一个 DataArray 一层一层拆开，看 NumPy、pandas 各管什么；再让同一个函数
跑在三种底层数组上；最后回顾整个系列，给出接下来的学习路线。

在本文件夹里运行：
``uv run --with xarray --with dask --with pint-xarray --with scipy python ep29_ecosystem.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 一个最小的 DataArray
import numpy as np
import xarray as xr

da = xr.DataArray(
    [[-2.0, 1.0, 6.0], [4.0, 7.0, 11.0]],
    dims=("city", "hour"),
    coords={"city": ["Beijing", "Shanghai"], "hour": [0, 6, 12]},
    attrs={"units": "degC"},
)

# %% [2] 拆开看：里面都是谁
print(type(da.data).__module__, type(da.data).__name__)
print(type(da.indexes["city"]).__module__.split(".")[0], type(da.indexes["city"]).__name__)
print(type(da.variable).__name__, da.variable.dims, da.variable.attrs)

# %% [3] 随时可以回到下面那层
print(da.to_numpy())
print(da.to_pandas())
back = xr.DataArray(da.to_numpy(), dims=da.dims, coords=da.coords, attrs=da.attrs)
print(back.identical(da))

# %% [4] 更轻的一层：只有名字
from xarray.namedarray.core import NamedArray

na = NamedArray(("city", "hour"), np.array([[1, 2, 3], [4, 5, 6]]))
print(na.dims, na.sum(dim="hour").data)

# %% [5] 它没有坐标，不能 sel
try:
    na.sel(hour=6)
except AttributeError as e:
    print(f"{type(e).__name__}: {e}")


# %% [6] 同一个函数
def daily_range(x):
    """
    一天里最高减最低。

    Parameters
    ----------
    x : xarray.DataArray
        带有 hour 维度的数据，底层是哪种数组都行。

    Returns
    -------
    xarray.DataArray
        沿 hour 的最大值减最小值。
    """
    return x.max("hour") - x.min("hour")

# %% [7] 底层是 NumPy
r1 = daily_range(da)
print(type(r1.data).__name__, r1.values)

# %% [8] 底层换成 dask
r2 = daily_range(da.chunk(city=1))
print(type(r2.data).__name__, r2.compute().values)

# %% [9] 分块以后，最后几位可能不同
rng = np.random.default_rng(0)
v = xr.DataArray(rng.normal(15, 5, 100_000), dims="x")
m1 = v.mean()
m2 = v.chunk(x=10_000).mean().compute()
print(m1.equals(m2), float(abs(m1 - m2)))
print(np.allclose(m1, m2))

# %% [10] 底层换成带单位的数组
import pint_xarray  # noqa: F401

r3 = daily_range(da.pint.quantify())
print(type(r3.data).__name__, r3.pint.units)
print(r3.pint.dequantify().values)

# %% [11] 数组 API 标准
print(hasattr(da.data, "__array_namespace__"))
print(hasattr(da.chunk(city=1).data, "__array_namespace__"))

# %% [12] 算法交给 SciPy
print(da.interp(hour=9).values)

# %% [13] 带单位的数，不能随便加
try:
    da.pint.quantify() + 1
except Exception as e:
    print(f"{type(e).__name__}: {e}")

# %% [14] 用 values 取数，单位就没了
q = da.pint.quantify()
numbers = q.values
print(type(numbers).__name__)

# %% [15] NumPy 的函数，也认得 xarray
s = np.sqrt(xr.DataArray([4.0, 9.0], dims="x", coords={"x": [10, 20]}))
print(type(s).__name__, s.values, s.x.values)

# %% [16] 用一行回顾整个系列
temps = xr.DataArray(
    [
        [[-6.2, -7.5, 0.9, -2.8], [-6.3, -8.0, 1.5, -2.1]],
        [[2.1, 1.4, 8.6, 5.2], [2.8, 2.0, 9.3, 5.9]],
    ],
    dims=("city", "day", "hour"),
    coords={"city": ["Beijing", "Shanghai"], "day": [1, 2], "hour": [0, 6, 12, 18]},
    attrs={"units": "degC"},
)
print(temps.sel(city="Shanghai").max("hour").mean("day").round(2).values)

# %% [17] 最后一题
hot = temps.max("hour")
print(hot.idxmax("day").to_series())
