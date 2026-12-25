# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 19 集：Zarr、批量读入与从 txt 构建 Dataset

把散落在一批文本文件里的数据，整理成一个带坐标、带属性的 Dataset：
    read_one(path)                         自己写的函数：读一个 CSV，文件头信息放进坐标和 attrs
    xr.combine_by_coords(parts)            按坐标自动拼起来
    xr.concat(parts, dim="city", join=...) 指定维度拼接，join 决定坐标不一致时怎么办
    ds.to_zarr("a.zarr")                   存成 Zarr：一个文件夹，数据切成很多小块
    xr.open_zarr("a.zarr")                 惰性打开 Zarr，数据是 dask 数组
    xr.open_mfdataset(paths, preprocess=)  一次打开多个文件，惰性拼成一个 Dataset

本集用小例子和第 2 集的 make_weather()。
生成的文件都放在本文件旁边的 ep19_files 文件夹里，可以随时删掉。

运行（在本文件所在的文件夹里）：
    uv run --with xarray --with netcdf4 --with "zarr>=3.1" --with dask python ep19_zarr_batch.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import shutil
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr
from pyscience_xr_data import make_weather

OUT = Path(__file__).with_name("ep19_files")
if OUT.exists():
    shutil.rmtree(OUT)  # 每次运行从头开始
OUT.mkdir()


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


def read_one(path):
    """
    读一个带文件头的 CSV，返回带 city 坐标和单位的 Dataset。

    文件开头几行以 # 开头，写着 "键: 值"，例如 "# city: Beijing"、"# lat: 39.9"、
    "# units: temperature=°C, humidity=%"；后面是普通的 CSV 表格，第一列是 time。

    Parameters
    ----------
    path : pathlib.Path
        CSV 文件路径。

    Returns
    -------
    xarray.Dataset
        维度 (city: 1, time)，带 lat 坐标，每个变量的 attrs 里有 units。
    """
    meta = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.startswith("#"):
                break  # 文件头结束
            key, value = line[1:].split(":", 1)
            meta[key.strip()] = value.strip()
    df = pd.read_csv(path, comment="#", parse_dates=["time"], index_col="time")
    ds = xr.Dataset.from_dataframe(df)  # 每一列变成一个变量，time 变成维度
    for part in meta["units"].split(","):
        name, unit = part.strip().split("=")
        ds[name].attrs["units"] = unit
    ds = ds.expand_dims(city=[meta["city"]])  # 加一个长度为 1 的 city 维度
    return ds.assign_coords(lat=("city", [float(meta["lat"])]))


def write_csv(path, city, lat, table):
    """
    写一个带文件头的 CSV（模拟仪器或网站导出的文件）。

    Parameters
    ----------
    path : pathlib.Path
        要写的文件。
    city : str
        城市名，写进文件头。
    lat : float
        纬度，写进文件头。
    table : pandas.DataFrame
        索引是 time，列是 temperature、humidity、precipitation。

    Returns
    -------
    None
    """
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# city: {city}\n# lat: {lat}\n")
        f.write("# units: temperature=°C, humidity=%, precipitation=mm\n")
        table.to_csv(f)


# %% 1. 小例子：两个 3 天的文件
section("1. 小例子")
small = OUT / "small"
small.mkdir()
times = pd.date_range("2026-01-01", periods=3, freq="D", name="time")
write_csv(small / "Beijing.csv", "Beijing", 39.9,
          pd.DataFrame({"temperature": [2.0, 4.0, 3.0], "humidity": [40.0, 45.0, 42.0],
                        "precipitation": [0.0, 0.0, 1.2]}, index=times))
write_csv(small / "Guangzhou.csv", "Guangzhou", 23.1,
          pd.DataFrame({"temperature": [11.0, 12.5, 10.0], "humidity": [80.0, 78.0, 85.0],
                        "precipitation": [3.4, 0.0, 6.1]}, index=times))
print((small / "Beijing.csv").read_text(encoding="utf-8"))
one = read_one(small / "Beijing.csv")
print(one)
print("单位:", one["temperature"].attrs)
both = xr.concat([read_one(p) for p in sorted(small.glob("*.csv"))], dim="city")
print(both["temperature"])

# %% 2. 正常大小：48 个文件拼回一年的天气
section("2. 48 个文件")
weather = make_weather()
batch = OUT / "batch"
batch.mkdir()
for city in weather.city.values:
    for month in range(1, 13):
        sub = weather.sel(city=city, time=f"2026-{month:02d}")
        table = sub[["temperature", "humidity", "precipitation"]]
        table = table.reset_coords(drop=True).to_pandas()  # 只留三列数据，time 是索引
        write_csv(batch / f"{city}_2026-{month:02d}.csv", city, float(sub["lat"]), table)
files = sorted(batch.glob("*.csv"))
print("文件数:", len(files), "| 前三个:", [p.name for p in files[:3]])
parts = [read_one(p) for p in files]  # 48 个 (city: 1, time: 约 720) 的小 Dataset
combined = xr.combine_by_coords(parts)  # 按 city 和 time 坐标自动拼
print(combined.sizes, "| 城市顺序:", list(combined.city.values))
same = combined["temperature"].sel(city=weather.city).transpose("time", "city")
print("和原始数据一样:", bool(np.allclose(same, weather["temperature"])))
print("单位:", combined["temperature"].attrs, "| lat:", combined["lat"].values)

# %% 3. 存成 Zarr
section("3. Zarr")
store = OUT / "weather.zarr"
combined.chunk({"time": 744}).to_zarr(store, consolidated=False)  # time 每 744 个小时一块
print("Zarr 是一个文件夹:", sorted(p.name for p in store.iterdir()))
n_files = sum(1 for p in store.rglob("*") if p.is_file())
print("里面一共", n_files, "个文件")
z = xr.open_zarr(store, consolidated=False)  # 惰性打开
arr = z["temperature"].data
print("数据类型:", type(arr).__module__.split(".")[0], type(arr).__name__)
print("分块:", z["temperature"].chunks)
mean = z["temperature"].sel(city="Harbin").mean()  # 还没算
print("compute 之前:", type(mean.data).__module__.split(".")[0], type(mean.data).__name__)
print("哈尔滨年平均:", round(float(mean.compute()), 2))  # compute 才真正读、真正算

# %% 4. open_mfdataset：一次打开多个文件
section("4. open_mfdataset")
percity = OUT / "percity"
percity.mkdir()
for city in weather.city.values:
    weather.sel(city=city).drop_vars(["city", "season", "lat", "elevation"]).to_netcdf(
        percity / f"{city}.nc")  # 每个城市一个文件，文件里没有 city 这个维度


def add_city(ds):
    """
    open_mfdataset 的 preprocess 函数：用文件名给 Dataset 加上 city 维度。

    Parameters
    ----------
    ds : xarray.Dataset
        刚打开的一个文件，encoding["source"] 里是它的路径。

    Returns
    -------
    xarray.Dataset
        加了长度为 1 的 city 维度。
    """
    name = Path(ds.encoding["source"]).stem  # "Beijing.nc" → "Beijing"
    return ds.expand_dims(city=[name])


paths = sorted(percity.glob("*.nc"))
mf = xr.open_mfdataset(paths, combine="nested", concat_dim="city", preprocess=add_city)
print(mf["temperature"])
gz_july = mf["temperature"].sel(city="Guangzhou", time="2026-07").mean()
print("广州 7 月平均:", round(float(gz_july), 2))
mf.close()

# %% 5. 常见坑：坐标不一致时的 join
section("5. join")
a = parts[0].isel(time=slice(0, 3))  # 北京 1 月 1 日 0–2 点
b = parts[12].isel(time=slice(1, 4))  # 广州 1 月 1 日 1–3 点
print("a 的时间:", a.time.dt.hour.values, "| b 的时间:", b.time.dt.hour.values)
try:
    xr.concat([a, b], dim="city", join="exact")
except ValueError as err:
    print(type(err).__name__ + ":", str(err).split(" where")[0])
outer = xr.concat([a, b], dim="city", join="outer")
print("outer:", outer.sizes["time"], "个时刻,", int(outer["temperature"].isnull().sum()), "个 NaN")
inner = xr.concat([a, b], dim="city", join="inner")
print("inner:", inner.sizes["time"], "个时刻")
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    xr.concat([a, b], dim="city")  # 不写 join
print("不写 join:", caught[0].category.__name__ + ":", str(caught[0].message).split(". ")[0])
print("生成的文件夹:", sorted(p.name for p in OUT.iterdir()))
