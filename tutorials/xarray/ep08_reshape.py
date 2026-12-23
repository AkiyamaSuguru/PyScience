# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 8 集：形状变换 —— 转置、增减维度、stack 与 unstack

xarray 按名字对齐维度，所以大多数计算不用关心维度顺序；
但存盘、画图、交给只认二维表的工具时，形状仍然要整理：
    transpose：按名字调整维度顺序
    expand_dims / squeeze：加上或去掉长度为 1 的维度
    rename / swap_dims：改维度名、换一个坐标当维度
    stack / unstack：把几个维度压成一个，再拆回来

本集先用一个能整个看清的小数组（2 个城市 × 4 个时刻）演示，
再换成第 1 集的气温数据 temps（4 个城市 × 31 天 × 24 小时）。

运行（在本文件所在的文件夹里）：
    uv run --with xarray --with netcdf4 python ep08_reshape.py
或者装好 xarray 和 netcdf4（第 7 节存盘要用）之后：
    python ep08_reshape.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import os
import tempfile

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


# %% 1. 小数组：北京、上海 × 0、6、12、18 点
section("1. 小数组")
da = xr.DataArray(
    np.array([[-6, -4, 2, 0],
              [2, 4, 10, 8]]),
    dims=("city", "hour"),
    coords={"city": ["Beijing", "Shanghai"], "hour": [0, 6, 12, 18]},
    name="temp",
)
print(da.dims, da.shape)

# %% 2. transpose：按名字调整维度顺序
section("2. transpose")
t = da.transpose("hour", "city")  # 写出想要的维度顺序
print("t:", t.dims, t.shape)
print("da + t:", (da + t).dims)  # 按名字对齐，顺序不同也能相加
print((da + t).values)
try:
    da.values + t.values  # NumPy 只看形状：(2, 4) 和 (4, 2) 对不上
except ValueError as err:
    print("NumPy:", err)

# %% 3. expand_dims 和 squeeze：长度为 1 的维度
section("3. expand_dims / squeeze")
y = da.expand_dims(year=[2026])  # 加一个长度为 1 的 year 维度，坐标是 2026
print("expand_dims:", y.dims, y.shape)
back = y.squeeze("year")  # 去掉长度为 1 的 year 维度
print("squeeze:", back.dims, back.shape, "year =", int(back.year))  # year 留作标量坐标

# %% 4. rename 和 swap_dims
section("4. rename / swap_dims")
print("rename:", da.rename(hour="clock_hour").dims)  # 改维度名（坐标名一起改）
c = da.assign_coords(clock=("hour", ["00:00", "06:00", "12:00", "18:00"]))  # 沿 hour 的新坐标
sw = c.swap_dims(hour="clock")  # 让 clock 当维度，hour 退成普通坐标
print("swap_dims:", sw.dims)
print('sel(clock="12:00"):', sw.sel(clock="12:00").values)

# %% 5. stack 和 unstack
section("5. stack / unstack")
s = da.stack(point=("city", "hour"))  # 把 city 和 hour 压成一个维度 point
print(s)
u = s.unstack("point")  # 拆回 city 和 hour
print("unstack:", u.dims, "和原来相等:", u.equals(da))

# %% 6. 换成正常大小的数据：temps
section("6. temps")
temps = make_temps()
st = temps.stack(time=("day", "hour"))  # (city, day, hour) → (city, time)
print("stack:", st.dims, st.shape)
cc = np.corrcoef(st.values)  # 只认二维表的工具：每行一个城市，算城市之间的相关系数
print("城市:", st.city.values)
print(np.round(cc, 2))
print("unstack 回来和原来相等:", st.unstack("time").equals(temps))
ty = temps.expand_dims(year=[2026])
print("expand_dims:", dict(ty.sizes))
print("squeeze:", dict(ty.squeeze("year").sizes))
dates = [f"2026-01-{d:02d}" for d in temps.day.values]  # 每一天的日期字符串
tw = temps.assign_coords(date=("day", dates)).swap_dims(day="date")
print("swap_dims:", tw.dims)
print("上海 1 月 10 日 12 点:", tw.sel(city="Shanghai", date="2026-01-10", hour=12).values)

# %% 7. 常见坑：带 MultiIndex 的数据不能直接存 netCDF
section("7. MultiIndex 存盘")
folder = tempfile.mkdtemp()  # 临时文件夹，演示完不留文件
try:
    s.to_netcdf(os.path.join(folder, "stacked.nc"))
except NotImplementedError as err:
    print("NotImplementedError:", str(err).split(".")[0])
flat = s.reset_index("point")  # MultiIndex 拆成普通坐标 city 和 hour
print("reset_index 之后的坐标:", list(flat.coords))
flat.to_netcdf(os.path.join(folder, "stacked.nc"))  # 这次可以存
print("存盘成功")
