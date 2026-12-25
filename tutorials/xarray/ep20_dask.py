# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 20 集：Dask 与惰性计算（处理装不进内存的数据）

把数据切成块，先记下要做的计算，用到时再算：
    da.chunk({"x": 4})                         切块，底层变成 dask 数组
    da.chunks / da.chunksizes                  看怎么切的
    result.compute()                           真正计算，返回 NumPy 结果（原对象不变）
    result.persist()                           算好以后留在内存里，仍然是 dask 数组
    da.load()                                  就地读进内存，变成 NumPy
    xr.open_dataset(path, chunks={...})        打开文件时就切块
    xr.map_blocks(func, da)                    对每一块调用自己的函数

本集用小数组和一个临时生成的“放大版”气温文件（200 个站点 × 5 年逐小时，约 70 MB）。
生成的文件放在本文件旁边的 ep20_files 文件夹里，可以随时删掉。
耗时和内存数字每台电脑都会不同，看相对大小就好。

运行（在本文件所在的文件夹里）：
    uv run --with xarray --with netcdf4 --with dask python ep20_dask.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import time
import tracemalloc
from pathlib import Path

import dask
import numpy as np
import pandas as pd
import xarray as xr

OUT = Path(__file__).with_name("ep20_files")
OUT.mkdir(exist_ok=True)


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


def measure(func):
    """
    运行一个函数，记录耗时和 Python 分配内存的峰值。

    Parameters
    ----------
    func : callable
        不带参数的函数。

    Returns
    -------
    result : object
        func 的返回值。
    seconds : float
        耗时（秒）。
    peak_mb : float
        内存峰值（MB，1 MB = 10**6 字节）。
    """
    tracemalloc.start()
    start = time.perf_counter()
    result = func()
    seconds = time.perf_counter() - start
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return result, seconds, peak / 1e6


def make_big_temps(n_station=200, years=5, seed=0):
    """
    生成放大版的逐小时气温：很多站点、很多年，有季节变化和随机波动。

    Parameters
    ----------
    n_station : int
        站点个数。
    years : int
        年数（每年按 365 天算），从 2022 年 1 月 1 日开始。
    seed : int
        随机种子，保证每次结果一样。

    Returns
    -------
    xarray.Dataset
        变量 temp，维度 (time, station)，单位 °C。
    """
    rng = np.random.default_rng(seed)
    n_time = 24 * 365 * years
    hours = np.arange(n_time)
    season = 15 + 10 * np.sin(2 * np.pi * (hours / 24 / 365.25 - 0.3))
    temp = season[:, None] + rng.normal(0, 3, (n_time, n_station))
    return xr.Dataset(
        {"temp": (("time", "station"), temp, {"units": "°C", "long_name": "气温"})},
        coords={"time": pd.date_range("2022-01-01", periods=n_time, freq="h"),
                "station": np.arange(n_station)})


# %% 1. 小例子：切块与惰性计算
section("1. 小例子")
x = xr.DataArray(np.arange(8.0), dims="x")  # 0, 1, ..., 7
c = x.chunk({"x": 4})  # 切成两块，每块 4 个
print(c)
print("chunks:", c.chunks, "| chunksizes:", dict(c.chunksizes))
print("每块 3 个:", x.chunk({"x": 3}).chunks)  # 不能整除时，最后一块小一点
total = (c + 1).sum()  # 只记下“加 1 再求和”，还没算
print(total)
print("计算图里的任务数:", len(total.__dask_graph__()))
print("compute:", total.compute().item())  # 现在才算：1 + 2 + ... + 8 = 36
print("compute 之后原对象还是:", type(total.data).__name__)

# %% 2. compute、persist、load 的区别
section("2. compute / persist / load")
kept = total.persist()  # 算好以后留在内存里，仍然是 dask 数组
print("persist:", type(kept.data).__name__, "| 任务数:", len(kept.__dask_graph__()))
loaded = c.load()  # 就地读进内存
print("load:", type(loaded.data).__name__, "| c 本身也变了:", type(c.data).__name__)

# %% 3. 放大版数据：NumPy 后端和 Dask 后端
section("3. NumPy 与 Dask")
big_path = OUT / "big.nc"
if not big_path.exists():
    make_big_temps().to_netcdf(big_path)
print(f"文件大小: {big_path.stat().st_size / 1e6:.0f} MB")
_, sec_np, peak_np = measure(lambda: xr.load_dataset(big_path)["temp"].mean("time"))
print(f"NumPy: 全部读进来再算   {sec_np:.2f} s, 峰值 {peak_np:.0f} MB")
_, sec_dk, peak_dk = measure(
    lambda: xr.open_dataset(big_path, chunks={"time": 8760})["temp"].mean("time").compute())
print(f"Dask:  每年一块，多线程 {sec_dk:.2f} s, 峰值 {peak_dk:.0f} MB")
with dask.config.set(scheduler="synchronous"):  # 单线程：一次只处理一块
    _, sec_1, peak_1 = measure(
        lambda: xr.open_dataset(big_path, chunks={"time": 8760})["temp"].mean("time").compute())
print(f"Dask:  每年一块，单线程 {sec_1:.2f} s, 峰值 {peak_1:.0f} MB")

# %% 4. .values 的陷阱
section("4. .values 的陷阱")
d = xr.open_dataset(big_path, chunks={"time": 8760})
print(d["temp"].data)
block = d["temp"].data
print(f"每块 {np.prod(block.chunksize) * block.dtype.itemsize / 1e6:.0f} MB")
m = d["temp"].mean("time")  # 惰性
for k in range(2):
    start = time.perf_counter()
    _ = m.values  # 每次都会触发一次完整计算
    print(f"第 {k + 1} 次 .values: {1000 * (time.perf_counter() - start):.0f} ms")
mp = m.persist()  # 算一次，结果留在内存里
start = time.perf_counter()
_ = mp.values
print(f"persist 之后 .values: {1000 * (time.perf_counter() - start):.1f} ms")

# %% 5. 分块大小
section("5. 分块大小")
for hours in [24, 8760]:
    m2 = xr.open_dataset(big_path, chunks={"time": hours})["temp"].mean("time")
    start = time.perf_counter()
    m2.compute()
    sec = time.perf_counter() - start
    print(f"每块 {hours:5d} 小时: 任务数 {len(m2.__dask_graph__()):5d}, 计算 {sec:.2f} s")

# %% 6. map_blocks：对每一块做自定义处理
section("6. map_blocks")


def to_fahrenheit(block):
    """
    把一块摄氏温度换算成华氏温度，并改写单位。

    Parameters
    ----------
    block : xarray.DataArray
        一块气温数据（单位 °C）。

    Returns
    -------
    xarray.DataArray
        同样形状的华氏温度，attrs 里的 units 改成 °F。
    """
    out = block * 9 / 5 + 32
    out.attrs = {"units": "°F", "long_name": "气温"}
    return out


f = xr.map_blocks(to_fahrenheit, d["temp"])  # 也是惰性的
print("类型:", type(f.data).__name__, "| attrs:", f.attrs, "| 分块:", f.chunks[0][:2], "...")
first_c = float(d["temp"].isel(time=0, station=0))
print(f"第一个值: {first_c:.2f} °C → {float(f.isel(time=0, station=0)):.2f} °F")

# %% 7. chunks 参数怎么写
section("7. chunks 参数")
options = [("不传 chunks", {}), ("chunks=None", {"chunks": None}), ("chunks={}", {"chunks": {}}),
           ('chunks={"time": 8760}', {"chunks": {"time": 8760}})]
for label, kwargs in options:
    with xr.open_dataset(big_path, **kwargs) as ds:
        arr = ds["temp"].variable._data  # 内部属性，只为演示用的是哪种数组
        chunks = ds["temp"].chunks
        n = None if chunks is None else len(chunks[0])  # time 方向切成几块
        print(f"{label:22s} → {type(arr).__name__:18s} 分块: {n}")
