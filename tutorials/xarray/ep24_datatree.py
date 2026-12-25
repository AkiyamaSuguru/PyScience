# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 24 集：DataTree——层级组织的数据

一个项目里常常有好几个 Dataset：原始数据、处理结果、说明信息……
DataTree 把它们像文件夹一样装进一棵树，每个节点（node）就是一个 Dataset：
    xr.DataTree.from_dict({"/raw/temps": ds1, "/results": ds2})   按路径建树
    tree["raw/temps"]                     按路径取一个节点（还是 DataTree）
    tree["raw/temps/temperature"]         路径最后一段是变量名时，取到 DataArray
    "raw/temps" in tree                   检查路径在不在树里
    node.dataset / node.to_dataset()      把节点里的数据拿出来（前者只读视图，后者普通 Dataset）
    xr.map_over_datasets(func, tree)      对每个节点的 Dataset 调用同一个函数
    tree.to_netcdf("x.nc") / xr.open_datatree("x.nc")   存成带分组（group）的文件，再读回整棵树

运行（在本文件所在的文件夹里；存 netCDF 分组需要 netCDF4，存 Zarr 需要 zarr）：
    uv run --with xarray --with netCDF4 --with zarr python ep24_datatree.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import shutil
import warnings
from pathlib import Path

import xarray as xr
from pyscience_xr_data import make_scores_long, make_temps, make_weather

OUT = Path("ep24_files")  # 本集写出的文件都放在这个文件夹里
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


def c_to_f(ds):
    """
    把一个 Dataset 里单位是 °C 的变量换算成 °F，其他变量原样保留。

    用在 ``xr.map_over_datasets`` 里：树上每个节点的 Dataset 都会传进来一次，
    包括没有任何变量的空节点，所以这里按 ``attrs["units"]`` 判断，不假设某个变量一定存在。

    Parameters
    ----------
    ds : xarray.Dataset
        一个节点里的数据。

    Returns
    -------
    xarray.Dataset
        换算后的新 Dataset；°C 变量的数值变为 °F，``units`` 属性也改为 "°F"。
    """
    out = ds.copy()
    for name, var in ds.data_vars.items():
        if var.attrs.get("units") == "°C":
            f = var * 9 / 5 + 32
            out[name] = f.assign_attrs(units="°F")
    return out


# %% 1. 小例子：三个 Dataset 装进一棵树
section("1. 小例子")
# 两个城市、三个时刻的气温（原始数据）
raw = xr.Dataset(
    {"temperature": (("city", "hour"), [[1.0, 3.0, 2.0], [10.0, 14.0, 12.0]], {"units": "°C"})},
    coords={"city": ["Beijing", "Guangzhou"], "hour": [8, 14, 20]},
)
# 处理结果：每个城市的平均气温
result = raw.mean("hour")
# 说明信息：没有变量，只有属性
info = xr.Dataset(attrs={"author": "PyScience", "note": "模拟数据"})

tiny = xr.DataTree.from_dict({"/": info, "/raw": raw, "/result": result})
print(tiny)
print("tiny['raw'] 的类型：", type(tiny["raw"]).__name__)
print("tiny['raw/temperature'] 的类型：", type(tiny["raw/temperature"]).__name__)
print(
    "'raw' in tiny:",
    "raw" in tiny,
    " 'raw/temperature' in tiny:",
    "raw/temperature" in tiny,
    " 'temperature' in tiny:",
    "temperature" in tiny,
)
print("各节点路径：", tiny.groups)
print("result 节点的数据：\n", tiny["result"].to_dataset())

# %% 1b. 变体：一个一个节点地加
section("1b. 一个一个节点地加")
tree2 = xr.DataTree(dataset=info)
tree2["raw"] = xr.DataTree(dataset=raw)
tree2["result"] = result  # 直接赋一个 Dataset 也行，会自动变成节点
print("tree2.groups:", tree2.groups, " 和 tiny 一样：", tree2.identical(tiny))

# %% 2. 坐标继承：子节点能看到父节点的坐标
section("2. 坐标继承")
station = xr.DataTree.from_dict(
    {
        "/": xr.Dataset(coords={"city": ["Beijing", "Guangzhou"]}),
        "/daily": xr.Dataset({"tmax": ("city", [5.0, 18.0])}),
        "/monthly": xr.Dataset({"tmean": ("city", [-3.0, 14.0])}),
    }
)
print(station)
print("daily 节点（带继承的坐标）：\n", station["daily"].to_dataset())
print("daily 节点（inherit=False，只看自己的）：\n", station["daily"].to_dataset(inherit=False))

# %% 3. 把全系列的示例数据装进一棵树
section("3. 全系列数据装进一棵树")
temps = make_temps().to_dataset()  # city × day × hour 的气温
weather = make_weather()  # time × city 的天气
scores_long = make_scores_long()
keys = ["student", "subject", "exam"]
scores = scores_long.set_index(keys)[["score"]].to_xarray()
first = [s[0] for s in scores.student.values]  # 学号的第一个字母就是班级
scores = scores.assign_coords(class_name=("student", first))
scores["score"].attrs["units"] = "分"

daily_max = temps.max("hour")  # 每天最高温
monthly_mean = weather[["temperature"]].resample(time="MS").mean()  # 每月平均气温
monthly_mean["temperature"].attrs["units"] = "°C"

series = xr.DataTree.from_dict(
    {
        "/": xr.Dataset(
            attrs={"title": "PyScience · xarray 系列示例数据", "note": "全部是模拟数据"}
        ),
        "/raw/temps": temps,
        "/raw/weather": weather,
        "/raw/scores": scores,
        "/results/daily_max": daily_max,
        "/results/monthly_mean": monthly_mean,
    }
)
print("节点：", series.groups)
print("raw 下面的孩子：", list(series["raw"].children))
print("weather 节点的变量：", list(series["raw/weather"].data_vars))
print(
    "北京 1 月平均气温（从 results/monthly_mean 取）：",
    float(series["results/monthly_mean/temperature"].sel(city="Beijing").isel(time=0).round(2)),
)
print("整棵树占的内存：", round(series.nbytes / 1024), "KB")

# %% 4. 对整棵树统一运算
section("4. 对整棵树统一运算")
f_tree = xr.map_over_datasets(c_to_f, series)
print(
    "temps 第一个值：",
    float(series["raw/temps/temperature"][0, 0, 0]),
    "°C ->",
    float(f_tree["raw/temps/temperature"][0, 0, 0].round(2)),
    f_tree["raw/temps/temperature"].attrs["units"],
)
print(
    "weather 气温第一个值：",
    float(series["raw/weather/temperature"][0, 0]),
    "°C ->",
    float(f_tree["raw/weather/temperature"][0, 0].round(2)),
    "°F",
)
print(
    "weather 湿度没变：",
    bool(f_tree["raw/weather/humidity"].equals(series["raw/weather/humidity"])),
)
print("scores 分数没变：", bool(f_tree["raw/scores/score"].equals(series["raw/scores/score"])))

# 变体：树也有 .mean、.sel，只作用在有这个维度的节点上
by_city = series.sel(city="Beijing")
print("sel(city='Beijing') 后 temps 的维度：", dict(by_city["raw/temps"].dataset.sizes))
print("scores 节点没有 city，原样保留：", by_city["raw/scores"].identical(series["raw/scores"]))
hour_mean = series.mean("hour")
print(
    "mean('hour') 后 temps 维度：",
    dict(hour_mean["raw/temps"].dataset.sizes),
    " weather 维度不变：",
    dict(hour_mean["raw/weather"].dataset.sizes),
)

# 变体：只对一部分节点运算——先取子树
raw_f = xr.map_over_datasets(c_to_f, series["raw"])
print("只换算 raw 子树，节点：", raw_f.groups)

# %% 5. 存成带分组的文件，再读回
section("5. 存盘和读回")
nc_path = OUT / "series.nc"
series.to_netcdf(nc_path)
back = xr.open_datatree(nc_path)
print("读回的节点：", back.groups)
print("和原来的树一模一样：", back.identical(series))
print("文件大小：", round(nc_path.stat().st_size / 1024), "KB")

# 变体：只读一个分组
one = xr.open_dataset(nc_path, group="raw/weather")
print("只读 raw/weather：", list(one.data_vars))
back.close()
one.close()

# 变体：Zarr 也能存树
zarr_path = OUT / "series.zarr"
shutil.rmtree(zarr_path, ignore_errors=True)
series.to_zarr(zarr_path, consolidated=False)
zback = xr.open_datatree(zarr_path, engine="zarr", consolidated=False)
print("Zarr 读回一模一样：", zback.identical(series))

# %% 6. 常见坑
section("6. 常见坑")
# 坑 1：子节点和父节点的坐标对不上
try:
    xr.DataTree.from_dict(
        {
            "/": xr.Dataset(coords={"city": ["Beijing", "Guangzhou"]}),
            "/three": xr.Dataset(coords={"city": ["Beijing", "Shanghai", "Harbin"]}),
        }
    )
except ValueError as err:
    print("坑 1 ValueError:", str(err).splitlines()[0])

# 坑 2：路径写错
try:
    series["raw/temp"]
except KeyError as err:
    print("坑 2 KeyError:", err)

# 坑 3：只读一个分组时，父节点上的坐标不会跟过来
nc2 = OUT / "station.nc"
station.to_netcdf(nc2)
a = xr.open_dataset(nc2, group="daily")  # 只读 daily 这一个分组
b = xr.open_datatree(nc2)["daily"]  # 读整棵树，再取 daily 节点
print(
    "坑 3 单独读 daily 的坐标：",
    list(a.coords),
    " 用 open_datatree 读：",
    list(b.to_dataset().coords),
)
a.close()

# 坑 4：函数假设每个节点都有某个变量
try:
    double = lambda ds: ds[["temperature"]] * 2  # noqa: E731
    xr.map_over_datasets(double, series)
except KeyError as err:
    print("坑 4 KeyError:", str(err).splitlines()[0][:80])

# 坑 5：.ds 已经弃用，改用 .dataset
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    _ = series["raw/temps"].ds
print("坑 5", caught[0].category.__name__ + ":", caught[0].message)

# 坑 6：dataset 是只读视图，改数据要先 to_dataset()
try:
    series["raw/temps"].dataset["temperature"] = series["raw/temps/temperature"] + 1
except Exception as err:
    print("坑 6", type(err).__name__ + ":", str(err).splitlines()[0][:60], "...")
node = series["raw/temps"].copy()
node["temperature"] = node["temperature"] + 1  # 在 DataTree 节点上直接赋值就可以
print("坑 6 正确写法：第一个值变成", float(node["temperature"][0, 0, 0].round(2)))

print(
    "\n小结：节点数",
    len(series.groups),
    "，整棵树统一换算单位，存成一个文件",
    round(nc_path.stat().st_size / 1024),
    "KB。",
)
