# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 16 集：拟合（polyfit 与 curvefit）

按维度的名字拟合，其余的维度自动一组一组地分别拟合：
    y.polyfit("day", deg=1)                  沿 day 拟合一条直线，结果按 degree 排好
    xr.polyval(y.day, coefficients)          用拟合出的系数算出拟合曲线
    t.curvefit("hour", func, p0={...})       用自己写的函数拟合（需要 scipy），
                                             每个城市、每一天各拟合一次

本集先用 5 天的小数组，再用第 1 集的 make_temps()：4 个城市 1 月 31 天、每天 24 小时的气温。

运行（在本文件所在的文件夹里）：
    uv run --with xarray --with scipy python ep16_fitting.py
或者装好 xarray 和 scipy 之后：
    python ep16_fitting.py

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


def per_city(da, digits=3):
    """
    把一个只有 city 维度的 DataArray 变成 {城市: 数值} 的字典，方便打印。

    Parameters
    ----------
    da : xarray.DataArray
        只有 city 一个维度的数组。
    digits : int, optional
        保留几位小数，默认 3。

    Returns
    -------
    dict
        键是城市名（str），值是保留了 digits 位小数的数（float 或 int）。
    """
    return {str(k): round(v.item(), digits) for k, v in zip(da.city.values, da)}


def daily(hour, mean, amp, peak):
    """
    一天里的气温曲线：日平均气温加上一条 24 小时为周期的余弦曲线。

    Parameters
    ----------
    hour : array_like
        几点钟（0–23）。
    mean : float
        日平均气温（°C）。
    amp : float
        振幅（°C），最高温比日平均高多少；日温差约等于 2 × amp。
    peak : float
        最热的时刻（几点钟）。

    Returns
    -------
    array_like
        每个时刻的气温。
    """
    return mean + amp * np.cos(2 * np.pi * (hour - peak) / 24)


# %% 1. polyfit：小数组拟合一条直线
section("1. polyfit 小数组")
y = xr.DataArray([2.1, 3.9, 6.2, 7.8, 10.1], dims="day", coords={"day": [1, 2, 3, 4, 5]},
                 name="temp")  # 5 天的气温，差不多每天升 2 度
p = y.polyfit("day", deg=1)  # 返回 Dataset，变量叫 polyfit_coefficients
print(p)
coef = p["polyfit_coefficients"]
print("系数:", coef.values, "degree:", coef.degree.values)  # degree 1 是斜率，0 是截距
print("np.polyfit:", np.polyfit(y.day.values, y.values, 1))
print("拟合值:", xr.polyval(y.day, coef).round(2).values)  # 用系数算回每一天的值
print("二次:", y.polyfit("day", deg=2)["polyfit_coefficients"].round(4).values)
full = y.polyfit("day", deg=1, full=True)  # 多给出残差等信息
print("残差平方和:", round(float(full["polyfit_residuals"]), 3))

# %% 2. 多个城市一次拟合
section("2. 两个城市")
two = xr.DataArray([[2.1, 3.9, 6.2, 7.8, 10.1], [9.0, 8.2, 6.9, 6.1, 5.0]], dims=("city", "day"),
                   coords={"city": ["A", "B"], "day": [1, 2, 3, 4, 5]}, name="temp")
c2 = two.polyfit("day", deg=1)["polyfit_coefficients"]  # 每个城市各拟合一条直线
print(c2.dims)
print(c2.round(3).values)

# %% 3. 正常大小：1 月的升温或降温速度
section("3. 1 月的趋势")
t = make_temps()  # (city: 4, day: 31, hour: 24)
day_mean = t.mean("hour")  # 每天的平均气温 (city, day)
trend = day_mean.polyfit("day", deg=1, full=True)
slope = trend["polyfit_coefficients"].sel(degree=1)
print("每天升温（°C/天）:", per_city(slope))
print("残差平方和:", per_city(trend["polyfit_residuals"], 1))
worst = trend["polyfit_residuals"].idxmax("city").item()
print("直线拟合最差的城市:", worst)

# %% 4. curvefit：一天的气温曲线
section("4. curvefit 一天")
one = t.sel(city="Beijing", day=1)  # 北京 1 月 1 日的 24 个小时
fit1 = one.curvefit("hour", daily, p0={"mean": 0, "amp": 5, "peak": 14})
print(fit1)
pars = fit1["curvefit_coefficients"]
print("参数:", {str(k): round(v.item(), 2) for k, v in zip(pars.param.values, pars)})
err = np.sqrt(np.diag(fit1["curvefit_covariance"].values))  # 协方差对角线开根号 = 标准误差
print("标准误差:", err.round(3))

# %% 5. 每个城市、每一天一起拟合
section("5. 全部拟合")
fits = t.curvefit("hour", daily, p0={"mean": 0, "amp": 5, "peak": 14})
c = fits["curvefit_coefficients"]
print(c.dims, c.shape)  # 4 个城市 × 31 天 × 3 个参数
table = c.mean("day")  # 每个城市 31 天的平均参数
print(table.round(2).values)
print("日温差 ≈ 2 × amp:", per_city(2 * table.sel(param="amp"), 1))

# %% 6. 拟合质量
section("6. 拟合质量")
curve = daily(t.hour, c.sel(param="mean"), c.sel(param="amp"), c.sel(param="peak"))
rmse = np.sqrt(((t - curve) ** 2).mean("hour"))  # 每个城市每一天的均方根误差
print(rmse.dims, "平均:", round(float(rmse.mean()), 3), "最大:", round(float(rmse.max()), 3))
flag = rmse > 0.5  # 误差超过 0.5 °C 的标出来
print("超过 0.5 °C 的天数:", per_city(flag.sum("day")))
bad = rmse.where(flag, drop=True)
print("是哪几天:", [(str(ci), int(d)) for ci in bad.city.values for d in bad.day.values
                    if bool(flag.sel(city=ci, day=d))])

# %% 7. 常见坑
section("7. 常见坑")
no_p0 = one.curvefit("hour", daily)["curvefit_coefficients"]  # 不给初值：默认全是 1
print("不给 p0:", no_p0.round(2).values)  # 振幅是负的，最热时刻错了 12 小时
bounded = one.curvefit("hour", daily, p0={"mean": 0, "amp": 5, "peak": 2},
                       bounds={"amp": (0, np.inf), "peak": (0, 24)})["curvefit_coefficients"]
print("初值差还加了边界:", bounded.round(2).values)  # 卡在边界上
try:
    one.curvefit("hour", daily, p0={"mean": 0, "amp": 5, "peak": 14}, kwargs={"maxfev": 2})
except RuntimeError as err:
    print("RuntimeError:", err)
quiet = one.curvefit("hour", daily, p0={"mean": 0, "amp": 5, "peak": 14}, kwargs={"maxfev": 2},
                     errors="ignore")["curvefit_coefficients"]
print('errors="ignore":', quiet.values)
try:
    y.polyfit("day")  # 忘了写 deg
except TypeError as err:
    print("TypeError:", err)
