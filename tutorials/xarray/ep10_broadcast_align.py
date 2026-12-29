# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 10 集：按名字广播与自动对齐

两个数组做运算时，xarray 做两件事：按维度名广播（缺哪个方向就铺开），按标签对齐（默认只留两
边都有的标签）。还有怎样改变对齐的规则，以及小数坐标对不上的坑。数据是直接写出来的小气温表和
两家门店的销量。

在本文件夹里运行：
``uv run --with xarray python ep10_broadcast_align.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 小气温表和每个城市的修正值
import xarray as xr

da = xr.DataArray(
    [[-6, -4, 2, 0], [2, 4, 10, 8]],
    dims=("city", "hour"),
    coords={"city": ["Beijing", "Shanghai"], "hour": [0, 6, 12, 18]},
    name="temp",
)
fix = xr.DataArray([1, -2], dims="city", coords={"city": ["Beijing", "Shanghai"]})

# %% [2] 直接相减
print((da - fix).to_pandas())

# %% [3] NumPy：对不上就报错
try:
    da.values - fix.values
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [4] NumPy：自己补一个方向
print(da.values - fix.values[:, None])

# %% [5] 三维也是同一句话
temps = xr.DataArray(
    [
        [[-6.2, -7.5, 0.9, -2.8], [-6.3, -8.0, 1.5, -2.1], [-4.8, -6.1, 2.7, -0.9]],
        [[2.1, 1.4, 8.6, 5.2], [2.8, 2.0, 9.3, 5.9], [1.5, 0.9, 7.8, 4.6]],
    ],
    dims=("city", "day", "hour"),
    coords={"city": ["Beijing", "Shanghai"], "day": [1, 2, 3], "hour": [0, 6, 12, 18]},
)
print((temps - fix).sizes)
print((temps - fix).sel(city="Shanghai", day=1).values)

# %% [6] 名字完全不同：铺成一张表
x = xr.DataArray([1, 2, 3], dims="x")
y = xr.DataArray([10, 20], dims="y")
print((x + y).to_pandas())

# %% [7] 只铺开，不计算
xb, yb = xr.broadcast(x, y)
print(xb.values)
print(yb.values)

# %% [8] 相乘再求和
w = xr.DataArray([0.5, 0.25, 0.25], dims="x")
print(float((x * w).sum("x")))
print(float(xr.dot(x, w, dim="x")))

# %% [9] 两家门店的月销量，月份只有一部分重叠
a = xr.DataArray([50, 60, 70, 80], dims="month", coords={"month": [1, 2, 3, 4]})
b = xr.DataArray([40, 45, 55, 65], dims="month", coords={"month": [3, 4, 5, 6]})

# %% [10] 默认只留两边都有的月份
print((a - b).to_series())

# %% [11] 顺序不同，也能对上
s1 = xr.DataArray([10, 20, 30], dims="city", coords={"city": ["Beijing", "Shanghai", "Harbin"]})
s2 = xr.DataArray([3, 1, 2], dims="city", coords={"city": ["Harbin", "Beijing", "Shanghai"]})
print((s1 - s2).to_series())
print(s1.values - s2.values)

# %% [12] 广播和对齐一起发生
sale = xr.DataArray(
    [[5, 6, 7], [8, 9, 10]],
    dims=("shop", "month"),
    coords={"shop": ["a", "b"], "month": [1, 2, 3]},
)
price = xr.DataArray([2, 3, 4], dims="month", coords={"month": [2, 3, 4]})
print((sale * price).to_pandas())

# %% [13] 想保留全部月份
with xr.set_options(arithmetic_join="outer"):
    print((a - b).to_series())

# %% [14] 缺的当成 0 再算
a2, b2 = xr.align(a, b, join="outer", fill_value=0)
print(a2.values)
print(b2.values)
print((a2 + b2).to_series())

# %% [15] 对不上就报错
try:
    with xr.set_options(arithmetic_join="exact"):
        a - b
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [16] 没有标签的维度，只能比长度
try:
    xr.DataArray([1, 2, 3], dims="month") - xr.DataArray([1, 2], dims="month")
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [17] 常见坑：小数坐标差一点点
p = xr.DataArray([1, 2, 3], dims="lat", coords={"lat": [0.1, 0.2, 0.3]})
q = xr.DataArray([10, 20, 30], dims="lat", coords={"lat": [0.1, 0.1 + 0.1, 0.1 + 0.1 + 0.1]})
print(q.lat.values[2])
print((p + q).values)

# %% [18] 先把坐标舍入到一致
q2 = q.assign_coords(lat=q.lat.round(6))
print((p + q2).values)

# %% [19] 常见坑：标签写法不统一，结果变空
c1 = xr.DataArray([1, 2], dims="city", coords={"city": ["Beijing", "Shanghai"]})
c2 = xr.DataArray([1, 2], dims="city", coords={"city": ["beijing", "shanghai"]})
print((c1 + c2).sizes)

# %% [20] 练一练
print((a + b).month.values)
print((da - da.mean("city")).to_pandas())
