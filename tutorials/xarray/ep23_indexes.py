# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 23 集：灵活索引：MultiIndex、RangeIndex 与 NDPointIndex

灵活索引：坐标是数据，索引是查找的规则。给普通坐标建索引，两个坐标合起来查（MultiIndex），等
间隔的坐标只记三个数（RangeIndex），散落的站点按位置找最近的（NDPointIndex）。

在本文件夹里运行：
``uv run --with xarray --with scipy --with matplotlib python ep23_indexes.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 5 天的气温，每天还带着季节
import numpy as np
import xarray as xr

t = xr.DataArray(
    [3.0, 5.0, 12.0, 14.0, 13.0],
    dims="day",
    coords={"day": [1, 2, 3, 4, 5], "season": ("day", ["冬", "冬", "春", "春", "春"])},
)
print(t.coords)
print(list(t.xindexes))

# %% [2] 给 season 建一个索引
s = t.set_xindex("season")
print(list(s.xindexes))
print(s.sel(season="春").values)

# %% [3] 去掉索引，坐标还在
back = s.drop_indexes("season")
print(list(back.xindexes), list(back.coords))

# %% [4] 一年逐小时，带季节
import pandas as pd

time = pd.date_range("2026-01-01", periods=8760, freq="h")
y = xr.DataArray(np.arange(8760), dims="time", coords={"time": time})
y = y.assign_coords(season=y.time.dt.season)
print(y.sel(season="DJF").size)

# %% [5] 临时建，和提前建好
from time import perf_counter

for name, x in [("临时建", y), ("提前建", y.set_xindex("season"))]:
    start = perf_counter()
    for _ in range(200):
        x.sel(season="DJF")
    print(name, round((perf_counter() - start) / 200 * 1000, 2), "毫秒")

# %% [6] 4 条记录，每条有城市和日期
from xarray.indexes import NDPointIndex, PandasMultiIndex, RangeIndex

r = xr.DataArray(
    [2.0, 4.0, 10.0, 12.0],
    dims="record",
    coords={"city": ("record", ["A", "A", "B", "B"]), "day": ("record", [1, 2, 1, 2])},
)

# %% [7] 两个坐标合起来建索引
m = r.set_xindex(["city", "day"], PandasMultiIndex)
print(m.sel(city="B").values)
print(float(m.sel(city="A", day=2)))

# %% [8] 展开成表
print(m.unstack("record").to_pandas())

# %% [9] stack 叠出来的也是它
two = xr.DataArray(
    [[2.0, 4.0], [10.0, 12.0]],
    dims=("city", "day"),
    coords={"city": ["A", "B"], "day": [1, 2]},
)
long = two.stack(record=("city", "day"))
print(type(long.xindexes["record"]).__name__)
print(long.sel(city="A").values)

# %% [10] 等间隔的坐标
idx = RangeIndex.arange(0.0, 5.0, 0.5, dim="x")
coords = xr.Coordinates.from_xindex(idx)
line = xr.DataArray(np.arange(10) * 10, dims="x", coords=coords)
print(line.x.values)
print(line.xindexes["x"])

# %% [11] 找最近的
print(int(line.sel(x=2.2, method="nearest")))

# %% [12] 不写 nearest
try:
    line.sel(x=2.2)
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [13] 取一段，还是三个数
part = line.isel(x=slice(2, 6))
print(part.x.values)
print(part.xindexes["x"])

# %% [14] 一千万个点，占多少内存
big = RangeIndex.arange(0.0, 1e7, 1.0, dim="x")
normal = np.arange(0.0, 1e7, 1.0)
print(big.size, "个点，只记 3 个数：", big.start, big.stop, big.step)
print(normal.nbytes / 1e6, "MB")

# %% [15] 5 个散落的站点
st = xr.DataArray(
    [9.3, 8.1, 7.4, 10.2, 6.8],
    dims="station",
    coords={
        "name": ("station", ["S1", "S2", "S3", "S4", "S5"]),
        "x": ("station", [1.0, 4.0, 2.0, 5.0, 0.0]),
        "y": ("station", [1.0, 0.0, 4.0, 3.0, 5.0]),
    },
)

# %% [16] 画出来看
import matplotlib.pyplot as plt

plt.scatter(st.x, st.y, s=90, label="stations")
for k in range(5):
    plt.text(st.x[k] + 0.1, st.y[k] + 0.1, st["name"].values[k])
plt.plot(4, 2, "r*", markersize=18, label="you are here")
plt.xlabel("x")
plt.ylabel("y")
plt.legend()
plt.show()

# %% [17] 手算：离 (4, 2) 最近的是谁
dist = np.sqrt((st.x - 4) ** 2 + (st.y - 2) ** 2)
print(dist.round(2).values)
print(st["name"].values[int(dist.argmin("station"))])

# %% [18] 用 NDPointIndex 一句话找到
p = st.set_xindex(("x", "y"), NDPointIndex)
near = p.sel(x=4, y=2, method="nearest")
print(near["name"].values, float(near))

# %% [19] 一次查两个点
qx = xr.DataArray([4.0, 0.5], dims="query")
qy = xr.DataArray([2.0, 4.5], dims="query")
print(p.sel(x=qx, y=qy, method="nearest")["name"].values)

# %% [20] 200 个站点，写法不变
rng = np.random.default_rng(0)
coords = {"x": ("station", rng.uniform(0, 100, 200)), "y": ("station", rng.uniform(0, 100, 200))}
big_st = xr.DataArray(np.arange(200), dims="station", coords=coords)
q200 = big_st.set_xindex(("x", "y"), NDPointIndex).sel(x=40, y=20, method="nearest")
d200 = np.sqrt((big_st.x - 40) ** 2 + (big_st.y - 20) ** 2)
print(int(q200), int(d200.argmin("station")), round(float(d200.min()), 2))

# %% [21] 两个坐标要一起给
try:
    p.sel(x=4, method="nearest")
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [22] 坐标本身是二维的
try:
    g = xr.DataArray(
        [[1, 2], [3, 4]],
        dims=("i", "j"),
        coords={"px": (("i", "j"), [[0, 3], [1, 4]]), "py": (("i", "j"), [[0, 0], [2, 2]])},
    )
    g.sel(px=3)
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [23] 用 NDPointIndex 就可以
print(int(g.set_xindex(("px", "py"), NDPointIndex).sel(px=3.8, py=1.9, method="nearest")))

# %% [24] 没有索引，就不会按它对齐
a = xr.DataArray([1, 2, 3], dims="p", coords={"name": ("p", ["甲", "乙", "丙"])})
b = xr.DataArray([10, 20, 30], dims="p", coords={"name": ("p", ["丙", "甲", "乙"])})
print((a + b).values, list((a + b).coords))
ab = a.set_xindex("name") + b.set_xindex("name")
print(ab.values, ab["name"].values)

# %% [25] 练一练
print(m.sel(day=1).values)
print(p.sel(x=0, y=0, method="nearest")["name"].values)
