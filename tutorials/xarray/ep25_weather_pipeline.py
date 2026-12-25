# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 25 集：实战一——城市天气一年的全流程

从一批“仪器导出的” CSV 文件出发（4 个城市 × 12 个月 = 48 个文件，里面有缺失值和故障读数），
走完一遍完整的处理流程：
    读入并拼接      pd.read_csv → xr.Dataset.from_dataframe → xr.combine_by_coords
    检查            isnull().sum()、找出明显错误的读数
    清洗            where 把错误读数变成 NaN，interpolate_na 按时间补短的缺口
    重采样          resample(time="1D") 求日平均，resample(time="MS") 求月平均
    距平            groupby("time.month") 算“每天比同月平均高多少”
    出图            .plot(hue="city")、.plot(col="city", col_wrap=2)
    存盘            to_netcdf，再读回检查
每一步的中间结果都作为新变量放回同一个 Dataset，方便回头查。最后用纯 NumPy 写一遍“算距平”对照。

运行（在本文件所在的文件夹里；出图需要 matplotlib，存 netCDF 需要 netCDF4）：
    uv run --with xarray --with matplotlib --with netCDF4 python ep25_weather_pipeline.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import shutil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 不弹窗口，直接存成图片
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr
from matplotlib import font_manager
from pyscience_xr_data import make_weather

OUT = Path("ep25_files")  # 本集写出的文件都放在这个文件夹里
shutil.rmtree(OUT, ignore_errors=True)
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


def use_chinese_font():
    """
    在本机已经装好的字体里，挑一个能显示中文的，设为 matplotlib 的默认字体。

    Parameters
    ----------
    None

    Returns
    -------
    str or None
        选中的字体名；一个都没找到时返回 None（中文会显示成方框）。
    """
    candidates = [
        "Noto Sans CJK SC",
        "Microsoft YaHei",
        "SimHei",
        "PingFang SC",
        "Heiti SC",
        "Source Han Sans SC",
        "WenQuanYi Micro Hei",
    ]
    installed = {f.name for f in font_manager.fontManager.ttflist}
    for name in candidates:
        if name in installed:
            plt.rcParams["font.sans-serif"] = [name] + plt.rcParams["font.sans-serif"]
            plt.rcParams["axes.unicode_minus"] = False
            return name
    return None


def read_one(path):
    """
    读一个城市一个月的 CSV，变成带 city 维度的 Dataset。

    文件名是 "城市_年-月.csv"，例如 "Beijing_2026-01.csv"；文件里第一列是 time，
    后面是 temperature、humidity、precipitation 三列。

    Parameters
    ----------
    path : pathlib.Path
        CSV 文件路径。

    Returns
    -------
    xarray.Dataset
        维度 (city: 1, time: 这个月的小时数)。
    """
    city = path.stem.split("_")[0]  # 文件名下划线前面那段就是城市名
    df = pd.read_csv(path, parse_dates=["time"], index_col="time")
    ds = xr.Dataset.from_dataframe(df)  # 每一列变成一个变量，time 变成维度
    return ds.expand_dims(city=[city])  # 加一个长度为 1 的 city 维度


def write_month_files(weather, folder):
    """
    把一年的天气按“城市 × 月份”写成一个个 CSV，模拟仪器每月导出的文件。

    Parameters
    ----------
    weather : xarray.Dataset
        维度 (time, city) 的天气数据。
    folder : pathlib.Path
        存放 CSV 的文件夹。

    Returns
    -------
    int
        写出的文件个数。
    """
    n = 0
    for city in weather.city.values:
        for month in range(1, 13):
            sub = weather.sel(city=city, time=f"2026-{month:02d}")
            table = sub[["temperature", "humidity", "precipitation"]].reset_coords(drop=True)
            table.to_pandas().to_csv(folder / f"{city}_2026-{month:02d}.csv")
            n += 1
    return n


use_chinese_font()

# %% 1. 小例子：先在 6 个数上把清洗步骤看明白
section("1. 小例子：清洗 6 个数")
t6 = xr.DataArray(
    [2.0, np.nan, 4.0, 99.9, 6.0, 7.0],
    dims="time",
    coords={"time": pd.date_range("2026-01-01", periods=6, freq="h")},
    name="temperature",
)
print("原始：", t6.values)
step1 = t6.where(t6 < 60)  # 条件为 True 的保留，False 的变成 NaN
print("where(t < 60)：", step1.values)
step2 = step1.interpolate_na("time")  # 沿时间用前后两个值线性补
print("interpolate_na：", step2.values)

# 变体：缺口太长就不补
gap = xr.DataArray(
    [1.0, np.nan, np.nan, np.nan, np.nan, 6.0],
    dims="time",
    coords={"time": pd.date_range("2026-01-01", periods=6, freq="h")},
)
print("不限缺口：", gap.interpolate_na("time").values)
print("max_gap='3h'：", gap.interpolate_na("time", max_gap="3h").values)

# %% 2. 准备一批“仪器导出”的 CSV
section("2. 48 个 CSV 文件")
raw_truth = make_weather(dirty=True)  # 有缺失值和 99.9 °C 故障读数的一年天气
csv_dir = OUT / "csv"
csv_dir.mkdir()
print("写出文件数：", write_month_files(raw_truth, csv_dir))
files = sorted(csv_dir.glob("*.csv"))
print("前三个文件：", [p.name for p in files[:3]])
print("Beijing_2026-01.csv 前 3 行：")
print("".join((csv_dir / "Beijing_2026-01.csv").read_text(encoding="utf-8").splitlines(True)[:3]))

# %% 3. 读入并拼成一个 Dataset
section("3. 读入并拼接")
parts = [read_one(p) for p in files]  # 48 个小 Dataset
ds = xr.combine_by_coords(parts)  # 按 city 和 time 坐标自动拼好、排好序
ds = ds.transpose("time", "city")
ds["temperature"].attrs["units"] = "°C"
print("维度：", dict(ds.sizes), " 城市顺序：", list(ds.city.values))
print("时间范围：", str(ds.time.values[0])[:16], "到", str(ds.time.values[-1])[:16])

# %% 4. 检查：缺了多少、坏了多少
section("4. 检查")
print("缺失值个数：", {k: int(v) for k, v in ds.isnull().sum().items()})
bad = ds["temperature"] > 60  # 气温超过 60 °C 一定是传感器故障
print("故障读数个数：", int(bad.sum()), " 最大值：", float(ds["temperature"].max()))
print("各城市故障读数：", dict(zip(ds.city.values, bad.sum("time").values.tolist())))
print("不清洗时北京年平均：", round(float(ds["temperature"].sel(city="Beijing").mean()), 3))

# %% 5. 清洗：where + interpolate_na，结果放回同一个 Dataset
section("5. 清洗")
ds["temp_clean"] = ds["temperature"].where(ds["temperature"] < 60)
ds["temp_clean"] = ds["temp_clean"].interpolate_na("time", max_gap="3h")
ds["temp_clean"].attrs = {"units": "°C", "long_name": "清洗后的气温"}
print("清洗后还缺：", int(ds["temp_clean"].isnull().sum()))
print("清洗后最大值：", float(ds["temp_clean"].max()))
print("清洗后北京年平均：", round(float(ds["temp_clean"].sel(city="Beijing").mean()), 3))
print("Dataset 里的变量：", list(ds.data_vars))

# %% 6. 重采样：日平均、月平均
section("6. 重采样")
daily = ds["temp_clean"].resample(time="1D").mean()
monthly = ds["temp_clean"].resample(time="MS").mean()
print("daily 维度：", dict(daily.sizes), " monthly 维度：", dict(monthly.sizes))
print("各城市 7 月平均：", monthly.sel(time="2026-07").squeeze().round(1).to_pandas().to_dict())
print("各城市 1 月平均：", monthly.sel(time="2026-01").squeeze().round(1).to_pandas().to_dict())

# %% 7. 距平：每天比同月平均高多少
section("7. 距平")
clim = daily.groupby("time.month").mean()  # 每个月的平均，维度 (month: 12, city: 4)
anom = daily.groupby("time.month") - clim  # 每一天减去它所在月份的平均
anom.attrs = {"units": "°C", "long_name": "日平均气温距平"}
print("clim 维度：", dict(clim.sizes), " anom 维度：", dict(anom.sizes))
print("每个城市距平的平均（应该接近 0）：", anom.mean("time").round(6).to_pandas().to_dict())
hot = anom.idxmax("time")  # 每个城市“比同月平均高得最多”的那一天
for c in ds.city.values:
    print(f"  {c}: {str(hot.sel(city=c).values)[:10]} 高出 {float(anom.sel(city=c).max()):.1f} °C")
# 变体：按季节的距平
season_anom = daily.groupby("time.season") - daily.groupby("time.season").mean()
print("按季节的距平，北京第一天：", round(float(season_anom.sel(city="Beijing")[0]), 2))

# %% 8. 出图
section("8. 出图")
monthly.attrs = {"units": "°C", "long_name": "月平均气温"}
monthly.plot(hue="city", marker="o", figsize=(8, 4))
plt.title("4 个城市的月平均气温（2026，模拟）")
plt.tight_layout()
plt.savefig(OUT / "monthly.png", dpi=150)
plt.close("all")
g = anom.plot(col="city", col_wrap=2, figsize=(10, 6), color="tab:orange")
plt.savefig(OUT / "anomaly.png", dpi=150)
plt.close("all")
print("图已保存：", sorted(p.name for p in OUT.glob("*.png")))

# %% 9. 存盘
section("9. 存盘")
ds["daily"] = daily.rename(time="day")  # 日平均的时间轴和逐小时不同，换个维度名放进去
ds["anomaly"] = anom.drop_vars("month").rename(time="day")
nc = OUT / "weather_2026_clean.nc"
ds.to_netcdf(nc)
back = xr.open_dataset(nc)
print("文件大小：", round(nc.stat().st_size / 1024), "KB")
print("读回的变量：", list(back.data_vars))
print("读回和原来一样：", back.identical(ds))
back.close()

# %% 10. 对照：纯 NumPy 算距平
section("10. 纯 NumPy 对照")
arr = ds["temperature"].values  # (time: 8760, city: 4)
arr = np.where(arr < 60, arr, np.nan)  # 第 0 轴是时间，第 1 轴是城市——要自己记住
day_mean = np.nanmean(arr.reshape(365, 24, 4), axis=1)  # (365, 4)：一天 24 小时，要自己算
days = pd.date_range("2026-01-01", periods=365, freq="D")
months = days.month.to_numpy()  # 每一天是几月，也要自己生成
np_anom = np.empty_like(day_mean)
for m in range(1, 13):
    rows = months == m  # 这个月的那些天
    np_anom[rows] = day_mean[rows] - np.nanmean(day_mean[rows], axis=0)
# NumPy 版没有做插值补缺，所以只比两边都有值的地方
both = ~np.isnan(np_anom) & ~np.isnan(anom.values)
print("两边都有值的天数×城市：", int(both.sum()), "/", both.size)
print("最大差别：", round(float(np.abs(np_anom - anom.values)[both].max()), 3), "°C")

# %% 11. 常见坑
section("11. 常见坑")
# 坑 1：不清洗就做统计
raw_max = ds["temperature"].resample(time="1D").max()  # 每天的最高温
print("坑 1 不清洗求日最高温，等于 99.9 °C 的天数：", int((raw_max == 99.9).sum()))
print(
    "    北京年平均：不清洗",
    round(float(ds["temperature"].sel(city="Beijing").mean()), 3),
    "清洗后",
    round(float(ds["temp_clean"].sel(city="Beijing").mean()), 3),
)
# 坑 2：where 的条件写反，留下的反而是坏数据
wrong = ds["temperature"].where(ds["temperature"] > 60)
print("坑 2 条件写反，留下的个数：", int(wrong.notnull().sum()))
# 坑 3：用 resample 的月平均直接去减日平均，时间坐标对不上
oops = daily - monthly
print("坑 3 daily - monthly 的时间长度：", oops.sizes["time"], "（只剩每月 1 号）")
# 坑 4：不限缺口地插值，会凭空编出一长段数据
long_gap = ds["temperature"].where(ds["temperature"] < 60).copy()
long_gap.loc[{"time": slice("2026-03-01", "2026-03-03"), "city": "Harbin"}] = np.nan  # 停电三天
filled = long_gap.interpolate_na("time")
limited = long_gap.interpolate_na("time", max_gap="3h")
print(
    "坑 4 哈尔滨 3 月 1–3 日 72 小时：不限缺口补了",
    int(filled.sel(time=slice("2026-03-01", "2026-03-03"), city="Harbin").notnull().sum()),
    "个，max_gap='3h' 补了",
    int(limited.sel(time=slice("2026-03-01", "2026-03-03"), city="Harbin").notnull().sum()),
    "个",
)
