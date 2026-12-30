# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 27 集：实战三：抛体运动的参数扫描

实战三：抛体运动的参数扫描。角度、初速度、时间各是一个带名字的坐标，写一个公式就算完所有组合，
再找射程最远的角度、画图、存盘，并看看组合太多时怎么办。

在本文件夹里运行：
``uv run --with xarray --with netcdf4 --with dask --with matplotlib
python ep27_projectile_sweep.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 3 个角度，2 种初速度
import matplotlib.pyplot as plt
import numpy as np
import xarray as xr

angle = xr.DataArray([30, 45, 60], dims="angle", coords={"angle": [30, 45, 60]})
speed = xr.DataArray([10, 20], dims="speed", coords={"speed": [10, 20]})

# %% [2] 角度换成弧度
theta = np.deg2rad(angle)
print(theta.round(3).values)

# %% [3] 射程公式：一行算完 6 种组合
g = 9.81
R = speed**2 * np.sin(2 * theta) / g
print(R.round(1).to_pandas())

# %% [4] 手算核对一格
print(round(20**2 * np.sin(np.pi / 2) / 9.81, 1))

# %% [5] 只用 NumPy 要怎么写
v = np.array([10, 20])
a = np.deg2rad(np.array([30, 45, 60]))
print((v[:, None] ** 2 * np.sin(2 * a[None, :]) / 9.81).round(1))

# %% [6] 再多一个参数：重力
gp = xr.DataArray([9.81, 1.62], dims="planet", coords={"planet": ["earth", "moon"]})
Rp = speed**2 * np.sin(2 * theta) / gp
print(Rp.sizes)
print(Rp.sel(speed=20, angle=45).round(1).to_series())


# %% [7] 做坐标的小函数
def param(name, values, units):
    """
    做一个一维的参数坐标。

    Parameters
    ----------
    name : str
        维度的名字，也是坐标的名字。
    values : array_like
        参数的取值。
    units : str
        单位。

    Returns
    -------
    xarray.DataArray
        带名字、坐标和单位的一维数组。
    """
    values = np.asarray(values)
    coord = xr.DataArray(values, dims=name, attrs={"units": units})
    return xr.DataArray(values, dims=name, coords={name: coord}, attrs={"units": units})

# %% [8] 正式的参数：17 个角度，5 种速度，63 个时刻
angle = param("angle", np.arange(5, 90, 5), "deg")
speed = param("speed", np.arange(10, 31, 5), "m/s")
t = param("t", np.arange(63) * 0.1, "s")
print(angle.values)
print(speed.values, t.size, angle.size * speed.size * t.size)

# %% [9] 所有轨迹
theta = np.deg2rad(angle)
x = speed * np.cos(theta) * t
y = speed * np.sin(theta) * t - 0.5 * g * t**2
traj = xr.Dataset({"x": x, "y": y}).where(y >= 0)
traj.x.attrs = {"long_name": "distance", "units": "m"}
traj.y.attrs = {"long_name": "height", "units": "m"}
print(traj.sizes)

# %% [10] 取出一条轨迹
one = traj.sel(speed=20, angle=45)
print(one.sel(t=1).x.round(2).values, one.sel(t=1).y.round(2).values)

# %% [11] 1.23 秒不在格子上
try:
    one.sel(t=1.23)
except KeyError as e:
    print(f"{type(e).__name__}: {e}")

# %% [12] 找最近的一个时刻
p = one.sel(t=1.23, method="nearest")
print(float(p.t.round(2)), float(p.y.round(2)))

# %% [13] 画三个角度
for a in [30, 45, 60]:
    p = traj.sel(speed=20, angle=a)
    plt.plot(p.x, p.y, label=f"{a} deg")
plt.xlabel("distance (m)")
plt.ylabel("height (m)")
plt.legend()
plt.show()

# %% [14] 哪个角度最远，哪个最高
R = speed**2 * np.sin(2 * theta) / g
H = (speed * np.sin(theta)) ** 2 / (2 * g)
print(R.idxmax("angle").to_series())
print(R.max("angle").round(1).values)
print(H.idxmax("angle").values)

# %% [15] 射程图
R.attrs = {"long_name": "range", "units": "m"}
R.plot(x="angle", y="speed")
plt.show()

# %% [16] 一次看九张
traj.y.sel(angle=[30, 45, 60], speed=[10, 20, 30]).plot.line(
    x="t", row="speed", col="angle", figsize=(9, 6)
)
plt.show()

# %% [17] 不用公式，从轨迹里量
far = traj.x.max("t")
print(float(abs(far - R).max().round(2)))
print(far.idxmax("angle").values)

# %% [18] 时间切细一点再量
tf = param("t", np.arange(6200) * 0.001, "s")
xf = speed * np.cos(theta) * tf
yf = speed * np.sin(theta) * tf - 0.5 * g * tf**2
far2 = xf.where(yf >= 0).max("t")
print(float(abs(far2 - R).max().round(2)))
print(far2.idxmax("angle").values)

# %% [19] 存盘
out = traj.assign(R=R, H=H)
out.attrs = {"title": "projectile motion without air drag", "g": g}
out.to_netcdf("projectile.nc")
with xr.open_dataset("projectile.nc") as f:
    print(list(f.data_vars), f.attrs["g"])

# %% [20] 组合太多，先算一算要多少内存
n = 181 * 41 * 6200
print(n, "个数，", round(n * 8 / 1e6), "MB")

# %% [21] 用 dask 一块一块地算
angle2 = param("angle", np.linspace(0, 90, 181), "deg")
speed2 = param("speed", np.linspace(10, 30, 41), "m/s")
yd = speed2 * np.sin(np.deg2rad(angle2)) * tf.chunk(t=1000) - 0.5 * g * tf**2
top = yd.max("t").compute()
print(top.sizes, float(top.max().round(2)))
print(round(30**2 / (2 * g), 2))

# %% [22] 坑：忘了换成弧度
wrong = speed**2 * np.sin(2 * angle) / g
print(wrong.idxmax("angle").values)

# %% [23] 坑：两个参数起了同一个名字
v = param("angle", [10, 15, 20, 25, 30], "m/s")
print((v**2 * np.sin(2 * theta) / g).sizes)

# %% [24] 坑：参数没有名字
try:
    np.arange(10, 31, 5) ** 2 * np.sin(np.arange(5, 90, 5))
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [25] 坑：没有去掉落地以后的点
print(float(x.max("t").sel(speed=20, angle=45).round(1)), float(R.sel(speed=20, angle=45).round(1)))

# %% [26] 练一练
T = 2 * speed * np.sin(theta) / g
print(T.sel(speed=20, angle=[30, 45, 85]).round(2).values)

# %% [27] 从轨迹里数出飞行时间
fly = traj.y.notnull().sum("t") * 0.1
print(fly.sel(speed=20, angle=[30, 45, 85]).round(2).values)
