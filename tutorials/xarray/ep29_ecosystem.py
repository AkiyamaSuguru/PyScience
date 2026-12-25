# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 29 集：回望设计哲学（下）——xarray 在科学 Python 生态中的位置

xarray 只做一件事：给多维数组加上名字、坐标和属性。计算交给下面一层：
    NumPy       真正存数、真正计算的数组（.data）
    pandas      坐标背后的索引（.indexes）
    Dask        换一种数组，同一段代码就能分块、惰性计算
    pint        换一种数组，数据就带上物理单位
    SciPy       插值等算法（interp）
    matplotlib  画图（.plot）
    NamedArray  只有“名字”、没有坐标的轻量一层

运行（在本文件所在的文件夹里；分块需要 dask，单位需要 pint-xarray）：
    uv run --with xarray --with dask --with pint-xarray --with scipy python ep29_ecosystem.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import warnings

import numpy as np
import pint_xarray  # noqa: F401  导入后才有 .pint 访问器
import xarray as xr
from pyscience_xr_data import make_temps
from xarray.namedarray.core import NamedArray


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


def summarize(da):
    """
    同一段分析代码：先对小时求平均，再找每个城市最热的一天的日平均气温。

    Parameters
    ----------
    da : xarray.DataArray
        维度包含 city、day、hour 的气温。

    Returns
    -------
    xarray.DataArray
        维度 (city,)，每个城市日平均气温的最大值。
    """
    return da.mean("hour").max("day")


# %% 1. 一层叠一层：DataArray 里面装着什么
section("1. 一层叠一层")
small = xr.DataArray(
    np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]),
    dims=("city", "day"),
    coords={"city": ["Beijing", "Shanghai"], "day": [1, 2, 3]},
    attrs={"units": "°C"},
)
print("small.data 的类型：", type(small.data).__name__)  # 真正的数在 NumPy 数组里
print(
    "small.indexes['city'] 的类型：", type(small.indexes["city"]).__name__
)  # 坐标背后是 pandas 索引
print("small.variable 的类型：", type(small.variable).__name__)  # 维度名 + 数据 + attrs，没有坐标
print("small.attrs：", small.attrs)
# 随时可以回到下面那一层，也可以再包回来
arr = small.to_numpy()  # 回到 NumPy
df = small.to_pandas()  # 回到 pandas（二维时得到 DataFrame）
back = xr.DataArray(arr, dims=small.dims, coords=small.coords, attrs=small.attrs)  # 再包回去
print(
    "to_numpy：",
    type(arr).__name__,
    "  to_pandas：",
    type(df).__name__,
    "  包回去以后相等：",
    bool(back.identical(small)),
)

# %% 2. NamedArray：只有名字的那一层
section("2. NamedArray")
na = NamedArray(("city", "day"), np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]))
print("na.dims：", na.dims, " na.sum(dim='day')：", na.sum(dim="day").data.tolist())
print("NamedArray 有 sel 吗：", hasattr(na, "sel"), " 有 coords 吗：", hasattr(na, "coords"))

# %% 3. 同一段代码，换一种数组：NumPy 和 Dask
section("3. NumPy 和 Dask")
temps = make_temps()  # 4 个城市 1 月的逐小时气温
lazy = temps.chunk(day=8)  # 只换底层数组，名字、坐标、attrs 都不变
print("temps.data：", type(temps.data).__name__, "   lazy.data：", type(lazy.data).__name__)
r_np = summarize(temps)
r_dask = summarize(lazy)
print("Dask 版现在还没算：", type(r_dask.data).__name__)
r_dask = r_dask.compute()
print("逐位完全相等吗：", bool(r_np.equals(r_dask)))  # 分块后加法顺序不同，最后几位会有差别
print(
    "最大差：", float(abs(r_np - r_dask).max()), " np.allclose：", bool(np.allclose(r_np, r_dask))
)
print(r_np.round(1).to_pandas().to_dict())

# %% 4. 再换一种：带单位的 pint 数组
section("4. pint")
q = temps.pint.quantify()  # 读 attrs 里的 units，把数据变成带单位的数组
print("q.data 的类型：", type(q.data).__name__, "  单位：", q.pint.units)
r_q = summarize(q)  # 同一段代码
print("结果的单位：", r_q.pint.units)
print("换成华氏度：", r_q.pint.to("degF").pint.dequantify().round(1).to_pandas().to_dict())

# %% 5. 数组 API 标准
section("5. 数组 API 标准")
print("NumPy 数组有 __array_namespace__：", hasattr(np.ones(3), "__array_namespace__"))
print("Dask 数组有 __array_namespace__：", hasattr(lazy.data, "__array_namespace__"))

# %% 6. 常见坑
section("6. 常见坑")
try:
    q + 1  # 带单位的数组加一个没有单位的数
except Exception as err:
    print("坑 1：", type(err).__name__, ":", err)
print("改成先 dequantify 再加：", float((q.pint.dequantify() + 1).isel(city=0, day=0, hour=0)))
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    raw = q.values  # 取出普通数组，单位被扔掉
print(
    "坑 2：q.values 是",
    type(raw).__name__,
    "，警告：",
    caught[0].category.__name__ if caught else "无",
)
try:
    na.sel(city="Beijing")
except AttributeError as err:
    print("坑 3：AttributeError:", err)

# %% 7. 分工：谁负责什么
section("7. 分工")
fine = temps.sel(city="Beijing", day=1).interp(hour=np.arange(0, 23.5, 0.5))  # 插值用的是 SciPy
print("插值以后的点数：", fine.sizes["hour"], "（interp 内部调用 SciPy）")
roles = {
    "NumPy": "存数、计算",
    "pandas": "索引、表格",
    "Dask": "分块、并行、惰性",
    "SciPy": "插值、拟合等算法",
    "matplotlib": "画图",
    "xarray": "名字、坐标、属性，把它们串起来",
}
for k, v in roles.items():
    print(f"{k:>10}：{v}")
