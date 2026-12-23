# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 11 集：归约、加权与累积

归约：沿某个维度把很多数变成一个数（mean、sum、max、std、quantile……），
用维度名字说“对什么求”，结果自动带着剩下的维度和坐标。
极值位置：argmax 给位置，idxmax 给坐标值。
加权：weighted(w).mean(dim)，权重按坐标标签对齐。
累积：cumsum、cumprod、cumulative(dim)，结果和原数组一样长。

本集先用小数组演示，再换成第 1 集的气温 temps、第 2 集的天气 make_weather()
和第 5 集的成绩长表 make_scores_long()。

运行（在本文件所在的文件夹里）：
    uv run --with xarray python ep11_reduce_weight_cumulative.py
或者装好 xarray 之后：
    python ep11_reduce_weight_cumulative.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import warnings

import numpy as np
import pandas as pd
import xarray as xr
from pyscience_xr_data import SUBJECTS, make_scores_long, make_temps, make_weather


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


# %% 1. 沿名字归约
section("1. 沿名字归约")
small = xr.DataArray(
    np.array([[3.0, 5.0, 4.0],
              [6.0, 9.0, 8.0]]),
    dims=("city", "day"),
    coords={"city": ["Beijing", "Shanghai"], "day": [1, 2, 3]},
    name="temp",
)
print("mean('day'):", small.mean("day").values)  # 每个城市 3 天的平均
print("mean('city'):", small.mean("city").values)  # 每天两个城市的平均
print("NumPy axis=1:", np.mean(small.values, axis=1))
flipped = small.transpose("day", "city")  # 维度顺序变了
print("转置后 mean('day'):", flipped.mean("day").values)  # 名字不变，结果不变
print("转置后 NumPy axis=1:", np.mean(flipped.values, axis=1))  # 位置变了，意思也变了
print("mean():", float(small.mean()))  # 不给维度：所有数一起平均
print("max('day'):", small.max("day").values, "sum('day'):", small.sum("day").values)
print("std('day'):", small.std("day").round(3).values)
print("结果的坐标:", list(small.mean("day").coords))  # 剩下的 city 坐标还在
try:
    small.mean("days")  # 名字写错
except ValueError as err:
    print("写错名字:", err)

# %% 2. 缺失值：skipna 和 min_count
section("2. 缺失值")
gap = xr.DataArray(
    np.array([[3.0, np.nan, 4.0],
              [np.nan, np.nan, np.nan]]),
    dims=("city", "day"),
    coords={"city": ["Beijing", "Shanghai"], "day": [1, 2, 3]},
)
print("mean('day'):", gap.mean("day").values)  # 默认跳过 NaN
print("skipna=False:", gap.mean("day", skipna=False).values)
print("np.mean:", np.mean(gap.values, axis=1))  # NumPy 默认不跳过
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    print("np.nanmean:", np.nanmean(gap.values, axis=1))  # 上海全是 NaN
print("NumPy 警告:", caught[0].message)
print("count('day'):", gap.count("day").values)  # 有几个有效值
print("sum('day'):", gap.sum("day").values)  # 全是 NaN 的和默认是 0
print("min_count=1:", gap.sum("day", min_count=1).values)  # 至少要 1 个有效值

# %% 3. 极值位置：argmax 和 idxmax
section("3. 极值位置")
print("max('day'):", small.max("day").values)
print("argmax('day'):", small.argmax("day").values)  # 第几个（从 0 数）
print("idxmax('day'):", small.idxmax("day").values)  # 哪一天（坐标值）
both = small.idxmax(["city", "day"])  # 一次传多个维度：返回字典
print("全表最热:", {k: v.item() for k, v in both.items()})
try:
    gap.argmax("day")  # 上海一行全是 NaN
except ValueError as err:
    print("argmax 全 NaN:", err)
print("idxmax 全 NaN:", gap.idxmax("day").values)

temps = make_temps()
hot_hour = temps.idxmax("hour")  # 每个城市每天最热的是几点
print(hot_hour.dims, hot_hour.shape)
print("北京前 5 天最热的时刻:", hot_hour.sel(city="Beijing", day=slice(1, 5)).values)
print("北京前 5 天最高气温:", temps.max("hour").sel(city="Beijing", day=slice(1, 5)).values)

# %% 4. 分位数
section("4. 分位数")
print("quantile(0.5):", small.quantile(0.5, dim="day").values)  # 中位数
print("median:", small.median("day").values)
q = temps.quantile([0.1, 0.9], dim=["day", "hour"])  # 多个分位数：多出一个 quantile 维度
print(q.dims, q.shape)
print(q.round(1).to_pandas())

# %% 5. 加权平均：学分当权重
section("5. 加权平均")
scores = make_scores_long().set_index(["student", "subject", "exam"])["score"].to_xarray()
print(scores.dims, scores.shape)
print("科目顺序:", scores.subject.values)  # to_xarray 按字母排序
credit = xr.DataArray(list(SUBJECTS.values()), dims="subject",
                      coords={"subject": list(SUBJECTS)}, name="credit")
print("学分:", dict(zip(credit.subject.values.tolist(), credit.values.tolist())))
a01 = scores.sel(student="A01", exam=1)
print("A01 第 1 次:", dict(zip(a01.subject.values.tolist(), a01.values.tolist())))
by_hand = float((a01 * credit).sum() / credit.sum())  # 按名字对齐后相乘
print("手算加权:", round(by_hand, 2))
gpa = scores.weighted(credit).mean("subject")
print("weighted:", round(float(gpa.sel(student="A01", exam=1)), 2))
print("普通平均:", round(float(a01.mean()), 2))
print("第 1 次 加权:", gpa.sel(exam=1).round(1).values)
print("A03、B02 加权:")
print(gpa.sel(student=["A03", "B02"]).round(1).to_pandas())
print("A03 第 2 次 用到的学分:",
      float(scores.weighted(credit).sum_of_weights("subject").sel(student="A03", exam=2)))
bad = credit.astype(float).where(credit.subject != "Math")  # 权重里有 NaN
try:
    scores.weighted(bad)
except ValueError as err:
    print("权重有 NaN:", err)

# %% 6. 累积：cumsum、cumprod、cumulative
section("6. 累积")
sales = xr.DataArray([12, 15, 9, 20], dims="month", coords={"month": [1, 2, 3, 4]})
print("cumsum:", sales.cumsum("month").values)  # 截至每个月的累计
growth = xr.DataArray([1.1, 1.2, 0.9], dims="year", coords={"year": [2024, 2025, 2026]})
print("cumprod:", growth.cumprod("year").round(3).values)  # 连乘：累计增长倍数
print("累计最大:", sales.cumulative("month").max().values)  # 到目前为止的最高
print("累计平均:", sales.cumulative("month").mean().round(2).values)

rain = make_weather()["precipitation"]
total = rain.cumsum("time")  # 逐小时累计降水
month_end = pd.date_range("2026-01-31", periods=12, freq="ME") + pd.Timedelta(hours=23)
by_month = total.sel(time=month_end)  # 取每个月最后一个小时
print(by_month.dims, by_month.shape)
print(by_month.sel(city="Shanghai").round(1).values)
print("全年:", by_month.isel(time=-1).round(1).to_pandas().to_dict())
