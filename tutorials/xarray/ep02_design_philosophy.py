# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 2 集：设计哲学初见 —— 名字、标签、元数据、按名操作

xarray 的四条核心理念：
    1. 维度有名字      —— 写 "hour"，不写 axis=1
    2. 坐标即标签      —— 按坐标值选数据；运算前按标签自动对齐
    3. 元数据随数据走  —— 单位、说明跟着数据进入计算和绘图
    4. 操作按名字进行  —— 归约、广播、窗口……都写维度名

每一条都先用一个能整个看清的小数组（2 个城市 × 4 个时刻）演示，
再换成第 1 集的气温数据 temps（4 个城市 × 31 天 × 24 小时），
最后预览一份新数据 weather（4 个城市 2026 年全年的逐小时天气）。

运行（在本文件所在的文件夹里）：
    uv run --with xarray --with matplotlib python ep02_design_philosophy.py
或者装好 xarray 和 matplotlib 之后：
    python ep02_design_philosophy.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import matplotlib

matplotlib.use("Agg")  # 不弹窗口，直接把图存成文件
import matplotlib.pyplot as plt
import numpy as np
import xarray as xr
from pyscience_xr_data import make_temps, make_weather

# 让 matplotlib 能显示中文：按顺序找下面这些字体，用电脑上有的第一个
plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "Microsoft YaHei", "PingFang SC", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False  # 负号用普通的减号，避免显示成方块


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


# %% 1. 一个裸数组：这 8 个数是什么？
section("1. 裸数组")
small = np.array([[-6, -4, 2, 0],
                  [2, 4, 10, 8]])
print(small)
print("small.shape:", small.shape)  # 只知道形状 (2, 4)，不知道每一行、每一列是什么

# %% 2. 同一份数据，做成 DataArray：数据 + 维度名 + 坐标 + 属性
section("2. DataArray 的三样东西：dims、coords、attrs")
da = xr.DataArray(
    small,
    dims=("city", "hour"),  # 维度名：第 0 轴叫 city，第 1 轴叫 hour
    coords={"city": ["Beijing", "Shanghai"], "hour": [0, 6, 12, 18]},  # 坐标：每个位置的标签
    name="temp",
    attrs={"units": "°C", "long_name": "气温"},  # 属性：普通字典，记单位和说明
)
print(da)

# %% 3. 理念一：维度有名字
section("3. 理念一：维度有名字")
print("NumPy  small.mean(axis=1):", small.mean(axis=1))  # 1 是哪个轴？要靠自己记
print(da.mean("hour"))  # 直接写维度名：把 hour 这一维平均掉
print("da.dims:", da.dims)  # 各个维度的名字（按顺序）
print("da.sizes:", dict(da.sizes))  # 每个维度的长度，按名字查
print("da.sizes['hour']:", da.sizes["hour"])

# %% 4. 理念二：坐标即标签（一）按坐标值选数据
section("4. 理念二：坐标即标签 · 按值选")
i = ["Beijing", "Shanghai"].index("Shanghai")  # NumPy：先查上海排第几
j = [0, 6, 12, 18].index(12)  # 再查 12 点排第几
print("NumPy  small[i, j]:", small[i, j], " i, j =", i, j)
print(da.sel(city="Shanghai", hour=12))  # xarray：直接写标签

# %% 5. 理念二：坐标即标签（二）运算前按标签自动对齐
section("5. 理念二：坐标即标签 · 自动对齐")
# 每个城市温度计的偏差，记录的顺序恰好是 上海、北京（和 da 相反）
bias = xr.DataArray([1, -1], dims="city", coords={"city": ["Shanghai", "Beijing"]})
print(bias)
# NumPy 只认位置：第 0 行减 1、第 1 行减 (-1)，把上海的偏差用到了北京头上
bias_np = np.array([1, -1])
print("NumPy  small - bias_np[:, None]:")
print(small - bias_np[:, None])
# xarray 先按 city 的标签把两边对齐，再相减
print("xarray  da - bias:")
print((da - bias).values)
print("结果的 city 顺序:", (da - bias).city.values)

# %% 6. 理念三：元数据随数据走
section("6. 理念三：元数据随数据走")
print("da.attrs:", da.attrs)
print("da.sel(city='Beijing').attrs:", da.sel(city="Beijing").attrs)  # 选数据：属性跟着走
print("da.mean('hour').attrs:", da.mean("hour").attrs)  # 归约：默认也保留属性
print("(da + 1).attrs:", (da + 1).attrs)  # 算术：默认也保留属性
# 两边的属性冲突（单位一个是 °C、一个是 °F）时，xarray 不替你猜，直接丢掉冲突的那一项
da_f = da * 9 / 5 + 32  # 换算成华氏度，属性被原样带过来，还写着 °C
da_f.attrs["units"] = "°F"  # 所以要自己改掉单位
print("(da + da_f).attrs:", (da + da_f).attrs)

# 画图时，坐标轴标签直接从名字、long_name 和 units 里来
temps = make_temps()
fig, ax = plt.subplots(figsize=(6, 3.4))
temps.sel(city="Harbin", day=1).plot(ax=ax, marker="o")
fig.tight_layout()
fig.savefig("ep02_harbin_day1.png", dpi=150)
print("y 轴标签:", ax.get_ylabel(), "| x 轴标签:", ax.get_xlabel(), "| 标题:", ax.get_title())

# 新数据预览：一年的天气，三个变量各有各的单位
weather = make_weather()
print(weather)
for name, var in weather.data_vars.items():  # 逐个取出变量名和变量
    print(name, var.attrs["long_name"], var.attrs["units"])

# %% 7. 理念四：操作按名字进行（一）按名字广播
section("7. 理念四：操作按名字进行 · 广播")
base = xr.DataArray([-2, 6], dims="city", coords={"city": ["Beijing", "Shanghai"]})  # 日平均
swing = xr.DataArray([-4, -2, 4, 2], dims="hour", coords={"hour": [0, 6, 12, 18]})  # 一天里的起伏
built = base + swing  # 维度名不同 → 自动拼成 city × hour
print(built)
print("和 small 一样吗？", np.array_equal(built.values, small))
# NumPy 要自己补轴：[:, None] 把 (2,) 变成 (2, 1)，[None, :] 把 (4,) 变成 (1, 4)
base_np, swing_np = np.array([-2, 6]), np.array([-4, -2, 4, 2])
print("NumPy  base_np[:, None] + swing_np[None, :]:")
print(base_np[:, None] + swing_np[None, :])

# %% 8. 理念四：操作按名字进行（二）维度顺序不同也能算
section("8. 理念四：操作按名字进行 · 维度顺序不同")
# 另一个气象站导出的数据：同样的城市和时刻，轴的顺序却是 时刻 × 城市
other = xr.DataArray(
    np.array([[-4, 4], [-2, 6], [4, 12], [2, 10]]),
    dims=("hour", "city"),
    coords={"hour": [0, 6, 12, 18], "city": ["Beijing", "Shanghai"]},
)
try:
    small + other.values  # NumPy：(2, 4) 和 (4, 2) 对不上
except ValueError as err:
    print("NumPy  ValueError:", err)
avg = (da + other) / 2  # xarray：按名字对上 city 和 hour
print(avg)

# 常见坑：维度名不统一。hour 和 hours 会被当成两个不同的维度，广播出一个更大的数组，不会报错
typo = other.rename(hour="hours")  # rename：给维度改名，这里故意改成 hours
print("(da + typo).dims:", (da + typo).dims, (da + typo).shape)

# %% 9. 理念四在真实大小数据上：一行一个操作，都写维度名
section("9. 理念四 · temps 上的按名操作")
print("temps.dims:", temps.dims, temps.shape)
print('temps.mean("day")             ->', temps.mean("day").dims)
print('temps.max("hour")             ->', temps.max("hour").dims)
print('temps.mean(["day", "hour"])   ->', temps.mean(["day", "hour"]).dims,
      temps.mean(["day", "hour"]).round(1).values)
print('temps.rolling(day=7).mean()   ->', temps.rolling(day=7).mean().dims)
print('temps - temps.mean("day")     ->', (temps - temps.mean("day")).dims)
