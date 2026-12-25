# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 15 集：插值、重新索引与微积分

坐标不只是标签，还是可以拿来计算的数：
    reindex(hour=[...])        只认已有的标签，没有的位置填 NaN
    interp(hour=[...])         按坐标的数值插值，算出新位置上的值（需要 scipy）
    b.interp_like(a)           把 b 插值到 a 的坐标上，两份数据就能对齐相减
    differentiate("x")         沿坐标求导，步长用坐标的真实间距
    integrate("x")             沿坐标积分（梯形法）
    cumulative_integrate("x")  累积积分

本集用小数组、两个城市采样时刻不同的气温，以及简单的函数 z = sin x · cos y 演示。

运行（在本文件所在的文件夹里）：
    uv run --with xarray --with scipy python ep15_interp_calculus.py
或者装好 xarray 和 scipy 之后：
    python ep15_interp_calculus.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import numpy as np
import pandas as pd
import xarray as xr
from pyscience_xr_data import make_weather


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


# %% 1. reindex：只认已有的标签
section("1. reindex")
t = xr.DataArray([2.0, 5.0, 8.0, 6.0], dims="hour", coords={"hour": [0, 3, 6, 9]},
                 name="temp")  # 每 3 小时记一次气温
new = [0, 1.5, 3, 4.5, 6]
print("reindex:", t.reindex(hour=new).values)  # 1.5、4.5 原来没有，填 NaN
print("fill_value=0:", t.reindex(hour=new, fill_value=0).values)  # 指定填什么
print("method='nearest':", t.reindex(hour=new, method="nearest").values)  # 抄最近的已有值

# %% 2. interp：按数值插值
section("2. interp")
print("interp:", t.interp(hour=[1.5, 4.5]).values)  # 默认线性插值
full = t.interp(hour=[0, 1.5, 3, 4.5, 6, 7.5, 9, 10])
print("更多位置:", full.values)  # 10 超出 0–9 的范围，默认 NaN
print("nearest:", t.interp(hour=[1.5, 4.5], method="nearest").values)
print("cubic:", t.interp(hour=np.arange(0, 10, 1.5), method="cubic").round(3).values)
print("外推:", t.interp(hour=[10], kwargs={"fill_value": "extrapolate"}).round(3).values)
two = xr.DataArray([[2.0, 5.0, 8.0, 6.0], [10.0, 12.0, 15.0, 11.0]], dims=("city", "hour"),
                   coords={"city": ["A", "B"], "hour": [0, 3, 6, 9]})
mid = two.interp(hour=4.5)  # 只沿 hour 插值，city 不动
print("两个城市 4.5 点:", mid.values, mid.dims)

# %% 3. interp_like：两个城市，采样时刻不同
section("3. interp_like")
hrs = np.arange(24)
a = xr.DataArray(np.round(8 + 6 * np.sin((hrs - 9) / 24 * 2 * np.pi), 1), dims="time",
                 coords={"time": pd.date_range("2026-03-01 00:00", periods=24, freq="h")},
                 name="A")  # A 城整点记录
b = xr.DataArray(np.round(11 + 4 * np.sin((hrs + 0.5 - 9) / 24 * 2 * np.pi), 1), dims="time",
                 coords={"time": pd.date_range("2026-03-01 00:30", periods=24, freq="h")},
                 name="B")  # B 城半点记录
print("A 前 4 个:", a.values[:4], "B 前 4 个:", b.values[:4])
diff = a - b  # 自动对齐：两边没有一个时刻相同
print("直接相减:", dict(diff.sizes))
print("reindex_like 全是 NaN:", int(b.reindex_like(a).isnull().sum()), "个")
b_on_a = b.interp_like(a)  # 把 B 插值到 A 的整点上
print("插值后:", b_on_a.values[:4], b_on_a.time.dt.strftime("%H:%M").values[:3])
gap = a - b_on_a
print("温差:", dict(gap.sizes), gap.values[:4], "NaN 个数:", int(gap.isnull().sum()))

# %% 4. differentiate：沿坐标求导
section("4. differentiate")
y = xr.DataArray(np.arange(5.0) ** 2, dims="x", coords={"x": np.arange(5.0)})  # y = x²
print("dy/dx:", y.differentiate("x").values, "解析 2x:", 2 * y.x.values)
print("坐标乘 100:", y.assign_coords(x=y.x * 100).differentiate("x").values)
uneven = xr.DataArray([0.0, 1.0, 4.0, 16.0], dims="x", coords={"x": [0, 1, 2, 4]})
print("不等间距:", uneven.differentiate("x").values)

# %% 5. 二维函数：z = sin x · cos y
section("5. 曲面求导")
xs = np.linspace(0, 2 * np.pi, 101)
ys = np.linspace(0, np.pi, 51)
X = xr.DataArray(xs, dims="x", coords={"x": xs})
Y = xr.DataArray(ys, dims="y", coords={"y": ys})
z = np.sin(X) * np.cos(Y)  # 按名字广播成 (x, y)
print(z.dims, z.shape)
dzdx = z.differentiate("x")  # 只沿 x 求导，y 不动
exact = np.cos(X) * np.cos(Y)
print("和解析结果 cos x · cos y 的最大误差:", round(float(abs(dzdx - exact).max()), 5))

# %% 6. integrate 与 cumulative_integrate
section("6. 积分")
xi = np.linspace(0, np.pi, 101)
s = xr.DataArray(np.sin(xi), dims="x", coords={"x": xi})
print("∫ sin x dx (0 到 π):", round(float(s.integrate("x")), 5), "解析结果 2")
print("只用 11 个点:", round(float(s.isel(x=slice(None, None, 10)).integrate("x")), 5))
print("np.trapezoid:", round(float(np.trapezoid(s.values, s.x.values)), 5))
ci = s.cumulative_integrate("x")  # 每个位置给出从 0 积到这里的值
print("累积积分最后一个:", round(float(ci[-1]), 5),
      "和 1 - cos x 的最大误差:", round(float(abs(ci - (1 - np.cos(ci.x))).max()), 5))
part = z.sel(x=slice(0, np.pi), y=slice(0, np.pi / 2))
print("二重积分:", round(float(part.integrate(["x", "y"])), 4), "解析结果 2")

# %% 7. 时间坐标求导和积分
section("7. 时间坐标")
temp = make_weather()["temperature"].sel(city="Beijing", time="2026-03-01")
per_default = temp.differentiate("time")
print("默认单位:", per_default.values[:2], "时间精度:", temp.time.dtype)
per_hour = temp.differentiate("time", datetime_unit="h")  # 每小时变化多少度
print("每小时:", per_hour.round(2).values[:4])
print("升温最快:", per_hour.idxmax().dt.strftime("%H:%M").item(), round(float(per_hour.max()), 2))
area = float(temp.integrate("time", datetime_unit="h"))  # 度·小时
print("对时间积分:", round(area, 2), "度·小时，除以 23 小时:", round(area / 23, 3),
      "简单平均:", round(float(temp.mean()), 3))

# %% 8. 常见坑
section("8. 常见坑")
try:
    t.interp(hours=1.5)  # 维度名写错
except ValueError as err:
    print("ValueError:", str(err)[:60])
try:
    xr.DataArray([1.0, 2.0, 3.0], dims="hour", coords={"hour": [0, 0, 3]}).reindex(hour=[0, 1, 3])
except ValueError as err:
    print("ValueError:", err)
no_coord = xr.DataArray([0.0, 1.0, 4.0, 9.0], dims="x")  # 没有坐标：按下标 0、1、2、3 算
print("没有坐标的导数:", no_coord.differentiate("x").values)
try:
    t.integrate(dim="hour")  # 参数名是 coord，不是 dim
except TypeError as err:
    print("TypeError:", err)
