# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 17 集：绘图（一行出图的 .plot）

.plot 按数据的维度自动挑图，坐标名和 attrs 自动变成坐标轴标签：
    一维  da.plot()                       线图
    二维  da.plot()                       热力图（pcolormesh）
    三维及以上  da.plot()                 直方图
    da.plot.line(x="hour", hue="city")    每个城市一条线，自动加图例
    da.plot(col="city", col_wrap=2)       按城市分面，一个城市一张小图
    ds.plot.scatter(x=..., y=...)         Dataset 里两个变量画散点图

本集用小数组、第 1 集的 make_temps() 和第 2 集的 make_weather()。
所有图保存在本文件旁边的 ep17_figures 文件夹里。

运行（在本文件所在的文件夹里）：
    uv run --with xarray --with matplotlib python ep17_plotting.py
或者装好 xarray 和 matplotlib 之后：
    python ep17_plotting.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 只保存图片，不弹窗口；在 Jupyter 里可以删掉这一行
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import xarray as xr  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from pyscience_xr_data import make_temps, make_weather  # noqa: E402

OUT = Path(__file__).with_name("ep17_figures")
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
    candidates = ["Noto Sans CJK SC", "Microsoft YaHei", "SimHei", "PingFang SC",
                  "Heiti SC", "Source Han Sans SC", "WenQuanYi Micro Hei"]
    installed = {f.name for f in font_manager.fontManager.ttflist}
    for name in candidates:
        if name in installed:
            plt.rcParams["font.sans-serif"] = [name] + plt.rcParams["font.sans-serif"]
            plt.rcParams["axes.unicode_minus"] = False  # 负号用普通减号，避免显示成方框
            return name
    return None


def save(name):
    """
    保存当前的图，然后关掉它。

    Parameters
    ----------
    name : str
        文件名（不带扩展名），保存成 PNG。

    Returns
    -------
    None
    """
    plt.savefig(OUT / f"{name}.png", dpi=150, bbox_inches="tight")
    plt.close("all")


print("中文字体:", use_chinese_font())

# %% 1. 一维：线图
section("1. 一维线图")
t = xr.DataArray([2.0, 4.0, 3.0, 8.0, 6.0, 5.0, 9.0], dims="day", coords={"day": np.arange(1, 8)},
                 name="temp", attrs={"units": "°C", "long_name": "气温"})
lines = t.plot()  # 一维数据自动画线图
ax = plt.gca()
print("返回:", type(lines).__name__, type(lines[0]).__name__)
print("x 轴:", ax.get_xlabel(), "| y 轴:", ax.get_ylabel())  # y 轴来自 long_name 和 units
save("01_line")
t.plot(marker="o", color="tab:orange")  # 其余参数交给 matplotlib
save("01_line_marker")
plain = xr.DataArray([2.0, 4.0, 3.0, 8.0, 6.0, 5.0, 9.0], dims="day", name="temp")
plain.plot()  # 没有坐标、没有 attrs
print("没有 attrs 时 y 轴:", plt.gca().get_ylabel())
save("01_line_plain")

# %% 2. 二维：热力图
section("2. 二维热力图")
grid = xr.DataArray(np.arange(12.0).reshape(3, 4), dims=("city", "hour"),
                    coords={"city": ["A", "B", "C"], "hour": [0, 6, 12, 18]},
                    name="temp", attrs={"units": "°C"})
mesh = grid.plot()  # 二维数据自动画 pcolormesh
print("返回:", type(mesh).__name__, "| x:", plt.gca().get_xlabel(), "| y:", plt.gca().get_ylabel())
print("色标:", mesh.colorbar.ax.get_ylabel())
save("02_mesh")

# %% 3. 三维：直方图
section("3. 三维直方图")
temps = make_temps()  # (city: 4, day: 31, hour: 24)
temps.plot()  # 三维及以上自动画直方图，把所有数放在一起数
print("x 轴:", plt.gca().get_xlabel())
save("03_hist")

# %% 4. 城市 × 时刻的热力图
section("4. 城市 × 时刻")
by_hour = temps.mean("day")  # (city, hour)：每个城市每个时刻的 1 月平均
print("attrs 还在:", by_hour.attrs.get("long_name"), by_hour.attrs.get("units"))
by_hour.plot(x="hour", cmap="RdYlBu_r")  # x 轴指定为 hour
print("x:", plt.gca().get_xlabel(), "| y:", plt.gca().get_ylabel())
save("04_city_hour")

# %% 5. hue：每个城市一条线
section("5. hue")
lines = by_hour.plot.line(x="hour", hue="city")  # 按 city 分组上色
print("线的条数:", len(lines), "| 图例标题:", plt.gca().get_legend().get_title().get_text())
save("05_hue")

# %% 6. col：分面图
section("6. col 分面")
by_day = temps.mean("hour")  # (city, day)：每天的平均气温
fg = by_day.plot(col="city", col_wrap=2)  # 一个城市一张小图，每行 2 张
print("返回:", type(fg).__name__, "| 小图:", fg.axs.shape)
save("06_facet")
fg = by_day.plot(col="city", col_wrap=2, sharey=False)  # 每张小图用自己的 y 轴范围
save("06_facet_free")
three = temps.isel(day=[0, 1, 2])  # 只取前 3 天：(city, day: 3, hour)
fg = three.plot.line(x="hour", hue="city", col="day")  # col 和 hue 一起用
print("col + hue 小图:", fg.axs.shape, [ax.get_title() for ax in fg.axs.flat])
save("06_col_hue")

# %% 7. 两个变量画在一起
section("7. 两个变量")
bj = make_weather().sel(city="Beijing", time="2026-07").resample(time="1D")
daily = xr.Dataset({"temperature": bj.mean()["temperature"],
                    "precipitation": bj.sum()["precipitation"]})  # 气温求平均，降水求总量
daily["precipitation"].attrs = {"units": "mm", "long_name": "日降水量"}
fig, ax1 = plt.subplots(figsize=(8, 3.5))
daily["temperature"].plot(ax=ax1, color="tab:red")  # ax= 指定画在哪个坐标系上
ax2 = ax1.twinx()  # matplotlib：共用 x 轴的第二个 y 轴
daily["precipitation"].plot.step(ax=ax2, color="tab:blue")
print("左 y:", ax1.get_ylabel(), "| 右 y:", ax2.get_ylabel())
save("07_two_vars")
year = make_weather().sel(city="Beijing").resample(time="1D").mean()
year.plot.scatter(x="temperature", y="humidity", s=8)  # Dataset 的散点图
print("散点 x:", plt.gca().get_xlabel(), "| y:", plt.gca().get_ylabel())
save("07_scatter")

# %% 8. 常见坑
section("8. 常见坑")
try:
    make_weather().plot()  # Dataset 不能直接 .plot()
except ValueError as err:
    print("ValueError:", err)
try:
    temps.plot.line()  # 三维数据画不了线图
except ValueError as err:
    print("ValueError:", err)
try:
    by_hour.plot(x="hours")  # 维度名写错
except ValueError as err:
    print("ValueError:", err)
plt.close("all")
print("图已保存到:", OUT.name, sorted(p.name for p in OUT.glob("*.png")))
