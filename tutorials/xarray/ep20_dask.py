# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 20 集：Dask 与惰性计算：一块一块地算

dask：把数组切成块，先记下要做的计算，用到时再一块一块地算。先用 8 个数讲清切块、惰性计算和
compute，再看一个 80 GB 的数组，最后打开自己造的文件，按块计算。

在本文件夹里运行：
``uv run --with xarray --with dask --with netcdf4 python ep20_dask.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 8 个数，切成两块
import dask.array
import numpy as np
import pandas as pd
import xarray as xr

x = xr.DataArray(np.arange(8), dims="x")
c = x.chunk(x=4)
print(c)

# %% [2] 看看是怎么切的
print(c.chunks)
print(x.chunk(x=3).chunks)

# %% [3] 只记下要做什么，还没有算
total = (c + 1).sum()
print(total)

# %% [4] 真正计算
print(total.compute().values)
print((0 + 1) + (1 + 1) + (2 + 1) + (3 + 1), (4 + 1) + (5 + 1) + (6 + 1) + (7 + 1))

# %% [5] 数一数，函数被调用了几次
calls = []


def add_one(block):
    """
    每个数加 1，并记下自己被调用了一次。

    Parameters
    ----------
    block : xarray.DataArray
        数据的一块。

    Returns
    -------
    xarray.DataArray
        加 1 以后的这一块。
    """
    calls.append(1)
    return block + 1

# %% [6] 每次 compute 都重新算
m = xr.map_blocks(add_one, c, template=c)
m.compute()
m.compute()
print(len(calls))

# %% [7] persist：算一次，留在内存里
calls.clear()
kept = m.persist()
kept.compute()
kept.compute()
print(len(calls), type(kept.data).__name__)

# %% [8] .values 也会触发计算
calls.clear()
v1 = m.values
v2 = m.values
print("m", len(calls))
calls.clear()
v3 = kept.values
v4 = kept.values
print("kept", len(calls))

# %% [9] load：把自己变回普通数组
d = c + 1
d.load()
print(type(d.data).__name__, d.values)

# %% [10] 一个 80 GB 的数组
huge = xr.DataArray(dask.array.ones((100_000, 100_000), chunks=(10_000, 10_000)), dims=("y", "x"))
print(huge.nbytes / 1e9, "GB")
print(huge.isel(y=slice(0, 2), x=slice(0, 5)).compute().values)

# %% [11] 造一个文件：20 个站点，一年逐小时
time = pd.date_range("2026-01-01", periods=8760, freq="h")
rng = np.random.default_rng(0)
base = xr.DataArray(np.linspace(5, 24, 20), dims="site", coords={"site": np.arange(20)})
season = xr.DataArray(
    -10 * np.cos(2 * np.pi * np.arange(8760) / 8760), dims="time", coords={"time": time}
)
temp = season + base + xr.DataArray(rng.normal(0, 1, (8760, 20)), dims=("time", "site"))
temp.rename("temp").to_netcdf("big.nc")

# %% [12] 打开时就切块
ds = xr.open_dataset("big.nc", chunks={"time": 2190})
print(ds.temp)

# %% [13] 写法和以前一样
avg = ds.temp.mean("time")
print(type(avg.data).__name__)
print(avg.compute().round(1).values)

# %% [14] 和不用 dask 的结果比一比
plain = xr.load_dataset("big.nc")
print(np.allclose(avg.compute(), plain.temp.mean("time")))


# %% [15] 每一块换算成华氏度
def to_fahrenheit(block):
    """
    把一块气温从摄氏度换成华氏度。

    Parameters
    ----------
    block : xarray.DataArray
        数据的一块，单位摄氏度。

    Returns
    -------
    xarray.DataArray
        同样大小的一块，单位华氏度。
    """
    return (block * 9 / 5 + 32).assign_attrs(units="degF")

# %% [16] 用到每一块
tf = xr.map_blocks(to_fahrenheit, ds.temp)
print(type(tf.data).__name__, tf.chunks[0], tf.attrs)
print(round(float(ds.temp[0, 0].compute()), 2), round(float(tf[0, 0].compute()), 2))

# %% [17] 量一量用了多少内存
import tracemalloc


def peak_mb(chunks):
    """
    打开 wide.nc，求每个站点的平均，返回内存最多用到多少 MB。

    Parameters
    ----------
    chunks : dict or None
        怎么切块；None 表示不用 dask。

    Returns
    -------
    int
        内存最高用量，单位 MB。
    """
    tracemalloc.start()
    with xr.open_dataset("wide.nc", chunks=chunks) as f:
        f.temp.mean("time").compute()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return round(peak / 1e6)

# %% [18] 全部读进来，和一块一块读
wide = xr.DataArray(rng.normal(15, 5, (8760, 400)), dims=("time", "site"), name="temp")
wide.to_netcdf("wide.nc")
print(wide.nbytes / 1e6, "MB")
with dask.config.set(scheduler="synchronous"):
    print(peak_mb(None), peak_mb({"time": 730}))

# %% [19] 块太小，要做的事就太多
for n in [24, 2190]:
    t = ds.temp.chunk(time=n).mean("time")
    print(n, len(t.data.dask))

# %% [20] chunks 参数的几种写法
print(xr.open_dataset("big.nc").temp.chunks)
print(xr.open_dataset("big.nc", chunks={}).temp.chunks)
print(xr.open_dataset("big.nc", chunks={"time": 4380}).temp.chunks)

# %% [21] 练一练
hot = ds.temp.max("time") > 30
print(int(hot.sum().compute()))
print(ds.temp.isel(site=0, time=slice(0, 3)).compute().round(1).values)
ds.close()
