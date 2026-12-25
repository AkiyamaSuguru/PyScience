# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 28 集：回望设计哲学（上）——名字、标签与对齐

不引入新 API，用前面各集的例子把 xarray 的四条设计理念再走一遍，讲“为什么”：
    理念一  维度有名字        mean("day") 代替 mean(axis=1)
    理念二  坐标即标签        按标签选取、按标签对齐
    理念三  元数据随数据走    attrs 跟着进入计算
    理念四  操作按名字进行    归约、分组、窗口都写维度名
也正视代价：自动对齐的意外、额外开销、不适合的场景。

运行（在本文件所在的文件夹里）：
    uv run --with xarray python ep28_design_review.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import timeit

import numpy as np
import pandas as pd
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


# %% 1. 第 1 集的小数组：NumPy 和 xarray 并排
section("1. 第 1 集的小数组")
small = np.arange(24).reshape(2, 3, 4)  # 2 个城市 × 3 天 × 4 个时刻，顺序只记在脑子里
print("NumPy 把 3 天平均 small.mean(axis=1)：\n", small.mean(axis=1))
print("手滑写成 axis=0，不报错，其实是把两个城市平均：\n", small.mean(axis=0))

small_da = xr.DataArray(
    small,
    dims=("city", "day", "hour"),
    coords={"city": ["Beijing", "Shanghai"], "day": [1, 2, 3], "hour": [0, 6, 12, 18]},
)
print("xarray 写 mean('day')：\n", small_da.mean("day").values)
try:
    small_da.mean("days")  # 名字写错
except ValueError as err:
    print("名字写错：ValueError:", str(err)[:70], "...")

# 换一个软件导出，轴的顺序变了
small_dc = small.transpose(1, 0, 2)
print(
    "NumPy：顺序变了还用 axis=1，结果等于“手滑”那个：",
    bool(np.allclose(small_dc.mean(axis=1), small.mean(axis=0))),
)
small_da_dc = small_da.transpose("day", "city", "hour")
print(
    "xarray：顺序变了还写 mean('day')，结果不变：",
    bool(small_da_dc.mean("day").equals(small_da.mean("day"))),
)

# %% 2. 理念二：坐标即标签
section("2. 坐标即标签")
a = np.array([10.0, 20.0])  # 北京、上海
b = np.array([2.0, 1.0])  # 另一份表：顺序是上海、北京
print("NumPy 按位置相减（城市错位了）：", a - b)
a_da = xr.DataArray(a, dims="city", coords={"city": ["Beijing", "Shanghai"]})
b_da = xr.DataArray(b, dims="city", coords={"city": ["Shanghai", "Beijing"]})
print("xarray 按标签相减：", (a_da - b_da).to_pandas().to_dict())
print(
    "12 点：NumPy 要先查位置",
    [0, 6, 12, 18].index(12),
    "；xarray 直接 sel(hour=12)：",
    small_da.sel(hour=12).values.tolist(),
)

# 变体：广播也按名字。减去每个城市自己的平均（第 10 集）
daily_np = make_temps().mean("hour").values  # (4, 31)：城市 × 日期
city_mean = daily_np.mean(axis=1)  # (4,)
try:
    daily_np - city_mean  # NumPy 从最后一个轴对齐：31 对 4
except ValueError as err:
    print("NumPy 直接相减：ValueError:", err)
first4 = daily_np[:, :4]  # 只取前 4 天，形状 (4, 4)
wrong = first4 - first4.mean(axis=1)  # 不报错，但减的是“按列”排的城市平均
right = first4 - first4.mean(axis=1)[:, None]
print("只取 4 天时不报错，但结果错了：", not np.allclose(wrong, right))
daily_da = make_temps().mean("hour").isel(day=slice(0, 4))
print(
    "xarray 写 daily - daily.mean('day')，结果和正确答案一样：",
    bool(np.allclose((daily_da - daily_da.mean("day")).values, right)),
)

# %% 3. 自动对齐的“意外”和 join="exact"
section("3. 自动对齐的意外")
temps = make_temps()  # city × day × hour，4 个城市 1 月的逐小时气温
daily = temps.mean("hour")  # 日平均，city × day
station = daily.sel(city="Beijing")  # 31 天
backup = daily.sel(city="Beijing", day=slice(3, 31)) + 0.5  # 备用站：缺了 1、2 号，假设偏高 0.5 °C
diff = station - backup
print(
    "主站",
    station.sizes["day"],
    "天，备用站",
    backup.sizes["day"],
    "天，相减以后",
    diff.sizes["day"],
    "天（悄悄少了 2 天）",
)
print("差值的平均：", float(diff.mean().round(2)))
with xr.set_options(arithmetic_join="exact"):
    try:
        station - backup
    except ValueError as err:
        print("arithmetic_join='exact'：", type(err).__name__, ":", str(err)[:60], "...")
outer = xr.align(station, backup, join="outer")[1]
print("join='outer' 补出来的 NaN 个数：", int(outer.isnull().sum()))

# %% 4. 理念三：元数据随数据走
section("4. 元数据随数据走")
print("temps 的 attrs：", temps.attrs)
print("mean('hour') 以后：", temps.mean("hour").attrs)
c = xr.DataArray([1.0, 2.0], dims="x", attrs={"units": "degC", "source": "站 A"})
f = xr.DataArray([3.0, 4.0], dims="x", attrs={"units": "degF", "source": "站 A"})
print("单位冲突的两个数相加，attrs 剩下：", (c + f).attrs)
with xr.set_options(keep_attrs=False):
    print("keep_attrs=False 时，mean('hour') 以后：", temps.mean("hour").attrs)

# %% 5. 理念四：操作按名字进行
section("5. 操作按名字进行")
print("一天里哪个小时最热（各城市）：", temps.mean("day").idxmax("hour").to_pandas().to_dict())
print("3 小时滑动平均后的维度：", temps.rolling(hour=3, center=True).mean().dims)
print("每个城市的月平均：", temps.mean(["day", "hour"]).round(1).to_pandas().to_dict())

# %% 6. 代价一：额外开销
section("6. 额外开销")
tiny_np = np.arange(24.0).reshape(2, 3, 4)
tiny_da = small_da.astype(float)
n = 10000
t_np = timeit.timeit(lambda: tiny_np + tiny_np, number=n) / n * 1e6
t_da = timeit.timeit(lambda: tiny_da + tiny_da, number=n) / n * 1e6
print(
    f"24 个数相加一次：NumPy 约 {t_np:.1f} 微秒，xarray 约 {t_da:.1f} 微秒，"
    f"慢 {t_da / t_np:.0f} 倍左右"
)
big_np = np.random.default_rng(0).normal(size=(100, 100, 1000))
big_da = xr.DataArray(big_np, dims=("a", "b", "c"))
b_np = timeit.timeit(lambda: big_np.mean(axis=2), number=5) / 5 * 1e3
b_da = timeit.timeit(lambda: big_da.mean("c"), number=5) / 5 * 1e3
print(f"一千万个数求平均：NumPy 约 {b_np:.0f} 毫秒，xarray 约 {b_da:.0f} 毫秒")
print("（耗时每台电脑不同，看倍数就好）")

# %% 7. 代价二：不适合的场景
section("7. 不适合的场景")
quizzes = {"小明": [80, 92], "小红": [75, 88, 91, 70], "小刚": [95]}  # 每人测验次数不一样
longest = max(len(v) for v in quizzes.values())
padded = np.full((len(quizzes), longest), np.nan)
for i, v in enumerate(quizzes.values()):
    padded[i, : len(v)] = v
ragged = xr.DataArray(padded, dims=("student", "quiz"), coords={"student": list(quizzes)})
print("硬塞进网格：", ragged.shape, " 其中 NaN 占", int(ragged.isnull().sum()), "/", ragged.size)
table = pd.DataFrame([(k, s) for k, v in quizzes.items() for s in v], columns=["student", "score"])
print("用 pandas 长表，每行一次测验，一共", len(table), "行，没有 NaN")
print(table.groupby("student")["score"].mean().round(1).to_dict())

# %% 8. 四条理念和集数对照
section("8. 理念和集数")
principles = {
    "理念一 维度有名字": [1, 2, 3, 6, 8, 11],
    "理念二 坐标即标签": [3, 6, 7, 9, 10, 12, 13, 15, 23, 26],
    "理念三 元数据随数据走": [4, 17, 18, 19, 24],
    "理念四 操作按名字进行": [6, 10, 11, 12, 14, 21, 27],
}
for name, eps in principles.items():
    print(name, "：第", "、".join(str(e) for e in eps), "集")
