# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 21 集：apply_ufunc：把自己的函数用到整个数组上

apply_ufunc：你只写处理一条数据的函数，xarray 负责对其余的维度循环，坐标也留着。分三种情况：
一条变成一个数、一条变成一样长的一条、长度会变。

在本文件夹里运行：
``uv run --with xarray --with dask python ep21_apply_ufunc.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 一个只认一维数组的函数
import numpy as np
import xarray as xr


def longest_warm(y):
    """
    最长连续有几个数大于 0。

    Parameters
    ----------
    y : numpy.ndarray
        一维数组，例如一天里每个时刻的气温。

    Returns
    -------
    int
        连续大于 0 的最长个数。
    """
    best = 0
    now = 0
    for v in y:
        now = now + 1 if v > 0 else 0
        best = max(best, now)
    return best

# %% [2] 先用一条数据试
print(longest_warm(np.array([-2, 1, 3, -1, 2, 4, 5, -3])))

# %% [3] 2 个城市 × 2 天 × 6 个时刻
temps = xr.DataArray(
    [
        [[-6, -7, 1, 4, 2, -2], [-5, -6, -1, 3, 1, -1]],
        [[1, -1, 4, 8, 6, 3], [2, 1, 5, 9, 7, 4]],
    ],
    dims=("city", "day", "hour"),
    coords={"city": ["Beijing", "Shanghai"], "day": [1, 2], "hour": [0, 4, 8, 12, 16, 20]},
)
print(temps.sizes)

# %% [4] 直接传整个数组
try:
    longest_warm(temps.values)
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [5] 自己写循环
for city in temps.city.values:
    for day in temps.day.values:
        print(city, day, longest_warm(temps.sel(city=city, day=day).values))

# %% [6] 交给 apply_ufunc
warm = xr.apply_ufunc(longest_warm, temps, input_core_dims=[["hour"]], vectorize=True)
print(warm.to_pandas())


# %% [7] 第二种：一条变成一样长的一条
def rescale(y):
    """
    把一条数据缩放到 0 和 1 之间。

    Parameters
    ----------
    y : numpy.ndarray
        一维数组。

    Returns
    -------
    numpy.ndarray
        和 y 一样长，最小的变成 0，最大的变成 1。
    """
    return (y - y.min()) / (y.max() - y.min())

# %% [8] 输出也有 hour
r = xr.apply_ufunc(
    rescale, temps, input_core_dims=[["hour"]], output_core_dims=[["hour"]], vectorize=True
)
print(r.dims, r.shape)
print(r.sel(city="Beijing").round(2).to_pandas())

# %% [9] 忘了 vectorize：不报错，但算错了
bad = xr.apply_ufunc(rescale, temps, input_core_dims=[["hour"]], output_core_dims=[["hour"]])
print(bad.max("hour").round(2).to_pandas())


# %% [10] 换一种函数：自己能处理多个维度
def rescale_all(a):
    """
    沿最后一个方向，把每一条缩放到 0 和 1 之间。

    Parameters
    ----------
    a : numpy.ndarray
        任意维数的数组。

    Returns
    -------
    numpy.ndarray
        形状和 a 一样。
    """
    low = a.min(axis=-1, keepdims=True)
    high = a.max(axis=-1, keepdims=True)
    return (a - low) / (high - low)

# %% [11] 不用 vectorize，只调用一次
r2 = xr.apply_ufunc(rescale_all, temps, input_core_dims=[["hour"]], output_core_dims=[["hour"]])
print(np.allclose(r, r2))

# %% [12] 结果的维度顺序会变
t2 = temps.transpose("hour", "city", "day")
r3 = xr.apply_ufunc(
    rescale, t2, input_core_dims=[["hour"]], output_core_dims=[["hour"]], vectorize=True
)
print(t2.dims)
print(r3.dims)
print(r3.transpose("hour", "city", "day").dims)


# %% [13] 第三种：长度会变
def every_two_hours(y):
    """
    把每 4 小时一个的 6 个数，插值成每 2 小时一个的 11 个数。

    Parameters
    ----------
    y : numpy.ndarray
        0、4、8、12、16、20 点的 6 个数。

    Returns
    -------
    numpy.ndarray
        0、2、4……20 点的 11 个数。
    """
    return np.interp(np.arange(0, 21, 2), [0, 4, 8, 12, 16, 20], y)

# %% [14] 还叫 hour 会怎样
try:
    xr.apply_ufunc(
        every_two_hours,
        temps,
        input_core_dims=[["hour"]],
        output_core_dims=[["hour"]],
        vectorize=True,
    )
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [15] 给新的维度换个名字
h2 = xr.apply_ufunc(
    every_two_hours,
    temps,
    input_core_dims=[["hour"]],
    output_core_dims=[["hour2"]],
    vectorize=True,
).assign_coords(hour2=np.arange(0, 21, 2))
print(h2.sizes)
print(h2.sel(city="Beijing", day=1).values)

# %% [16] 名字不变，允许长度变
h3 = xr.apply_ufunc(
    every_two_hours,
    temps,
    input_core_dims=[["hour"]],
    output_core_dims=[["hour"]],
    exclude_dims={"hour"},
    vectorize=True,
).assign_coords(hour=np.arange(0, 21, 2))
print(h3.dims, h3.shape)
print(float(h3.sel(city="Shanghai", day=2, hour=10)))


# %% [17] 函数还有别的参数
def longest_above(y, limit):
    """
    最长连续有几个数大于 limit。

    Parameters
    ----------
    y : numpy.ndarray
        一维数组。
    limit : float
        门槛。

    Returns
    -------
    int
        连续大于门槛的最长个数。
    """
    return longest_warm(y - limit)

# %% [18] 用 kwargs 传进去
w5 = xr.apply_ufunc(
    longest_above, temps, input_core_dims=[["hour"]], vectorize=True, kwargs={"limit": 5}
)
print(w5.to_pandas())


# %% [19] 两个输入
def corr(a, b):
    """
    两条数据的相关系数。

    Parameters
    ----------
    a, b : numpy.ndarray
        两个一样长的一维数组。

    Returns
    -------
    float
        相关系数，在 -1 和 1 之间。
    """
    return np.corrcoef(a, b)[0, 1]

# %% [20] 每个输入各写一组核心维度
s = xr.apply_ufunc(
    corr,
    temps.sel(city="Beijing", drop=True),
    temps.sel(city="Shanghai", drop=True),
    input_core_dims=[["hour"], ["hour"]],
    vectorize=True,
)
print(s.round(3).to_series())

# %% [21] 一个有城市，一个没有
s2 = xr.apply_ufunc(
    corr,
    temps,
    temps.sel(city="Beijing", drop=True),
    input_core_dims=[["hour"], ["hour"]],
    vectorize=True,
)
print(s2.round(3).to_pandas())

# %% [22] 数一数函数被调用了几次
calls = []


def rescale_count(a):
    """
    和 rescale_all 一样，另外记下被调用了一次。

    Parameters
    ----------
    a : numpy.ndarray
        任意维数的数组。

    Returns
    -------
    numpy.ndarray
        形状和 a 一样。
    """
    calls.append(1)
    return rescale_all(a)

# %% [23] 三种 vectorize
for how in [True, ["city"], False]:
    calls.clear()
    xr.apply_ufunc(
        rescale_count,
        temps,
        input_core_dims=[["hour"]],
        output_core_dims=[["hour"]],
        vectorize=how,
    )
    print(how, len(calls))

# %% [24] 切了块的数据
try:
    blocks = temps.chunk(city=1)
    xr.apply_ufunc(longest_warm, blocks, input_core_dims=[["hour"]], vectorize=True)
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [25] 告诉它可以一块一块地算
lazy = xr.apply_ufunc(
    longest_warm,
    blocks,
    input_core_dims=[["hour"]],
    vectorize=True,
    dask="parallelized",
    output_dtypes=[int],
)
print(type(lazy.data).__name__, lazy.compute().equals(warm))

# %% [26] 核心维度被切开了
try:
    cut = temps.chunk(hour=3)
    xr.apply_ufunc(
        longest_warm,
        cut,
        input_core_dims=[["hour"]],
        vectorize=True,
        dask="parallelized",
        output_dtypes=[int],
    )
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [27] 把核心维度合成一块
whole = cut.chunk(hour=-1)
print(cut.chunksizes["hour"], whole.chunksizes["hour"])
ok = xr.apply_ufunc(
    longest_warm,
    whole,
    input_core_dims=[["hour"]],
    vectorize=True,
    dask="parallelized",
    output_dtypes=[int],
)
print(ok.compute().equals(warm))

# %% [28] 练一练
print(xr.apply_ufunc(longest_warm, temps, input_core_dims=[["day"]], vectorize=True).to_pandas())
