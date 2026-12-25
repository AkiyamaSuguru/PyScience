# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 21 集：apply_ufunc（把任意函数变成 xarray 函数）

你写一个只认一维数组的函数，xarray 负责对其余维度循环、保留坐标：
    xr.apply_ufunc(func, da,
                   input_core_dims=[["hour"]],    # func 要处理的维度（核心维度）
                   output_core_dims=[["hour"]],   # func 返回的维度
                   vectorize=True)                # 其余维度（广播维度）由 xarray 一个一个循环
    exclude_dims={"hour"}                         核心维度长度会变、又想用同一个名字时
    vectorize=["city"]                            只沿 city 循环，其余维度整块交给 func
    dask="parallelized", output_dtypes=[float]    配合 dask 分块并行

本集用小数组和第 1 集的 make_temps()。

运行（在本文件所在的文件夹里）：
    uv run --with xarray --with dask python ep21_apply_ufunc.py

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


def smooth_1d(y):
    """
    三点滑动平均：每个数换成它和左右两个邻居的平均。只接受一维数组。

    np.convolve 只认一维数组，传二维会报错，正好用来演示 apply_ufunc。
    两端用 0 补齐（mode="same"），所以首尾两个值会偏小。

    Parameters
    ----------
    y : numpy.ndarray
        一维数组，例如一天 24 个小时的气温。

    Returns
    -------
    numpy.ndarray
        和 y 一样长的平滑结果。
    """
    return np.convolve(y, np.ones(3) / 3, mode="same")


def half_hour(y):
    """
    把一天 24 个整点的值，线性插值成 48 个半点的值。只接受一维数组。

    Parameters
    ----------
    y : numpy.ndarray
        长度 24 的一维数组，对应 0, 1, ..., 23 点。

    Returns
    -------
    numpy.ndarray
        长度 48 的数组，对应 0, 0.5, 1, ..., 23.5 点（23.5 点沿用 23 点的值）。
    """
    return np.interp(np.arange(0, 24, 0.5), np.arange(24), y)


def corr_1d(a, b):
    """
    两条一维序列的相关系数（皮尔逊相关）。只接受一维数组。

    Parameters
    ----------
    a, b : numpy.ndarray
        两条一样长的一维数组，例如两个城市同一天的 24 小时气温。

    Returns
    -------
    float
        相关系数，在 -1 到 1 之间，越接近 1 说明两条曲线涨落越一致。
    """
    return np.corrcoef(a, b)[0, 1]


def smooth_n(y, n=3):
    """
    n 点滑动平均。只接受一维数组。

    Parameters
    ----------
    y : numpy.ndarray
        一维数组。
    n : int
        窗口里有几个点，默认 3。

    Returns
    -------
    numpy.ndarray
        和 y 一样长的平滑结果（两端用 0 补齐）。
    """
    return np.convolve(y, np.ones(n) / n, mode="same")


CALLS = {"n": 0}


def normalize(y):
    """
    把最后一个轴上的值缩放到 0 到 1：最低的变 0，最高的变 1。

    用 axis=-1 和 keepdims=True 写成，前面有几个维度都能算（会广播），
    并且记录自己被调用了几次，用来对比 vectorize 的不同写法。

    Parameters
    ----------
    y : numpy.ndarray
        最后一个轴是小时的数组，前面可以有任意个维度。

    Returns
    -------
    numpy.ndarray
        形状和 y 一样，每一行都缩放到 0 到 1。
    """
    CALLS["n"] += 1
    low = y.min(axis=-1, keepdims=True)
    high = y.max(axis=-1, keepdims=True)
    return (y - low) / (high - low)


# %% 1. 一个只认一维数组的函数
section("1. 一维函数")
day = np.array([2.0, 4.0, 9.0, 3.0, 5.0, 7.0])
print("一维:", smooth_1d(day).round(2))
try:
    smooth_1d(np.ones((2, 6)))  # 二维不行
except ValueError as err:
    print("二维: ValueError:", err)

# %% 2. apply_ufunc 套到小数组上
section("2. 小数组")
small = xr.DataArray([[2.0, 4.0, 9.0, 3.0, 5.0, 7.0], [10.0, 12.0, 11.0, 15.0, 13.0, 14.0]],
                     dims=("city", "hour"),
                     coords={"city": ["A", "B"], "hour": [0, 4, 8, 12, 16, 20]},
                     attrs={"units": "°C"})
out = xr.apply_ufunc(smooth_1d, small,
                     input_core_dims=[["hour"]],   # 每次交给函数一整条 hour
                     output_core_dims=[["hour"]],  # 函数还给我们一整条 hour
                     vectorize=True)               # city 由 xarray 一个一个循环
print(out.round(2))
print("attrs:", out.attrs)
try:
    xr.apply_ufunc(smooth_1d, small)  # 忘了写核心维度：整个二维数组被直接交给函数
except ValueError as err:
    print("不写 input_core_dims: ValueError:", err)

# %% 3. 正常大小：每个城市、每一天
section("3. 每个城市每一天")
temps = make_temps()  # (city: 4, day: 31, hour: 24)
smooth = xr.apply_ufunc(smooth_1d, temps, input_core_dims=[["hour"]],
                        output_core_dims=[["hour"]], vectorize=True)
print("结果:", smooth.dims, smooth.shape)
print("北京 1 月 1 日 12 点:", round(float(temps.sel(city="Beijing", day=1, hour=12)), 2),
      "→", round(float(smooth.sel(city="Beijing", day=1, hour=12)), 2))
moved = xr.apply_ufunc(smooth_1d, temps.transpose("hour", "city", "day"),
                       input_core_dims=[["hour"]], output_core_dims=[["hour"]], vectorize=True)
print("输入 (hour, city, day) → 输出", moved.dims)  # 核心维度被移到最后

# %% 4. 核心维度长度会变：24 小时 → 48 个半小时
section("4. 长度会变")
try:
    xr.apply_ufunc(half_hour, temps, input_core_dims=[["hour"]],
                   output_core_dims=[["hour"]], vectorize=True)
except ValueError as err:
    print("输出还叫 hour: ValueError:", err)
half = xr.apply_ufunc(half_hour, temps, input_core_dims=[["hour"]],
                      output_core_dims=[["half"]], vectorize=True)  # 换个新名字
half = half.assign_coords(half=np.arange(0, 24, 0.5))
print("换名字:", half.dims, half.shape)
same = xr.apply_ufunc(half_hour, temps, input_core_dims=[["hour"]], output_core_dims=[["hour"]],
                      exclude_dims={"hour"}, vectorize=True)  # 或者用 exclude_dims
print("exclude_dims:", same.dims, same.shape, "| 还有 hour 坐标吗:", "hour" in same.coords)
same = same.assign_coords(hour=np.arange(0, 24, 0.5))
print("北京 1 月 1 日 12:30:", round(float(same.sel(city="Beijing", day=1, hour=12.5)), 2))

# %% 5. vectorize 的三种写法：函数被调用了几次
section("5. vectorize")
for vec in [True, ["city"], False]:
    CALLS["n"] = 0
    res = xr.apply_ufunc(normalize, temps, input_core_dims=[["hour"]],
                         output_core_dims=[["hour"]], vectorize=vec)
    print(f"vectorize={vec!s:8s} 调用 {CALLS['n']:3d} 次, 最大值 {float(res.max()):.1f}")

# %% 6. 两个输入、输出没有核心维度、给函数传参数
section("6. 两个输入和 kwargs")
r = xr.apply_ufunc(corr_1d, temps.sel(city="Beijing"), temps.sel(city="Shanghai"),
                   input_core_dims=[["hour"], ["hour"]],  # 两个输入，各自一条 hour
                   output_core_dims=[[]],                 # 每次只返回一个数：没有核心维度
                   vectorize=True)
print("北京和上海每天的相关系数:", r.dims, r.shape, r.values[:3].round(3))
print("最小:", round(float(r.min()), 3), "| 平均:", round(float(r.mean()), 3))
every = xr.apply_ufunc(corr_1d, temps, temps.sel(city="Beijing"),
                       input_core_dims=[["hour"], ["hour"]],
                       vectorize=True)  # 第二个输入（北京）自动广播到 4 个城市
print("每个城市和北京:", every.dims)
for name, val in zip(every.city.values, every.mean("day").values):
    print(f"  {name}: {val:.3f}")
s5 = xr.apply_ufunc(smooth_n, temps, input_core_dims=[["hour"]], output_core_dims=[["hour"]],
                    vectorize=True, kwargs={"n": 5})  # kwargs 传给函数
print("北京 1 月 1 日 10–14 点:", temps.sel(city="Beijing", day=1, hour=slice(10, 14)).values)
print("12 点: 3 点平均", round(float(smooth.sel(city="Beijing", day=1, hour=12)), 2),
      "| 5 点平均", round(float(s5.sel(city="Beijing", day=1, hour=12)), 2))

# %% 7. 配合 dask 并行
section("7. dask")
chunked = temps.chunk({"city": 1})  # 每个城市一块
lazy = xr.apply_ufunc(smooth_1d, chunked, input_core_dims=[["hour"]], output_core_dims=[["hour"]],
                      vectorize=True, dask="parallelized", output_dtypes=[float])
print("类型:", type(lazy.data).__name__, "| 分块:", lazy.chunks)
print("和不用 dask 的结果一样:", bool(np.allclose(lazy.compute(), smooth)))
try:
    xr.apply_ufunc(smooth_1d, chunked, input_core_dims=[["hour"]],
                   output_core_dims=[["hour"]], vectorize=True)  # 没写 dask=
except ValueError as err:
    print("没写 dask=: ValueError:", str(err).split(". ")[0])
try:
    xr.apply_ufunc(smooth_1d, temps.chunk({"hour": 12}), input_core_dims=[["hour"]],
                   output_core_dims=[["hour"]], vectorize=True, dask="parallelized",
                   output_dtypes=[float])
except ValueError as err:
    print("核心维度被切开: ValueError:", str(err).split(". To fix")[0])

# %% 8. 旧参数
section("8. 旧参数")
try:
    xr.apply_ufunc(smooth_1d, chunked, input_core_dims=[["hour"]], output_core_dims=[["hour"]],
                   vectorize=True, dask="parallelized", meta=np.ndarray)
except TypeError as err:
    print("TypeError:", err)
print("现在写成 dask_gufunc_kwargs={'meta': ..., 'output_sizes': ...}")
