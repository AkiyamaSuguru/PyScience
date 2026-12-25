# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 18 集：netCDF 与 CF 约定（自描述的数据文件）

把 Dataset 存成 netCDF 文件，再原样读回来：
    ds.to_netcdf("a.nc")                         存盘：数据、维度、坐标、attrs 一起写进文件
    xr.open_dataset("a.nc")                      惰性打开：先读“目录”，用到数据时才读
    xr.load_dataset("a.nc")                      立刻全部读进内存，并关闭文件
    with xr.open_dataset("a.nc") as f: ...       用完自动关闭
    ds.to_netcdf("b.nc", encoding={...})         encoding 管“怎么存”：压缩、类型、缩放、缺测值
    xr.open_dataset("b.nc", decode_cf=False)     不解码，看文件里原样存的数

本集用一个小 Dataset、第 2 集的 make_weather()，以及一个临时生成的大文件。
生成的文件都放在本文件旁边的 ep18_files 文件夹里，可以随时删掉。

运行（在本文件所在的文件夹里）：
    uv run --with xarray --with netcdf4 python ep18_netcdf.py
或者装好 xarray 和 netCDF4 之后：
    python ep18_netcdf.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import time
import tracemalloc
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr
from pyscience_xr_data import make_weather

OUT = Path(__file__).with_name("ep18_files")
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


def kb(path):
    """
    返回文件大小，单位 kB（1 kB = 1000 字节），保留整数。

    Parameters
    ----------
    path : pathlib.Path
        文件路径。

    Returns
    -------
    int
        文件大小（kB）。
    """
    return round(path.stat().st_size / 1000)


# %% 1. 小例子：存盘再读回来
section("1. 存盘再读回来")
temp = xr.DataArray([[2.0, 4.0, 3.0], [11.0, 12.5, 10.0]], dims=("city", "day"),
                    coords={"city": ["Beijing", "Guangzhou"], "day": [1, 2, 3]},
                    attrs={"units": "°C", "long_name": "气温"})
ds = xr.Dataset({"temp": temp}, attrs={"title": "两个城市 3 天的气温（模拟）"})
ds.to_netcdf(OUT / "tiny.nc")  # 维度、坐标、attrs 一起写进文件
back = xr.open_dataset(OUT / "tiny.nc")  # 惰性打开：数据先不读
print(back)
print("单位还在:", back["temp"].attrs)
print("和原来一样:", back.identical(ds))
back.close()  # 用完关闭文件

# %% 2. 对比 CSV
section("2. 对比 CSV")
ds.to_dataframe().to_csv(OUT / "tiny.csv")
print((OUT / "tiny.csv").read_text())
print(pd.read_csv(OUT / "tiny.csv").columns.tolist())  # 单位、说明、标题都没有了

# %% 3. 惰性读取与关闭文件
section("3. 惰性读取与关闭文件")
f = xr.open_dataset(OUT / "tiny.nc")
print("打开后在内存里吗:", f["temp"].variable._in_memory)  # 下划线开头是内部属性，这里只为演示
f.load()  # 现在才真正读进内存
print("load 之后:", f["temp"].variable._in_memory)
f.close()
with xr.open_dataset(OUT / "tiny.nc") as f:  # with 结束时自动关闭
    print("北京 3 天平均:", float(f["temp"].sel(city="Beijing").mean()))
loaded = xr.load_dataset(OUT / "tiny.nc")  # 一步读进内存并关闭文件
print("load_dataset:", loaded["temp"].variable._in_memory)

# %% 4. 正常大小：一年的逐小时天气，压缩前后
section("4. 压缩前后")
weather = make_weather()  # (time: 8760, city: 4)
weather.to_netcdf(OUT / "weather.nc")
enc_zlib = {name: {"zlib": True, "complevel": 4} for name in weather.data_vars}
weather.to_netcdf(OUT / "weather_zlib.nc", encoding=enc_zlib)  # 无损压缩
enc_int16 = {name: {"dtype": "int16", "scale_factor": 0.1, "_FillValue": -9999, "zlib": True}
             for name in weather.data_vars}
weather.to_netcdf(OUT / "weather_int16.nc", encoding=enc_int16)  # 存成整数，精度 0.1
for name in ["weather.nc", "weather_zlib.nc", "weather_int16.nc"]:
    print(f"{name:18s} {kb(OUT / name):5d} kB")

# %% 5. attrs 和 encoding
section("5. attrs 和 encoding")
with xr.open_dataset(OUT / "weather_int16.nc") as w:
    t = w["temperature"]
    print("attrs:", t.attrs)
    print("encoding:", {k: t.encoding[k] for k in ["dtype", "scale_factor", "_FillValue", "zlib"]})
    print("读回来的 dtype:", t.dtype)
    print("最大误差:", round(float(abs(t - weather["temperature"]).max()), 3))
with xr.open_dataset(OUT / "weather_int16.nc", decode_cf=False) as raw:  # 不解码
    print("文件里原样存的:", raw["temperature"].dtype, raw["temperature"].values[:3, 0])
    print("时间原样存的:", raw["time"].values[:3], raw["time"].attrs["units"])  # CF 约定的时间写法
print("原始数据:", weather["temperature"].values[:3, 0])

# %% 6. 打开大文件几乎不占内存
section("6. 惰性读取大文件")
rng = np.random.default_rng(0)
big = xr.Dataset({"temp": (("time", "station"), rng.normal(15, 8, (8760, 500)))},
                 coords={"time": pd.date_range("2026-01-01", periods=8760, freq="h"),
                         "station": np.arange(500)})
big.to_netcdf(OUT / "big.nc")
print(f"文件大小: {kb(OUT / 'big.nc') / 1000:.0f} MB")
del big
tracemalloc.start()  # 记录 Python 分配的内存
start = time.perf_counter()
b = xr.open_dataset(OUT / "big.nc")
used = tracemalloc.get_traced_memory()[0]
print(f"打开: {1000 * (time.perf_counter() - start):.0f} ms, 内存 {used / 1e6:.1f} MB")
one = float(b["temp"].isel(station=0).mean())  # 只读一个站
print(f"读一个站之后: 内存 {tracemalloc.get_traced_memory()[0] / 1e6:.1f} MB, 平均 {one:.2f}")
b.load()
print(f"全部 load 之后: 内存 {tracemalloc.get_traced_memory()[0] / 1e6:.0f} MB")
b.close()
tracemalloc.stop()

# %% 7. 后端
section("7. 后端")
print(list(xr.backends.list_engines()))  # 本机可用的读写后端
ds.to_netcdf(OUT / "tiny3.nc", engine="scipy")  # scipy 只能读写老的 netCDF3 格式
with xr.open_dataset(OUT / "tiny3.nc", engine="scipy") as f:  # 用 engine= 指定
    print("scipy 读出来:", f["temp"].attrs, "| day 的类型:", f["day"].dtype)  # netCDF3 没有 int64
try:
    xr.open_dataset(OUT / "tiny.nc", engine="scipy")  # 默认存的是 netCDF4 格式
except TypeError as err:
    print("TypeError: tiny.nc", str(err).splitlines()[0].split(".nc ")[-1])

# %% 8. 常见坑
section("8. 常见坑")
still_open = xr.open_dataset(OUT / "tiny.nc")
try:
    ds.to_netcdf(OUT / "tiny.nc")  # 文件还开着，又要覆盖它
except PermissionError as err:
    print("PermissionError:", err.strerror)
still_open.close()
try:
    weather.stack(z=("time", "city")).to_netcdf(OUT / "stacked.nc")  # MultiIndex 不能直接写
except NotImplementedError as err:
    print("NotImplementedError:", str(err).split(" Instead")[0])
try:
    xr.Dataset({"x": ("i", np.array([{"a": 1}, None], dtype=object))}).to_netcdf(OUT / "obj.nc")
except ValueError as err:
    print("ValueError:", err)
print("生成的文件:", sorted(p.name for p in OUT.iterdir()))
