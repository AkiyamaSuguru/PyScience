# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 14 集：滑动窗口：rolling、coarsen 与 rolling_exp

滑动窗口：rolling 一格一格往前挪，coarsen 每几个并成一个，rolling_exp 越近的数权重越大。先用
一周 7 天的小数组看清楚，再用公式造一年的逐日气温做 7 天平滑，最后比较 coarsen 和 resample。

在本文件夹里运行：
``uv run --with xarray --with matplotlib --with numbagg python ep14_rolling_coarsen.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 一周 7 天的气温
import numpy as np
import pandas as pd
import xarray as xr

t = xr.DataArray(
    [2.0, 4.0, 3.0, 8.0, 6.0, 5.0, 9.0], dims="day", coords={"day": [1, 2, 3, 4, 5, 6, 7]}
)

# %% [2] 先手算两个窗口
print(t[0:3].values, float(t[0:3].mean()))
print(t[1:4].values, float(t[1:4].mean()))

# %% [3] rolling：窗口一格一格往前挪
print(t.rolling(day=3).mean().round(2).values)

# %% [4] 结果放在窗口中间
print(t.rolling(day=3, center=True).mean().round(2).values)

# %% [5] 有 1 个数就算
print(t.rolling(day=3, min_periods=1).mean().round(2).values)

# %% [6] 换成最大值、中位数
print(t.rolling(day=3).max().values)
print(t.rolling(day=3).median().values)

# %% [7] 3 天里的温差
r = t.rolling(day=3)
print((r.max() - r.min()).values)

# %% [8] 把每个窗口摊开看
w = t.rolling(day=3).construct("window")
print(w.dims, w.shape)
print(w.values)

# %% [9] 沿 window 自己算
print(w.mean("window", skipna=False).round(2).values)

# %% [10] coarsen：每 2 个并成 1 个
c = t.coarsen(day=2, boundary="trim").mean()
print(c.values)
print(c.day.values)

# %% [11] 落单的补 NaN 凑满
print(t.coarsen(day=2, boundary="pad").mean().values)

# %% [12] 默认要求刚好整除
try:
    t.coarsen(day=2).mean()
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [13] 两个方向一起并
g = xr.DataArray(np.arange(16.0).reshape(4, 4), dims=("y", "x"))
print(g.values)
print(g.coarsen(y=2, x=2).mean().values)

# %% [14] 两个方向一起滑
print(g.rolling(y=2, x=2).mean().values)

# %% [15] 坐标里有文字
try:
    tagged = t.assign_coords(kind=("day", ["工作日"] * 5 + ["周末"] * 2))
    tagged.coarsen(day=2, boundary="trim").mean()
except TypeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [16] 先去掉，或者说明怎么算
print(tagged.drop_vars("kind").coarsen(day=2, boundary="trim").mean().values)
c2 = tagged.coarsen(day=2, boundary="trim", coord_func={"kind": "min"}).mean()
print(c2.values, c2.kind.values)

# %% [17] 用公式造北京一年的逐日气温
time = pd.date_range("2026-01-01", periods=365, name="time")
n = np.arange(365)
rng = np.random.default_rng(0)
values = 12 - 15 * np.cos(2 * np.pi * (n - 20) / 365) + rng.normal(0, 2, 365)
temp = xr.DataArray(values.round(1), dims="time", coords={"time": time}, name="temp")
print(temp[:5].values)

# %% [18] 7 天平滑
smooth = temp.rolling(time=7, center=True).mean()
print(smooth[:5].round(2).values)

# %% [19] 画出来比较
import matplotlib.pyplot as plt

plt.figure(figsize=(10, 5))
plt.plot(temp.time, temp, color="gray", linewidth=1, label="daily")
plt.plot(smooth.time, smooth, color="orange", label="7-day mean")
plt.ylabel("temperature (degC)")
plt.legend()
plt.show()

# %% [20] 不居中，曲线会往后拖
peak = xr.DataArray([1, 2, 3, 6, 9, 6, 3, 2, 1], dims="day", coords={"day": np.arange(1, 10)})
print(peak.idxmax("day").values)
print(peak.rolling(day=5, center=True).mean().idxmax("day").values)
print(peak.rolling(day=5).mean().idxmax("day").values)

# %% [21] 14 个小时，丢了 2 点、3 点
hours = pd.date_range("2026-03-01", periods=14, freq="h")
h = xr.DataArray(np.arange(14.0), dims="time", coords={"time": hours})
bad = h.drop_sel(time=hours[2:4])
print(bad.values)

# %% [22] coarsen 只数个数
a = bad.coarsen(time=6, boundary="trim").mean()
print(a.round(2).values)
print(a.time.values)

# %% [23] resample 按钟点切
b = bad.resample(time="6h").mean()
print(b.values)
print(b.time.values)

# %% [24] 越近的数，权重越大
print(t.rolling_exp(day=0.5, window_type="alpha").mean().round(3).values)
print(round((4 * 1 + 2 * 0.5) / (1 + 0.5), 3))
print(round((3 * 1 + 4 * 0.5 + 2 * 0.25) / (1 + 0.5 + 0.25), 3))

# %% [25] 窗口要写个数，不能写时间长度
try:
    t.rolling(day="3D")
except TypeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [26] 窗口比数据还长
try:
    t.rolling(day=10).mean()
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [27] 练一练
print(t.rolling(day=2).max().values)
print(g.coarsen(y=4, x=2).max().values)
