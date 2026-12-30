# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 15 集：插值、重新索引与微积分

坐标是数，就能拿来计算：reindex 只认已有的标签，interp 按数值算出新位置的值， differentiate
沿坐标求导，integrate 沿坐标积分。每一步都用能口算的小数据核对。

在本文件夹里运行：
``uv run --with xarray --with scipy --with matplotlib python ep15_interp_calculus.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 每 3 小时记一次气温
import numpy as np
import pandas as pd
import xarray as xr

t = xr.DataArray([2.0, 5.0, 8.0, 6.0], dims="hour", coords={"hour": [0, 3, 6, 9]})

# %% [2] reindex：只认已有的标签
print(t.reindex(hour=[0, 1.5, 3, 4.5, 6]).values)

# %% [3] 空位填什么
print(t.reindex(hour=[0, 1, 3, 5, 6], fill_value=0).values)
print(t.reindex(hour=[0, 1, 3, 5, 6], method="nearest").values)

# %% [4] interp：按数值算出来
print(t.interp(hour=[1, 4, 5]).values)
print(5 + (4 - 3) / (6 - 3) * (8 - 5))

# %% [5] 超出原来的范围
print(t.interp(hour=[9, 10]).values)
print(t.interp(hour=[9, 10], kwargs={"fill_value": "extrapolate"}).round(3).values)

# %% [6] 换一种算法
print(t.interp(hour=[1, 4, 5], method="nearest").values)
print(t.interp(hour=[1, 4, 5], method="cubic").round(3).values)

# %% [7] 两个城市一起估计
ab = xr.DataArray(
    [[2.0, 5.0, 8.0, 6.0], [10.0, 12.0, 15.0, 13.0]],
    dims=("city", "hour"),
    coords={"city": ["A", "B"], "hour": [0, 3, 6, 9]},
)
print(ab.interp(hour=4.5).to_series())

# %% [8] 画出两种插值
import matplotlib.pyplot as plt

fine = np.linspace(0, 9, 91)
plt.plot(fine, t.interp(hour=fine), label="linear")
plt.plot(fine, t.interp(hour=fine, method="cubic"), label="cubic")
plt.plot(t.hour, t, "o", color="black", label="measured")
plt.xlabel("hour")
plt.ylabel("temperature (degC)")
plt.legend()
plt.show()

# %% [9] A 城整点记，B 城半点记
a = xr.DataArray([3.0, 2.0, 1.0, 2.0], dims="hour", coords={"hour": [0, 1, 2, 3]})
b = xr.DataArray([7.0, 8.0, 6.0], dims="hour", coords={"hour": [0.5, 1.5, 2.5]})
print((a - b).sizes)
print(b.reindex_like(a).values)

# %% [10] 插值到 A 的时刻上
b2 = b.interp_like(a)
print(b2.values)
print((a - b2).values)

# %% [11] 沿坐标求导
x = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
y = xr.DataArray(x**2, dims="x", coords={"x": x})
print(y.values)
print(y.differentiate("x").values)

# %% [12] 间距变了，斜率也变
y2 = y.assign_coords(x=y.x * 100)
print(y2.differentiate("x").values)

# %% [13] 间距不相等
u = np.array([0.0, 1.0, 2.0, 4.0])
v = xr.DataArray(u**2, dims="x", coords={"x": u})
print(v.differentiate("x").values)

# %% [14] 沿坐标积分
line = xr.DataArray([0.0, 1.0, 2.0, 3.0], dims="x", coords={"x": [0, 1, 2, 3]})
print(float(line.integrate("x")))
print((0 + 1) / 2 * 1 + (1 + 2) / 2 * 1 + (2 + 3) / 2 * 1)

# %% [15] 一路积下去
print(line.cumulative_integrate("x").values)

# %% [16] 点越密，越准
for n in [5, 11, 101]:
    s = np.linspace(0, np.pi, n)
    wave = xr.DataArray(np.sin(s), dims="x", coords={"x": s})
    print(n, round(float(wave.integrate("x")), 5))

# %% [17] 沿两个方向积分
gx = xr.DataArray([0.0, 1.0, 2.0], dims="x", coords={"x": [0.0, 1.0, 2.0]})
gy = xr.DataArray([0.0, 1.0], dims="y", coords={"y": [0.0, 1.0]})
z = gx + gy
print(float(z.integrate(["x", "y"])))

# %% [18] 时间坐标：说明单位
hours = pd.date_range("2026-03-01", periods=4, freq="h")
warm = xr.DataArray([1.0, 3.0, 4.0, 4.0], dims="time", coords={"time": hours})
print(warm.differentiate("time").values)
print(warm.differentiate("time", datetime_unit="h").values)

# %% [19] 什么时候升温最快
speed = warm.differentiate("time", datetime_unit="h")
print(speed.idxmax("time").dt.hour.values)

# %% [20] 对时间积分
total = warm.integrate("time", datetime_unit="h")
print(float(total), round(float(total) / 3, 3), float(warm.mean()))

# %% [21] 重复的标签不能 reindex
try:
    d = xr.DataArray([1.0, 2.0, 3.0], dims="hour", coords={"hour": [0, 0, 3]})
    d.reindex(hour=[0, 3])
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [22] 没有坐标，就按 0、1、2 算
print(xr.DataArray([0.0, 10.0, 20.0], dims="p").differentiate("p").values)

# %% [23] 参数名不叫 dim
try:
    t.integrate(dim="hour")
except TypeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [24] 练一练
print(float(t.interp(hour=7.5)))
print(float(t.integrate("hour")))
