# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 16 集：拟合：polyfit 与 curvefit

拟合：用一条直线或一条曲线去贴近数据。polyfit 拟合多项式，curvefit 拟合自己写的函数。只说沿
哪个维度拟合，其余维度自动一组一组地拟合。

在本文件夹里运行：
``uv run --with xarray --with scipy --with matplotlib python ep16_fitting.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 5 天的气温，差不多每天升 2 度
import matplotlib.pyplot as plt
import numpy as np
import xarray as xr

y = xr.DataArray([2.1, 3.9, 6.2, 7.8, 10.1], dims="day", coords={"day": [1, 2, 3, 4, 5]})

# %% [2] polyfit：拟合一条直线
fit = y.polyfit("day", deg=1)
print(fit)

# %% [3] 斜率和截距
slope = fit.polyfit_coefficients.sel(degree=1)
start = fit.polyfit_coefficients.sel(degree=0)
print(round(float(slope), 3), round(float(start), 3))

# %% [4] 用系数算回直线上的值
line = xr.polyval(y.day, fit.polyfit_coefficients)
print(line.round(3).values)
print((y - line).round(3).values)

# %% [5] 画出来看
plt.plot(y.day, y, "o", label="data")
plt.plot(line.day, line, label="fit")
plt.xlabel("day")
plt.ylabel("temperature (degC)")
plt.legend()
plt.show()

# %% [6] 差多少：残差平方和
full = y.polyfit("day", deg=1, full=True)
print(round(float(full.polyfit_residuals), 3))
print(round(float(((y - line) ** 2).sum()), 3))

# %% [7] 换成二次曲线
print(y.polyfit("day", deg=2).polyfit_coefficients.round(3).values)

# %% [8] 中间突然跳了一下
days = {"day": [1, 2, 3, 4, 5, 6, 7, 8]}
jump = xr.DataArray([2.0, 2.1, 1.9, 2.0, 8.0, 8.1, 7.9, 8.0], dims="day", coords=days)
bad = jump.polyfit("day", deg=1, full=True)
print(round(float(bad.polyfit_coefficients.sel(degree=1)), 2))
print(round(float(bad.polyfit_residuals), 1))

# %% [9] 画出来看
plt.plot(jump.day, jump, "o", label="data")
plt.plot(jump.day, xr.polyval(jump.day, bad.polyfit_coefficients), label="fit")
plt.xlabel("day")
plt.ylabel("temperature (degC)")
plt.legend()
plt.show()

# %% [10] 两个城市一起拟合
two = xr.DataArray(
    [[2.1, 3.9, 6.2, 7.8, 10.1], [9.0, 8.1, 6.9, 6.0, 5.0]],
    dims=("city", "day"),
    coords={"city": ["A", "B"], "day": [1, 2, 3, 4, 5]},
)
coef = two.polyfit("day", deg=1).polyfit_coefficients
print(coef.dims, coef.shape)
print(coef.sel(degree=1).round(2).to_series())


# %% [11] 自己写一个模型函数
def daily(hour, mean, amp, peak):
    """
    一天里气温随时间的变化。

    Parameters
    ----------
    hour : xarray.DataArray or numpy.ndarray
        几点钟，自变量。
    mean : float
        日平均气温。
    amp : float
        振幅，最高气温比日平均高多少。
    peak : float
        最热的时刻。

    Returns
    -------
    xarray.DataArray or numpy.ndarray
        每个时刻的气温。
    """
    return mean + amp * np.cos(2 * np.pi * (hour - peak) / 24)

# %% [12] 造 2 个城市、3 天的逐小时气温
hour = xr.DataArray(np.arange(24), dims="hour", coords={"hour": np.arange(24)})
true_mean = xr.DataArray(
    [[2.0, 3.0, 4.0], [10.0, 11.0, 12.0]],
    dims=("city", "day"),
    coords={"city": ["Beijing", "Shanghai"], "day": [1, 2, 3]},
)
true_amp = xr.DataArray([5.0, 3.0], dims="city", coords={"city": ["Beijing", "Shanghai"]})
rng = np.random.default_rng(0)
noise = xr.DataArray(rng.normal(0, 0.5, (2, 3, 24)), dims=("city", "day", "hour"))
temp = daily(hour, true_mean, true_amp, 15) + noise
print(temp.sizes)

# %% [13] 先拟合一天
one = temp.sel(city="Beijing", day=1)
res = one.curvefit("hour", daily, p0={"mean": 0, "amp": 4, "peak": 14})
print(res.curvefit_coefficients.round(2).to_series())

# %% [14] 画出数据和曲线
p = res.curvefit_coefficients
curve = daily(hour, p.sel(param="mean"), p.sel(param="amp"), p.sel(param="peak"))
plt.plot(one.hour, one, "o", label="data")
plt.plot(curve.hour, curve, label="fit")
plt.xlabel("hour")
plt.ylabel("temperature (degC)")
plt.legend()
plt.show()

# %% [15] 每个城市、每一天一起拟合
every = temp.curvefit("hour", daily, p0={"mean": 0, "amp": 4, "peak": 14})
par = every.curvefit_coefficients
print(par.dims, par.shape)
print(par.sel(param="mean").round(2).to_pandas())
print(par.sel(param="amp").round(2).to_pandas())

# %% [16] 每一组贴得好不好
back = daily(hour, par.sel(param="mean"), par.sel(param="amp"), par.sel(param="peak"))
rmse = ((temp - back) ** 2).mean("hour") ** 0.5
print(rmse.round(2).to_pandas())

# %% [17] 把误差大的挑出来
large = rmse > 0.45
print(large.sum("day").to_series())
print(rmse.where(large, drop=True).round(2).to_pandas())

# %% [18] 参数有多准
var = [res.curvefit_covariance.sel(cov_i=k, cov_j=k) for k in ["mean", "amp", "peak"]]
print([round(float(v) ** 0.5, 2) for v in var])

# %% [19] 常见坑：不给初值
print(one.curvefit("hour", daily).curvefit_coefficients.round(2).values)

# %% [20] 用 bounds 限定范围
ok = one.curvefit("hour", daily, p0={"mean": 0, "amp": 4, "peak": 14}, bounds={"amp": (0, 20)})
print(ok.curvefit_coefficients.round(2).values)

# %% [21] 猜得太离谱，bounds 也救不了
far = {"mean": 0, "amp": 4, "peak": 2}
limit = {"amp": (0, 20), "peak": (0, 24)}
print(one.curvefit("hour", daily, p0=far, bounds=limit).curvefit_coefficients.round(2).values)

# %% [22] 有一组没成功，整个就停下
try:
    start0 = {"mean": 0, "amp": 4, "peak": 14}
    temp.curvefit("hour", daily, p0=start0, kwargs={"maxfev": 15})
except RuntimeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [23] 失败的给 NaN，其他照常
some = temp.curvefit("hour", daily, p0=start0, kwargs={"maxfev": 15}, errors="ignore")
got = some.curvefit_coefficients.sel(param="mean")
print(got.round(2).to_pandas())

# %% [24] polyfit 忘了写次数
try:
    y.polyfit("day")
except TypeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [25] 练一练
print(round(float(xr.polyval(xr.DataArray(6), fit.polyfit_coefficients)), 2))
print(par.sel(param="peak").mean("day").round(1).to_series())
