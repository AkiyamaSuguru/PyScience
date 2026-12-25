# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 23 集：灵活索引（set_xindex、MultiIndex、RangeIndex、NDPointIndex）

坐标是数据，索引是“怎么按标签查找”的规则，两者是两件事：
    ds.coords / ds.xindexes                  看坐标、看索引
    ds.set_xindex("season")                  给非维度坐标建索引
    ds.drop_indexes("season")                去掉索引（坐标还在）
    ds.set_xindex(["city", "day"], PandasMultiIndex)   多个坐标合起来建一个多级索引
    RangeIndex.arange(start, stop, step, dim=...)       等间距坐标：只记起点、终点、步长
    ds.set_xindex(("lat", "lon"), NDPointIndex)         散点最近邻查找（sel 要写 method="nearest"）

运行（在本文件所在的文件夹里，NDPointIndex 默认用 scipy 的 KDTree）：
    uv run --with xarray --with scipy python ep23_indexes.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import time
import tracemalloc

import numpy as np
import xarray as xr
from pyscience_xr_data import make_temps, make_weather
from xarray.indexes import NDPointIndex, PandasMultiIndex, RangeIndex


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


def coord_memory_kb(make):
    """
    用 tracemalloc 量一下建坐标时新分配的内存（建好以后还留着的部分）。

    Parameters
    ----------
    make : callable
        不带参数的函数，返回建好的坐标对象。

    Returns
    -------
    float
        新分配并且还留着的内存，单位 KB（千字节），保留一位小数。
    """
    tracemalloc.start()
    obj = make()
    current, _ = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    del obj
    return round(current / 1e3, 1)


def make_stations(n, seed):
    """
    在一片经纬度范围里随机撒 n 个气象站，每站一个气温。

    Parameters
    ----------
    n : int
        站点个数。
    seed : int
        随机种子，保证每次结果一样。

    Returns
    -------
    xarray.Dataset
        维度 station；坐标 lat、lon（度）和 name；变量 temperature（°C）。
    """
    rng = np.random.default_rng(seed)
    lat = np.round(rng.uniform(30, 32, n), 2)
    lon = np.round(rng.uniform(120, 122, n), 2)
    temp = np.round(rng.uniform(5, 10, n), 1)
    names = [f"S{i:02d}" for i in range(n)]
    return xr.Dataset({"temperature": ("station", temp)},
                      coords={"lat": ("station", lat), "lon": ("station", lon),
                              "name": ("station", names)})


# %% 1. 坐标和索引是两件事
section("1. 坐标与索引")
weather = make_weather()  # (time: 8760, city: 4)
print("坐标:", list(weather.coords))
print("索引:", list(weather.xindexes))  # season、lat、elevation 是坐标，但没有索引

# %% 2. 给非维度坐标建索引
section("2. set_xindex")
winter = weather.sel(season="冬")  # 没有索引也能选：xarray 临时建一个，用完就丢
print("没建索引时 sel(season='冬'):", dict(winter.sizes))
w2 = weather.set_xindex("season")  # 建一个长期的索引
print("建索引后:", list(w2.xindexes), type(w2.xindexes["season"]).__name__)
print("sel(season='冬'):", dict(w2.sel(season="冬").sizes))
for label, obj in [("临时建索引", weather), ("建好的索引", w2)]:
    t0 = time.perf_counter()
    for _ in range(200):  # 重复选 200 次，取平均（每台电脑会不同）
        obj.sel(season="冬")
    print(f"{label}: 每次 sel 平均 {(time.perf_counter() - t0) * 1000 / 200:.2f} 毫秒")
w3 = w2.drop_indexes("season")
print("drop_indexes 以后，索引:", list(w3.xindexes), "| season 还是坐标:", "season" in w3.coords)

# %% 3. 多级索引 MultiIndex
section("3. MultiIndex")
records = xr.DataArray([2.0, 4.0, 10.0, 12.0], dims="record",
                       coords={"city": ("record", ["A", "A", "B", "B"]),
                               "day": ("record", [1, 2, 1, 2])})
mi = records.set_xindex(["city", "day"], PandasMultiIndex)  # 两个坐标合起来建一个索引
same = mi.xindexes["city"] is mi.xindexes["day"]
print(type(mi.xindexes["city"]).__name__, "| city 和 day 共用同一个索引:", same)
b = mi.sel(city="B")
print("sel(city='B'):", b.values.tolist(), "| day:", b.day.values.tolist())
print("sel(city='A', day=2):", mi.sel(city="A", day=2).item())
print("unstack:\n", mi.unstack("record").transpose("city", "day").values)
temps = make_temps()
stacked = temps.stack(city_day=("city", "day"))  # stack 自动建 MultiIndex
print("stack 以后:", type(stacked.xindexes["city_day"]).__name__,
      "| sel(city='Harbin'):", dict(stacked.sel(city="Harbin").sizes))

# %% 4. RangeIndex：等间距坐标只记三个数
section("4. RangeIndex")
idx = RangeIndex.arange(0.0, 5.0, 0.5, dim="t")  # 0, 0.5, ..., 4.5
small = xr.DataArray(np.arange(10.0), coords=xr.Coordinates.from_xindex(idx), dims="t")
print(small.t.values.tolist())
print(small.xindexes["t"])
print("sel(t=2.2, method='nearest'):", small.sel(t=2.2, method="nearest").t.item())
try:
    small.sel(t=2.0)  # 不写 method
except ValueError as err:
    print("不写 method: ValueError:", err)
print("isel 以后还是 RangeIndex:", small.isel(t=slice(2, 5)).xindexes["t"])
N = 10_000_000
kb_range = coord_memory_kb(lambda: xr.Coordinates.from_xindex(
    RangeIndex.arange(0.0, float(N), 1.0, dim="t")))
kb_numpy = coord_memory_kb(lambda: xr.Coordinates({"t": np.arange(0.0, float(N), 1.0)}))
print(f"一千万个点的坐标：RangeIndex {kb_range} KB，NumPy 数组 {kb_numpy} KB")
hour_idx = RangeIndex.arange(0.0, 24.0, 1.0, dim="hour")
temps_r = temps.drop_vars("hour").assign_coords(xr.Coordinates.from_xindex(hour_idx))
print("temps 的 hour 换成 RangeIndex:", temps_r.xindexes["hour"])
bj = temps_r.sel(city="Beijing", day=1).sel(hour=12, method="nearest")
print("北京 1 月 1 日 12 点:", bj.item())

# %% 5. NDPointIndex：散点最近邻
section("5. NDPointIndex")
st = make_stations(6, seed=0)
print(st[["lat", "lon"]].to_dataframe())
st_i = st.set_xindex(("lat", "lon"), NDPointIndex)  # 两个坐标合起来建一棵 KD 树
print(st_i.xindexes)
near = st_i.sel(lat=31.2, lon=121.5, method="nearest")
print("离 (31.2, 121.5) 最近:", near.name.item(), near.lat.item(), near.lon.item(),
      near.temperature.item())
q = st_i.sel(lat=xr.Variable("query", [30.5, 31.8]), lon=xr.Variable("query", [120.2, 121.9]),
             method="nearest")  # 一次查两个点
print("一次查两个点:", q.name.values.tolist(), q.temperature.values.tolist())
try:
    st_i.sel(lat=31.2, lon=121.5)  # 不写 method
except ValueError as err:
    print("不写 method: ValueError:", err)
try:
    st_i.sel(lat=31.2, method="nearest")  # 只给一个坐标
except ValueError as err:
    print("只给 lat: ValueError:", err)
many = make_stations(200, seed=1).set_xindex(("lat", "lon"), NDPointIndex)
cities = {"上海": (31.23, 121.47), "苏州": (31.30, 120.62), "嘉兴": (30.75, 120.76)}
for city, (la, lo) in cities.items():
    s = many.sel(lat=la, lon=lo, method="nearest")
    print(f"{city} 最近的站: {s.name.item()} ({s.lat.item()}, {s.lon.item()})",
          f"{s.temperature.item()} °C")

# %% 6. 常见坑：二维坐标没法临时建索引
section("6. 二维坐标")
grid = xr.Dataset(coords={"xx": (("y", "x"), [[1.0, 2.0], [3.0, 0.0]]),
                          "yy": (("y", "x"), [[11.0, 21.0], [29.0, 9.0]])})
try:
    grid.sel(xx=3.0)
except ValueError as err:
    print("ValueError:", str(err).split(" Please")[0])
g = grid.set_xindex(("xx", "yy"), NDPointIndex)
print("set_xindex 以后:", g.sel(xx=2.9, yy=28.0, method="nearest").xx.item(),
      g.sel(xx=2.9, yy=28.0, method="nearest").yy.item())
