# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 18 集：netCDF 与 CF 约定：把整个 Dataset 存进文件

把 Dataset 存成 netCDF 文件，再原样读回来：和 CSV 比较，看打开文件时先读了什么，压缩和整数存
法怎么写，attrs 与 encoding 有什么区别，最后看两种常见的报错。

在本文件夹里运行：
``uv run --with xarray --with netcdf4 --with scipy python ep18_netcdf.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 一个带单位的小 Dataset
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ds = xr.Dataset(
    {"temp": (("city", "day"), [[2.0, 4.0, 3.0], [6.0, 9.0, 8.0]])},
    coords={"city": ["Beijing", "Shanghai"], "day": [1, 2, 3]},
    attrs={"title": "两个城市三天的气温"},
)
ds.temp.attrs = {"long_name": "气温", "units": "degC"}

# %% [2] 存盘：一行
ds.to_netcdf("tiny.nc")
print(Path("tiny.nc").exists())

# %% [3] 读回来
back = xr.open_dataset("tiny.nc")
print(back)

# %% [4] 和原来一模一样吗
print(back.temp.attrs)
print(back.identical(ds))
back.close()

# %% [5] 换成 CSV 会丢什么
ds.to_dataframe().to_csv("tiny.csv")
print(Path("tiny.csv").read_text(encoding="utf-8"))

# %% [6] 看看文件里写了什么
with xr.open_dataset("tiny.nc") as f:
    f.info()

# %% [7] 打开以后，数还没有读进来
f = xr.open_dataset("tiny.nc")
print(f.temp)

# %% [8] 用到了，才真正去读
f.load()
print(f.temp.values)
f.close()

# %% [9] 用 with，自动关闭
with xr.open_dataset("tiny.nc") as f:
    print(float(f.temp.sel(city="Beijing").mean()))

# %% [10] 一步读进内存
print(xr.load_dataset("tiny.nc").temp.values)

# %% [11] 造一份大一点的数据
time = pd.date_range("2026-01-01", periods=8760, freq="h")
k = np.arange(8760)
rng = np.random.default_rng(0)
wave = 12 - 15 * np.cos(2 * np.pi * k / 8760) + 4 * np.sin(2 * np.pi * k / 24)
values = (wave + rng.normal(0, 1, 8760)).round(1)
big = xr.Dataset({"temp": ("time", values)}, coords={"time": time})
big.temp.attrs = {"long_name": "气温", "units": "degC"}

# %% [12] 直接存，看文件多大
big.to_netcdf("plain.nc")
print(Path("plain.nc").stat().st_size // 1000, "kB")

# %% [13] 压缩
enc = {"temp": {"zlib": True, "complevel": 4}}
big.to_netcdf("zlib.nc", encoding=enc)
print(Path("zlib.nc").stat().st_size // 1000, "kB")

# %% [14] 用整数存，再压缩
enc = {"temp": {"dtype": "int16", "scale_factor": 0.1, "_FillValue": -9999, "zlib": True}}
big.to_netcdf("pack.nc", encoding=enc)
print(Path("pack.nc").stat().st_size // 1000, "kB")

# %% [15] 读回来差多少
p = xr.load_dataset("pack.nc")
print(p.temp.values[:4], values[:4])
print(float(abs(p.temp - big.temp).max()) < 1e-6)

# %% [16] 位数多了会丢
fine = xr.Dataset({"temp": ("time", [2.37, -1.24])})
fine.to_netcdf("fine.nc", encoding=enc)
print(xr.load_dataset("fine.nc").temp.values)

# %% [17] attrs 和 encoding
print(p.temp.attrs)
for key in ["dtype", "scale_factor", "_FillValue", "zlib"]:
    print(key, p.temp.encoding[key])

# %% [18] 看文件里原样存的数
raw = xr.load_dataset("pack.nc", decode_cf=False)
print(raw.temp.values[:4], raw.temp.dtype)
print(raw.time.values[:4], raw.time.attrs["units"])

# %% [19] 空值也能存
g = xr.Dataset({"temp": ("time", [1.5, np.nan, 2.5])})
g.to_netcdf("gap.nc", encoding=enc)
print(xr.load_dataset("gap.nc", decode_cf=False).temp.values)
print(xr.load_dataset("gap.nc").temp.values)

# %% [20] 只读需要的一段
with xr.open_dataset("plain.nc") as f:
    july = f.temp.sel(time="2026-07")
    print(july.size, f.temp.size)
    print(round(float(july.mean()), 2))

# %% [21] 一个大一点的文件：500 个站点
import tracemalloc

wide = xr.DataArray(rng.normal(15, 5, (500, 8760)), dims=("station", "time"), name="temp")
wide.to_netcdf("wide.nc")
print(round(wide.nbytes / 1e6), "MB")

# %% [22] 每一步用了多少内存
tracemalloc.start()
f = xr.open_dataset("wide.nc")
print("打开", round(tracemalloc.get_traced_memory()[0] / 1e6, 1), "MB")
one = float(f.temp.isel(station=0).mean())
print("算一个站", round(tracemalloc.get_traced_memory()[0] / 1e6, 1), "MB")
f.load()
print("全部读入", round(tracemalloc.get_traced_memory()[0] / 1e6, 1), "MB")
tracemalloc.stop()
f.close()

# %% [23] 谁在真正读写文件
print(list(xr.backends.list_engines()))
print(xr.open_dataset("tiny.nc", engine="netcdf4").sizes)

# %% [24] 换一个引擎，存成老格式
ds.to_netcdf("old.nc", engine="scipy")
print(ds.day.dtype, xr.load_dataset("old.nc", engine="scipy").day.dtype)

# %% [25] 老引擎读不了新格式
try:
    xr.open_dataset("tiny.nc", engine="scipy")
except TypeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [26] 多层索引要先拆开
try:
    s = ds.stack(point=("city", "day"))
    s.to_netcdf("s.nc")
except NotImplementedError as e:
    print(f"{type(e).__name__}: {e}")

# %% [27] 用 reset_index 拆开
s.reset_index("point").to_netcdf("s.nc")
print(list(xr.load_dataset("s.nc").coords))

# %% [28] 文件还开着，又去覆盖它
try:
    f = xr.open_dataset("tiny.nc")
    ds.to_netcdf("tiny.nc")
except PermissionError as e:
    print(f"{type(e).__name__}: {e}")

# %% [29] 先关掉再写
f.close()
ds.to_netcdf("tiny.nc")
print(Path("tiny.nc").exists())

# %% [30] 不能存任意的 Python 对象
try:
    note = xr.Dataset({"note": ("city", [{"who": "A"}, {"who": "B"}])})
    note.to_netcdf("note.nc")
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [31] 练一练
one = big.isel(time=slice(0, 24))
one.to_netcdf("day1.nc")
with xr.open_dataset("day1.nc") as f:
    print(f.temp.size, f.temp.attrs["units"], round(float(f.temp.max()), 1))
