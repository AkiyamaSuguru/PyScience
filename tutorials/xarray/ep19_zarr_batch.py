# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 19 集：批量读入：一堆文件变成一个 Dataset，再存成 Zarr

批量读入：把一堆带文件头的 CSV 变成一个带坐标、带单位的 Dataset；一次打开多个 netCDF 文件；
再存成 Zarr，看它在硬盘上怎么切块。文件全部由屏幕上的代码写出。

在本文件夹里运行：
``uv run --with xarray --with netcdf4 --with dask --with zarr python ep19_zarr_batch.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 写两个带文件头的 CSV
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

Path("raw").mkdir(exist_ok=True)
bj = """# city: Beijing
# units: degC
date,temp
2026-01-01,-2.0
2026-01-02,-1.0
"""
sh = """# city: Shanghai
# units: degC
date,temp
2026-01-01,6.0
2026-01-02,7.5
"""
Path("raw/Beijing.csv").write_text(bj, encoding="utf-8")
Path("raw/Shanghai.csv").write_text(sh, encoding="utf-8")

# %% [2] 读文件头：先看一行怎么拆
line = "# city: Beijing"
key, value = line[1:].split(":", 1)
print(key.strip(), value.strip())

# %% [3] 把所有文件头收进一个字典
meta = {}
for line in bj.splitlines():
    if line.startswith("#"):
        key, value = line[1:].split(":", 1)
        meta[key.strip()] = value.strip()
print(meta)


# %% [4] 写一个读文件的函数
def read_one(path):
    """
    读一个带文件头的 CSV，变成 Dataset。

    Parameters
    ----------
    path : str or pathlib.Path
        文件的位置。

    Returns
    -------
    xarray.Dataset
        变量 temp，维度 (city, date)，单位放在 attrs 里。
    """
    meta = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            key, value = line[1:].split(":", 1)
            meta[key.strip()] = value.strip()
    df = pd.read_csv(path, comment="#", parse_dates=["date"], index_col="date")
    ds = df.to_xarray()
    ds.temp.attrs["units"] = meta["units"]
    return ds.expand_dims(city=[meta["city"]])

# %% [5] 先试一个文件
print(read_one("raw/Beijing.csv"))

# %% [6] 找到所有文件，再拼起来
files = sorted(Path("raw").glob("*.csv"))
print([p.name for p in files])
both = xr.concat([read_one(p) for p in files], dim="city", join="exact")
print(both.temp.to_pandas())
print(both.temp.attrs)

# %% [7] 写 6 个文件：2 个城市 × 3 个月
Path("months").mkdir(exist_ok=True)
base = {"Beijing": -2, "Shanghai": 6}
for city in base:
    for month in [1, 2, 3]:
        days = pd.date_range(f"2026-{month:02d}-01", periods=28, name="date")
        df = pd.DataFrame({"temp": base[city] + month * 3 + np.arange(28) * 0.1}, index=days)
        text = f"# city: {city}\n# units: degC\n" + df.round(1).to_csv()
        Path(f"months/{city}_{month}.csv").write_text(text, encoding="utf-8")
print(len(list(Path("months").glob("*.csv"))))

# %% [8] 打开一个看看
print(Path("months/Beijing_1.csv").read_text(encoding="utf-8")[:75])

# %% [9] 自动拼好
parts = [read_one(p) for p in sorted(Path("months").glob("*.csv"))]
allday = xr.combine_by_coords(parts, join="exact")
print(allday.sizes)
print(allday.temp.groupby("date.month").mean().round(2).to_pandas())

# %% [10] 文件头再复杂一点
gz = """# city: Guangzhou
# lat: 23.1
# units: temp=degC, hum=%
date,temp,hum
2026-01-01,14.0,70
2026-01-02,15.0,72
"""
Path("rich.csv").write_text(gz, encoding="utf-8")


# %% [11] 几个单位，加上纬度
def read_rich(path):
    """
    读一个文件头里有纬度、有好几个单位的 CSV。

    Parameters
    ----------
    path : str or pathlib.Path
        文件的位置。

    Returns
    -------
    xarray.Dataset
        每一列是一个变量，维度 (city, date)，lat 是城市的坐标。
    """
    meta = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            key, value = line[1:].split(":", 1)
            meta[key.strip()] = value.strip()
    ds = pd.read_csv(path, comment="#", parse_dates=["date"], index_col="date").to_xarray()
    for part in meta["units"].split(","):
        name, unit = part.split("=")
        ds[name.strip()].attrs["units"] = unit.strip()
    ds = ds.expand_dims(city=[meta["city"]])
    return ds.assign_coords(lat=("city", [float(meta["lat"])]))

# %% [12] 看看结果
r = read_rich("rich.csv")
print(r)
print(r.temp.attrs, r.hum.attrs)

# %% [13] 每个城市存成一个 netCDF 文件
Path("nc").mkdir(exist_ok=True)
for city in ["Beijing", "Shanghai"]:
    allday.sel(city=city, drop=True).to_netcdf(f"nc/{city}.nc")


# %% [14] 从文件名里拿到城市
def add_city(ds):
    """
    给一个文件的数据加上 city 维度，城市名取自文件名。

    Parameters
    ----------
    ds : xarray.Dataset
        刚打开的一个文件。

    Returns
    -------
    xarray.Dataset
        多了 city 维度的数据。
    """
    name = Path(ds.encoding["source"]).stem
    return ds.expand_dims(city=[name])

# %% [15] 一次打开多个文件
paths = sorted(Path("nc").glob("*.nc"))
mf = xr.open_mfdataset(
    paths, combine="nested", concat_dim="city", preprocess=add_city, join="exact"
)
print(mf.temp)

# %% [16] 真正用到时才读
print(float(mf.temp.sel(city="Shanghai").mean().compute().round(2)))
mf.close()

# %% [17] 存成 Zarr：切成小块
allday.chunk(date=28).to_zarr("temp.zarr", mode="w", consolidated=False)
for p in sorted(Path("temp.zarr").rglob("*")):
    if p.is_file():
        print(p.relative_to("temp.zarr"))

# %% [18] 再打开
z = xr.open_zarr("temp.zarr", consolidated=False)
print(z.temp.chunks)
print(z.temp.sel(date="2026-02-01").values)

# %% [19] 往后追加新的一个月
days = pd.date_range("2026-04-01", periods=28, name="date")
april = xr.DataArray(
    np.full((2, 28), 20.0),
    dims=("city", "date"),
    coords={"city": ["Beijing", "Shanghai"], "date": days},
    name="temp",
).to_dataset()
april.drop_vars("city").to_zarr("temp.zarr", append_dim="date", consolidated=False)
z = xr.open_zarr("temp.zarr", consolidated=False)
print(z.sizes)
print(z.temp.sel(date="2026-04").mean("date").values, z.date.values[-1])

# %% [20] 坐标对不上
try:
    late = read_one("raw/Shanghai.csv").isel(date=[1])
    xr.concat([read_one("raw/Beijing.csv"), late], dim="city", join="exact")
except xr.AlignmentError as e:
    print(f"{type(e).__name__}: {e}")

# %% [21] 并集和交集
a = read_one("raw/Beijing.csv")
print(xr.concat([a, late], dim="city", join="outer").temp.to_pandas())
print(xr.concat([a, late], dim="city", join="inner").temp.to_pandas())

# %% [22] 练一练
gz = bj.replace("Beijing", "Guangzhou").replace("-2.0", "14.0").replace("-1.0", "15.0")
Path("raw/Guangzhou.csv").write_text(gz, encoding="utf-8")
files = sorted(Path("raw").glob("*.csv"))
print(xr.concat([read_one(p) for p in files], dim="city", join="exact").temp.to_pandas())
