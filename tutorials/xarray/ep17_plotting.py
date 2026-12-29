# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 17 集：绘图：一行出图的 .plot

.plot 画图：按维度个数自动选图，坐标名、单位自动写到坐标轴上；用 hue 上色，用 col 分成几张小
图，再借用一点 matplotlib 把两张图放在一起、改标题、存成图片。

在本文件夹里运行：
``uv run --with xarray --with matplotlib python ep17_plotting.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 导入，并设置中文字体
import matplotlib.pyplot as plt
import numpy as np
import xarray as xr

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC"]
plt.rcParams["axes.unicode_minus"] = False

# %% [2] 一周 7 天的气温，带上说明和单位
t = xr.DataArray(
    [2, 4, 3, 8, 6, 5, 9],
    dims="day",
    coords={"day": [1, 2, 3, 4, 5, 6, 7]},
    attrs={"long_name": "气温", "units": "°C"},
)

# %% [3] 一维：线图
t.plot()
plt.show()

# %% [4] 改样式、加标题
t.plot(marker="o", color="tab:orange")
plt.title("一周气温")
plt.grid(True)
plt.show()

# %% [5] 二维：热力图
g = xr.DataArray(
    [[-6.2, -7.5, 0.9, -2.8], [-6.3, -8.0, 1.5, -2.1], [-4.8, -6.1, 2.7, -0.9]],
    dims=("day", "hour"),
    coords={"day": [1, 2, 3], "hour": [0, 6, 12, 18]},
    attrs={"long_name": "气温", "units": "°C"},
)
g.plot()
plt.show()

# %% [6] 换方向、换配色
g.plot(x="day", cmap="coolwarm", vmin=-10, vmax=10)
plt.show()

# %% [7] 造 3 个城市、3 天的逐小时气温
hour = xr.DataArray(np.arange(24), dims="hour", coords={"hour": np.arange(24)})
cities = ["Harbin", "Beijing", "Shanghai"]
mean = xr.DataArray(
    [[-18.0, -16.0, -14.0], [-3.0, -1.0, 1.0], [5.0, 6.0, 7.0]],
    dims=("city", "day"),
    coords={"city": cities, "day": [1, 2, 3]},
)
temps = mean + 5 * np.cos(2 * np.pi * (hour - 15) / 24)
temps.attrs = {"long_name": "气温", "units": "°C"}
temps.hour.attrs = {"long_name": "时刻", "units": "h"}
print(temps.sizes)

# %% [8] 三维：变成直方图
temps.plot()
plt.show()

# %% [9] hue：每个城市一条线
one = temps.sel(day=1, drop=True)
one.plot.line(x="hour", hue="city")
plt.ylim(-25, 30)
plt.show()

# %% [10] col：每一天一张小图
temps.plot.line(x="hour", hue="city", col="day", figsize=(10, 4))
plt.show()

# %% [11] 每个城市一张热力图
temps.plot(x="hour", y="day", col="city", figsize=(10, 4))
plt.show()

# %% [12] 纵轴各用各的范围
temps.plot.line(x="hour", hue="day", col="city", sharey=False, figsize=(10, 4))
plt.show()

# %% [13] 两张图并排
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
t.plot(ax=axes[0])
g.plot(ax=axes[1])
plt.tight_layout()
plt.show()

# %% [14] 自己指定直方图
temps.sel(city="Beijing").plot.hist(bins=[-10, -5, 0, 5, 10], rwidth=0.95)
plt.show()

# %% [15] 自己指定填色等高线图
temps.sel(city="Beijing").plot.contourf(x="hour", y="day", levels=7)
plt.show()

# %% [16] 气温和降水画在一起
month = np.arange(1, 7)
tm = xr.DataArray([-3, 0, 7, 15, 21, 25], dims="month", coords={"month": month})
tm.attrs = {"long_name": "月平均气温", "units": "°C"}
rain = xr.DataArray([3, 5, 8, 21, 34, 78], dims="month", coords={"month": month})
rain.attrs = {"long_name": "月降水量", "units": "mm"}
fig, ax1 = plt.subplots(figsize=(8, 4))
ax1.bar(rain.month, rain, color="tab:blue", alpha=0.4)
ax1.set_ylabel("月降水量 [mm]")
ax2 = ax1.twinx()
tm.plot(ax=ax2, color="tab:red", marker="o")
plt.tight_layout()
plt.show()

# %% [17] Dataset：散点图
ds = xr.Dataset(
    {
        "temp": (("city", "hour"), [[-6, -4, 2, 0], [2, 4, 10, 8]]),
        "humidity": (("city", "hour"), [[60, 55, 40, 45], [80, 75, 55, 65]]),
    },
    coords={"city": ["Beijing", "Shanghai"], "hour": [0, 6, 12, 18]},
)
ds.temp.attrs = {"long_name": "气温", "units": "°C"}
ds.humidity.attrs = {"long_name": "相对湿度", "units": "%"}
ds.plot.scatter(x="temp", y="humidity")
plt.show()

# %% [18] 存成图片
from pathlib import Path

t.plot()
plt.savefig("temp.png", dpi=200)
plt.close()
print(Path("temp.png").exists())

# %% [19] Dataset 不能直接 .plot()
try:
    ds.plot()
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [20] 三维不能直接画线
try:
    temps.plot.line(x="hour")
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [21] 名字写错
try:
    g.plot(x="hours")
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [22] 练一练
ds.humidity.plot.line(x="hour", hue="city", marker="o")
plt.show()
