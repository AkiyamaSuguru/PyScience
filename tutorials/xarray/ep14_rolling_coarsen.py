# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 14 集：滑动窗口（rolling、coarsen 与 rolling_exp）

窗口按维度的名字来写，代码读起来就是物理操作：
    rolling(time=24).mean()          24 小时滑动平均（窗口一格一格往前挪）
    rolling(time=24, center=True)    结果放在窗口中间，不放在窗口末尾
    rolling(...).construct("window") 把每个窗口摊开成一个新维度，方便看清楚
    coarsen(time=6).mean()           每 6 个点并成 1 个（窗口不重叠）
    rolling_exp(time=24).mean()      指数加权平均（需要 numbagg）

本集先用 7 天的小数组演示，再换成第 2 集的全年天气 make_weather()。

运行（在本文件所在的文件夹里）：
    uv run --with xarray --with numbagg python ep14_rolling_coarsen.py
或者装好 xarray 之后：
    python ep14_rolling_coarsen.py
没有装 numbagg 时，第 7 节会跳过 rolling_exp，其他部分照常运行。

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import importlib.util

import numpy as np
import xarray as xr
from pyscience_xr_data import make_weather

HAS_NUMBAGG = importlib.util.find_spec("numbagg") is not None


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


# %% 1. rolling：小数组
section("1. rolling 小数组")
t = xr.DataArray([2.0, 4.0, 3.0, 8.0, 6.0, 5.0, 9.0], dims="day",
                 coords={"day": np.arange(1, 8)}, name="temp")  # 一周 7 天的气温
roll = t.rolling(day=3)  # 只是记下“沿 day 每 3 个一组”，还没有算
print(type(roll).__name__)
print("3 天滑动平均:", roll.mean().round(2).values)  # 结果放在窗口末尾，前 2 个是 NaN
print("center=True:", t.rolling(day=3, center=True).mean().round(2).values)  # 放在中间
print("min_periods=1:", t.rolling(day=3, min_periods=1).mean().round(2).values)  # 有 1 个就算
print("3 天最高:", roll.max().values)
print("3 天中位数:", roll.median().values)

# %% 2. construct：把窗口摊开看
section("2. construct")
win = t.rolling(day=3).construct("window")  # 多出一个名叫 window 的维度
print(win.dims, win.shape)
print(win.values)
print("沿 window 求平均:", win.mean("window").round(2).values)  # 默认跳过 NaN
print("不跳过 NaN:", win.mean("window", skipna=False).round(2).values)  # 和 rolling 一样

# %% 3. coarsen：不重叠的分块
section("3. coarsen")
pair = t.coarsen(day=2, boundary="trim").mean()  # 每 2 天并成 1 个，多出来的第 7 天丢掉
print("trim:", pair.values, "day 坐标:", pair.day.values)  # 坐标也被平均了
print("pad:", t.coarsen(day=2, boundary="pad").mean().values)  # 补 NaN 凑满最后一块
grid = xr.DataArray(np.arange(16.0).reshape(4, 4), dims=("y", "x"),
                    coords={"y": [0, 1, 2, 3], "x": [0, 1, 2, 3]})  # 4×4 的小格子
print("2×2 分块平均:\n", grid.coarsen(y=2, x=2).mean().values)
print("2×2 滑动平均:\n", grid.rolling(y=2, x=2).mean().values)  # 同时在两个维度上滑动

# %% 4. 正常大小：24 小时滑动平均
section("4. 24 小时滑动平均")
weather = make_weather()
temp = weather["temperature"]  # (time: 8760, city: 4)
bj = temp.sel(city="Beijing")
m24 = bj.rolling(time=24).mean()
m24c = bj.rolling(time=24, center=True).mean()
print("NaN 个数:", int(m24.isnull().sum()), int(m24c.isnull().sum()))
first = float(bj.isel(time=slice(0, 24)).mean())
print("头 24 小时平均:", round(first, 3))
print("center=False 放在:", m24.time.dt.strftime("%m-%d %H:%M").values[23],
      round(float(m24.isel(time=23)), 3))
print("center=True 放在:", m24c.time.dt.strftime("%m-%d %H:%M").values[12],
      round(float(m24c.isel(time=12)), 3))
both = weather[["temperature", "humidity"]].rolling(time=24).mean()  # Dataset 一起滑动
print(list(both.data_vars), both["temperature"].shape)
spread = bj.rolling(time=24).max() - bj.rolling(time=24).min()  # 24 小时内的温差
print("头 24 小时温差:", round(float(spread.isel(time=23)), 2))

# %% 5. 逐日平均再平滑：为什么要 center
section("5. 7 天平滑")
day = temp.resample(time="1D").mean()  # 先变成逐日
week_c = day.rolling(time=7, center=True).mean()
week_end = day.rolling(time=7).mean()
bj_week = week_c.sel(city="Beijing").isel(time=slice(0, 5))
print(week_c.shape, "北京前 5 天:", bj_week.round(2).values)


def hottest(da):
    """
    找出北京最热的那一天。

    Parameters
    ----------
    da : xarray.DataArray
        带 time 和 city 两个维度的逐日气温。

    Returns
    -------
    str
        最热那天的日期，格式是 YYYY-MM-DD。
    """
    return da.sel(city="Beijing").idxmax("time").dt.strftime("%Y-%m-%d").item()


print("原始逐日:", hottest(day), "居中平滑:", hottest(week_c), "放在末尾:", hottest(week_end))

# %% 6. coarsen 对比 resample
section("6. coarsen 对比 resample")
try:
    temp.coarsen(time=6).mean()  # season 坐标是文字，没法求平均
except TypeError as err:
    print("TypeError:", str(err)[:60])
c6 = temp.coarsen(time=6, coord_func={"season": "min"}).mean()  # 或者先 drop_vars("season")
r6 = temp.resample(time="6h").mean()
print(c6.shape, r6.shape, "数值一样:", bool(np.allclose(c6.values, r6.values)))
print("coarsen 标签:", c6.time.dt.strftime("%H:%M").values[:2],
      "resample 标签:", r6.time.dt.strftime("%H:%M").values[:2])
plain = bj.drop_vars("season")
lost = plain.drop_isel(time=[5, 6, 7])  # 模拟丢了 05、06、07 点三条记录
lc = lost.coarsen(time=6, boundary="trim").mean()  # 按“个数”分块
lr = lost.resample(time="6h").mean()  # 按“钟点”分块
print("coarsen 标签:", lc.time.dt.strftime("%H:%M").values[:3], lc.values[:3].round(2))
print("resample 标签:", lr.time.dt.strftime("%H:%M").values[:3], lr.values[:3].round(2))
print("没丢时:", plain.resample(time="6h").mean().values[:3].round(2))

# %% 7. rolling_exp：指数加权
section("7. rolling_exp")
if HAS_NUMBAGG:
    print("span=2:", t.rolling_exp(day=2).mean().round(3).values)  # 默认 window_type="span"
    print("alpha=0.5:", t.rolling_exp(day=0.5, window_type="alpha").mean().round(3).values)
    ew = bj.rolling_exp(time=24).mean()
    print("北京前 3 小时:", ew.isel(time=slice(0, 3)).round(2).values,
          "NaN 个数:", int(ew.isnull().sum()))
else:
    print("没有装 numbagg，跳过 rolling_exp")

# %% 8. 常见坑
section("8. 常见坑")
try:
    t.rolling(day="3D")  # 窗口要写整数个点，不能写时间长度
except TypeError as err:
    print("TypeError:", err)
try:
    t.rolling(days=3)  # 维度名写错
except KeyError as err:
    print("KeyError:", err)
try:
    t.rolling(day=10).mean()  # 窗口比数据还长，真正计算时才报错
except ValueError as err:
    print("ValueError:", err)
try:
    t.coarsen(day=2).mean()  # 默认 boundary="exact"，7 不能被 2 整除
except ValueError as err:
    print("ValueError:", err)
