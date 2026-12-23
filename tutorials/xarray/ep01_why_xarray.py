# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 1 集：裸数组的烦恼 —— 为什么需要 xarray

数据是简单的气温：城市 × 日期 × 时刻。
每一部分都先用一个能整个看清的小数组（2 个城市 × 3 天 × 4 个时刻，数值就是 0 到 23）演示，
再把同样的代码用在 4 个城市 × 31 天 × 24 小时的气温上。
对比同一个问题在 NumPy 数组、pandas 长表和 xarray.DataArray 里的答案：
“axis=1 到底是什么？”

运行（在本文件所在的文件夹里）：
    uv run --with xarray python ep01_why_xarray.py
或者装好 xarray 之后：
    python ep01_why_xarray.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import numpy as np
import pandas as pd
import xarray as xr
from pyscience_xr_data import make_temps, make_temps_numpy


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


# %% 1. NumPy：小数组
section("1. NumPy · 小数组")
# np.arange(24)：生成 0, 1, ..., 23 这 24 个整数（一维）
# .reshape(2, 3, 4)：不改数值，只把它们重新排成 2 块、每块 3 行 4 列
# 把它想成“气温”：2 个城市 × 3 天 × 4 个时刻（0、6、12、18 点）
small = np.arange(24).reshape(2, 3, 4)
print(small)
print("small.shape:", small.shape)  # 约定：轴 0 = 城市，轴 1 = 日期，轴 2 = 时刻（只记在脑子里）

# .mean(axis=k)：沿第 k 号轴求平均，这个轴就消失了
print("small.mean(axis=1)  # 把 3 天平均（正确）")
print(small.mean(axis=1))
print("small.mean(axis=0)  # 手滑写成 0：其实是把两个城市平均")
print(small.mean(axis=0))

# 取 12 点的气温：先查出 12 点在第几个位置
hours_s = np.array([0, 6, 12, 18])
k = hours_s.tolist().index(12)  # tolist：变成 Python 列表；index：查某个值在第几个
print("k:", k)
print("small[:, :, k]  # 冒号 = 这一轴全要")
print(small[:, :, k])

# 换一个软件导出，轴的顺序变成 (日期, 城市, 时刻)
# transpose(1, 0, 2)：新的第 0、1、2 号轴 = 原来的第 1、0、2 号轴
small_dc = small.transpose(1, 0, 2)
print("small_dc.shape:", small_dc.shape)
# 还用原来那行 mean(axis=1)：现在 1 号轴是城市，结果等于“手滑”的那个
print("np.allclose(small_dc.mean(axis=1), small.mean(axis=0)):",
      np.allclose(small_dc.mean(axis=1), small.mean(axis=0)))

# %% 2. NumPy：4 个城市 × 31 天 × 24 小时
section("2. NumPy · 4 个城市 1 月的逐小时气温")
temps, city, day, hour = make_temps_numpy()
print("temps.shape:", temps.shape)  # 三个数字，没有名字
print("city:", city)
print("temps.mean(axis=1).shape:", temps.mean(axis=1).shape)  # 把 31 天平均（正确）
print("temps.mean(axis=0).shape:", temps.mean(axis=0).shape)  # 写错也不报错
j = city.tolist().index("Shanghai")  # 上海在第几个
print("j:", j, " temps[j].shape:", temps[j].shape)
temps_dc = temps.transpose(1, 0, 2)  # (日期, 城市, 时刻)
print("np.allclose(temps_dc.mean(axis=1), temps.mean(axis=0)):",
      np.allclose(temps_dc.mean(axis=1), temps.mean(axis=0)))

# %% 3. pandas：小数组
section("3. pandas · 小数组")
city_s = np.array(["Beijing", "Shanghai"])
day_s = np.array([1, 2, 3])
# np.meshgrid：给每个数据点配上它的城市、日期、时刻；indexing="ij" 让轴的顺序和 small 一样
C, D, H = np.meshgrid(city_s, day_s, hours_s, indexing="ij")
# .ravel()：按顺序摊平成一维；pd.DataFrame：把几个一维数组拼成一张表
df_s = pd.DataFrame({"city": C.ravel(), "day": D.ravel(),
                     "hour": H.ravel(), "temp": small.ravel()})
print("df_s.shape:", df_s.shape)
print(df_s.head(6))
# groupby：把城市和时刻都相同的行分到一组（每组 3 行 = 3 天），再求 temp 的平均
grouped = df_s.groupby(["city", "hour"])["temp"].mean()
print(grouped.head(4))
# unstack("hour")：把 hour 这一层索引“立起来”变成列
print(grouped.unstack("hour"))

# %% 4. pandas：真实大小
section("4. pandas · 4 个城市 1 月的逐小时气温")
C, D, H = np.meshgrid(city, day, hour, indexing="ij")
df = pd.DataFrame({"city": C.ravel(), "day": D.ravel(),
                   "hour": H.ravel(), "temp": temps.ravel()})
print("df.shape:", df.shape)
mem_np = temps.nbytes / 1e3
mem_df = df.memory_usage(deep=True).sum() / 1e3  # deep=True：把字符串真正占的内存也算上
print(f"数组 {mem_np:.1f} kB，长表 {mem_df:.1f} kB，约 {mem_df / mem_np:.0f} 倍")
back = (df.sort_values(["city", "day", "hour"])["temp"]
        .to_numpy().reshape(4, 31, 24))
print("排序后变回数组，和原来顺序一样吗？", np.array_equal(back, temps))
# 注意：sort_values 按字母排城市，Beijing、Guangzhou、Harbin、Shanghai，和原来的顺序不同
wide = df.pivot_table(index=["city", "day"], columns="hour", values="temp")
print("宽表 wide.shape:", wide.shape)

# %% 5. xarray：小数组
section("5. xarray · 小数组")
# xr.DataArray：带标签的数组 = 数据 + 维度名 + 坐标
da = xr.DataArray(
    small,
    dims=("city", "day", "hour"),
    coords={"city": city_s, "day": day_s, "hour": hours_s},
    name="temp",
)
print(da)
print(da.mean("day"))  # 括号里直接写维度名
try:
    da.mean("days")  # 名字写错
except ValueError as err:
    print("ValueError:", err)
da_dc = da.transpose("day", "city", "hour")  # 用名字写新顺序
xr.testing.assert_allclose(da_dc.mean("day"), da.mean("day"))  # 不一致才会报错
print("da_dc.dims:", da_dc.dims, "→ 结果一致")
print(da.sel(hour=12))  # sel = select：按坐标值选择

# %% 6. xarray：真实大小
section("6. xarray · 4 个城市 1 月的逐小时气温")
temps_da = xr.DataArray(
    temps,
    dims=("city", "day", "hour"),
    coords={"city": city, "day": day, "hour": hour},
    name="temperature",
    attrs={"units": "°C"},
)
print("mean('day') 和 NumPy 正确结果一致：",
      np.allclose(temps_da.mean("day").values, temps.mean(axis=1)))
print("sel(city='Shanghai') 和 temps[j] 一致：",
      np.array_equal(temps_da.sel(city="Shanghai").values, temps[j]))
print("每个城市 1 月平均气温（°C）：")
print(temps_da.mean(["day", "hour"]).round(1).to_series())

# %% 7. 示例数据生成器
section("7. make_temps()")
t = make_temps()
print(t.dims, t.shape)
print(t.attrs)
print("xarray", xr.__version__, "| numpy", np.__version__, "| pandas", pd.__version__)
