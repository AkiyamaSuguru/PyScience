# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 10 集：按名字广播与自动对齐

两条规则：
    广播：按维度名字配对。名字相同的维度对上，名字不同的维度自动扩展。
    对齐：运算前先按坐标标签对齐，默认只留两边都有的标签（交集）。
用 xr.align、xr.broadcast 和 join 选项可以自己控制。

本集先用小数组演示，再换成第 1 集的气温数据 temps（4 个城市 × 31 天 × 24 小时）
和两家门店月份部分重叠的销量。

运行（在本文件所在的文件夹里）：
    uv run --with xarray python ep10_broadcast_align.py
或者装好 xarray 之后：
    python ep10_broadcast_align.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import numpy as np
import xarray as xr
from pyscience_xr_data import make_temps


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


# %% 1. 按名字广播：每个城市减去自己的修正值
section("1. 按名字广播")
da = xr.DataArray(
    np.array([[-6, -4, 2, 0],
              [2, 4, 10, 8]]),
    dims=("city", "hour"),
    coords={"city": ["Beijing", "Shanghai"], "hour": [0, 6, 12, 18]},
    name="temp",
)
# 每个城市一个修正值
fix = xr.DataArray([1, -2], dims="city", coords={"city": ["Beijing", "Shanghai"]})
out = da - fix  # fix 只有 city 维度，沿 hour 自动扩展
print(out.dims)
print(out.values)
try:
    da.values - fix.values  # NumPy 从最后一维比：4 和 2 对不上
except ValueError as err:
    print("NumPy:", err)
print("NumPy 要手动插轴:")
print(da.values - fix.values[:, None])

# %% 2. 两个维度不同的数组：自动扩展成外积
section("2. 名字不同的维度")
x = xr.DataArray([1, 2, 3], dims="x")
y = xr.DataArray([10, 20], dims="y")
print((x + y).dims)
print((x + y).values)
bx, by = xr.broadcast(x, y)  # 只做扩展，不做运算
print("broadcast:", bx.dims, bx.shape)
w = xr.DataArray([0.2, 0.5, 0.3], dims="x")
print("xr.dot(x, w):", round(float(xr.dot(x, w)), 2))  # 沿同名维度 x 相乘再求和

# %% 3. 自动对齐：两家门店，月份部分重叠
section("3. 自动对齐")
store_a = xr.DataArray([120, 130, 150, 160, 170, 180], dims="month",
                       coords={"month": [1, 2, 3, 4, 5, 6]}, name="A")
store_b = xr.DataArray([100, 110, 140, 150, 160, 165], dims="month",
                       coords={"month": [3, 4, 5, 6, 7, 8]}, name="B")
diff = store_a - store_b  # 默认只留两边都有的月份
print("月份:", diff.month.values, "差:", diff.values)
with xr.set_options(arithmetic_join="outer"):  # 改成取并集
    diff_all = store_a - store_b
print("outer 月份:", diff_all.month.values)
print("outer 差:", diff_all.values)
a2, b2 = xr.align(store_a, store_b, join="outer")  # 只对齐，不运算
print("align A:", a2.values)
print("align B:", b2.values)

# %% 4. 换成正常大小的数据：temps 减去每个城市的修正值
section("4. temps")
temps = make_temps()
fix4 = xr.DataArray([0.5, -0.3, 0.2, -1.0], dims="city", coords={"city": temps.city.values})
fixed = temps - fix4  # (city, day, hour) 减 (city,)：不用 reshape，不用插轴
print(fixed.dims, fixed.shape)
print("哈尔滨 1 月 1 日 0 点:", float(temps.sel(city="Harbin", day=1, hour=0)), "→",
      float(fixed.sel(city="Harbin", day=1, hour=0)))

# %% 5. 常见坑：浮点坐标差一点点，对齐后变短
section("5. 浮点坐标")
p = xr.DataArray([1, 2, 3], dims="lat", coords={"lat": [0.1, 0.2, 0.3]})
q = xr.DataArray([1, 2, 3], dims="lat", coords={"lat": [0.1, 0.1 + 0.1, 0.1 + 0.1 + 0.1]})
print("q 的 lat:", q.lat.values.tolist())
print("p + q 的 lat:", (p + q).lat.values)  # 0.30000000000000004 和 0.3 对不上
q2 = q.assign_coords(lat=np.round(q.lat.values, 6))  # 先把坐标舍入到一致
print("舍入后 p + q2 的 lat:", (p + q2).lat.values)
