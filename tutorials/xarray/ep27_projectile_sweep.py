# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 27 集：实战三——抛体运动的参数扫描

不计空气阻力，抛射角 angle、初速度 speed、时间 t 三个参数都做成带名字的坐标，
一个公式按名字广播，就算出了整个参数空间：
    轨迹          x = v·cosθ·t，  y = v·sinθ·t − g·t²/2      维度 (angle, speed, t)
    射程、最高点  R = v²·sin2θ / g，  H = (v·sinθ)² / (2g)    维度 (angle, speed)
    最远的角度    R.idxmax("angle")                          不计阻力时是 45°
    浏览          sel(...) 和 .plot(col=..., row=...)
    存盘          to_netcdf / open_dataset
参数一多，组合数增长很快，要先算一下内存，必要时用 Dask 分块。

运行（在本文件所在的文件夹里；出图需要 matplotlib，存盘需要 netCDF4，分块需要 dask）：
    uv run --with xarray --with matplotlib --with netCDF4 --with dask \
        python ep27_projectile_sweep.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用公式算出来的模拟数据。
"""

# %% 0. 准备
import shutil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 不弹窗口，直接存成图片
import matplotlib.pyplot as plt
import numpy as np
import xarray as xr
from matplotlib import font_manager

OUT = Path("ep27_files")  # 本集写出的文件都放在这个文件夹里
shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir()
G = 9.81  # 重力加速度，m/s²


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


def use_chinese_font():
    """
    在本机已经装好的字体里，挑一个能显示中文的，设为 matplotlib 的默认字体。

    Parameters
    ----------
    None

    Returns
    -------
    str or None
        选中的字体名；一个都没找到时返回 None（中文会显示成方框）。
    """
    candidates = [
        "Noto Sans CJK SC",
        "Microsoft YaHei",
        "SimHei",
        "PingFang SC",
        "Heiti SC",
        "Source Han Sans SC",
        "WenQuanYi Micro Hei",
    ]
    installed = {f.name for f in font_manager.fontManager.ttflist}
    for name in candidates:
        if name in installed:
            plt.rcParams["font.sans-serif"] = [name] + plt.rcParams["font.sans-serif"]
            plt.rcParams["axes.unicode_minus"] = False
            return name
    return None


def exam_table(long, exam):
    """
    从成绩长表里取出一次考试，变成“学生 × 科目”的 DataArray（模拟每次考试发下来的一张表）。

    Parameters
    ----------
    long : pandas.DataFrame
        make_scores_long() 返回的长表。
    exam : int
        第几次考试，1 到 3。

    Returns
    -------
    xarray.DataArray
        维度 (student, subject)，缺考的位置是 NaN。
    """
    rows = long[long["exam"] == exam]  # 只留这次考试的行
    table = rows.pivot(index="student", columns="subject", values="score")
    return xr.DataArray(table, dims=("student", "subject"), name="score")


def param(name, values, units):
    """
    把一组参数值做成一维 DataArray：维度名和坐标名都是 name，值就是坐标本身。

    Parameters
    ----------
    name : str
        参数名，同时用作维度名，例如 "angle"。
    values : array_like
        参数的取值。
    units : str
        单位，写进 attrs。

    Returns
    -------
    xarray.DataArray
        一维 DataArray，维度 (name,)，坐标 name 等于 values。
    """
    coord = xr.Variable(name, values, attrs={"units": units})  # 坐标也带上单位，画图时轴标签会用到
    return xr.DataArray(values, dims=name, coords={name: coord}, name=name, attrs={"units": units})


use_chinese_font()

# %% 1. 小例子：3 个角度 × 2 个初速度
section("1. 小例子")
angle = param("angle", [30, 45, 60], "degree")
speed = param("speed", [10, 20], "m/s")
theta = np.deg2rad(angle)  # 角度换成弧度，np 的三角函数要用弧度
R_small = speed**2 * np.sin(2 * theta) / G  # 维度不同，按名字自动广播；维度顺序跟着出现的先后
print("R_small 的维度：", R_small.dims, " 形状：", R_small.shape)
print(R_small.round(2).to_pandas())
print("30° 和 60° 射程相同：", bool(np.allclose(R_small.sel(angle=30), R_small.sel(angle=60))))

# 对照：纯 NumPy 要自己加新轴，还要记住哪一轴是角度
a = np.deg2rad(np.array([30, 45, 60]))
v = np.array([10, 20])
R_np = v[None, :] ** 2 * np.sin(2 * a[:, None]) / G
print("NumPy 结果一样：", bool(np.allclose(R_np, R_small.transpose("angle", "speed").values)))

# 变体：多一个参数“星球”，只是多一个坐标，公式不用改
g = xr.DataArray([9.81, 1.62], dims="planet", coords={"planet": ["地球", "月球"]}, name="g")
R_planet = speed**2 * np.sin(2 * theta) / g
print("加上星球以后的维度：", R_planet.dims, " 形状：", R_planet.shape)
ratio = R_planet.sel(planet="月球") / R_planet.sel(planet="地球")
print("月球射程是地球的几倍：", float(ratio.max().round(2)))

# %% 2. 整个参数空间：角度 × 初速度 × 时间
section("2. 整个参数空间")
angle = param("angle", np.arange(5, 90, 5), "degree")  # 5° 到 85°，17 个
speed = param("speed", np.arange(10, 35, 5), "m/s")  # 10 到 30 m/s，5 个
t = param("t", np.round(np.arange(0, 6.25, 0.05), 2), "s")  # 0 到 6.2 秒，125 个
theta = np.deg2rad(angle)
x = speed * np.cos(theta) * t
y = speed * np.sin(theta) * t - 0.5 * G * t**2
print("x 的维度：", x.dims, " 形状：", x.shape)
traj = xr.Dataset({"x": x, "y": y})
traj = traj.where(traj["y"] >= 0)  # 落地以后的点不要，变成 NaN
traj["x"].attrs = {"units": "m", "long_name": "水平距离"}
traj["y"].attrs = {"units": "m", "long_name": "高度"}
traj.attrs = {"title": "抛体运动参数扫描（不计空气阻力）", "g": G}
print("每个变量多少个数：", traj["x"].size, " 内存约", traj.nbytes // 1024, "KB")
print(traj)
one = traj.sel(speed=20, angle=45)  # 取出一条轨迹：只剩 t 一个维度
print("一条轨迹的维度：", one["x"].dims)
print(
    "t=1 秒时：x =",
    float(one["x"].sel(t=1.0).round(2)),
    "m，y =",
    float(one["y"].sel(t=1.0).round(2)),
    "m",
)
try:
    one.sel(t=1.23)  # 1.23 秒不在时间网格上
except KeyError as err:
    print("直接 sel(t=1.23)：KeyError:", str(err)[:60], "...")
near = one.sel(t=1.23, method="nearest")  # 1.23 秒不在网格上，取最近的 1.25 秒
print("method='nearest' 取到的时刻：", float(near["t"]), " y =", float(near["y"].round(2)), "m")

# %% 3. 射程和最高点
section("3. 射程和最高点")
R = (speed**2 * np.sin(2 * theta) / G).rename("range")
H = ((speed * np.sin(theta)) ** 2 / (2 * G)).rename("height")
R.attrs = {"units": "m", "long_name": "射程"}
H.attrs = {"units": "m", "long_name": "最高点"}
print("R 的维度：", R.dims, " 形状：", R.shape)
print("初速度 20 m/s 时的射程（m）：")
print(R.sel(speed=20).round(1).to_pandas().to_dict())
# 从轨迹里直接量：落地前最后一个点的 x、y 的最大值
R_num = traj["x"].max("t")
H_num = traj["y"].max("t")
print("从轨迹量出来的射程，和公式最多差多少米：", float(abs(R_num - R).max().round(2)))
print("从轨迹量出来的最高点，和公式最多差多少米：", float(abs(H_num - H).max().round(3)))
# 变体：飞行时间。公式 T = 2·v·sinθ / g；从轨迹数：还在空中的点数 × 时间步
T = 2 * speed * np.sin(theta) / G
T_num = traj["y"].notnull().sum("t") * 0.05
print(
    "speed=20、45° 的飞行时间：公式",
    float(T.sel(speed=20, angle=45).round(3)),
    "s，数点",
    float(T_num.sel(speed=20, angle=45).round(3)),
    "s",
)

# %% 4. 射程最远的角度
section("4. idxmax")
best = R.idxmax("angle")
print("每个初速度射程最远的角度：", best.to_pandas().to_dict())
print("最高点最高的角度：", H.idxmax("angle").to_pandas().to_dict())
print("speed=30 时 45° 的射程：", float(R.sel(angle=45, speed=30).round(1)), "m")
best_num = R_num.idxmax("angle")
print("用轨迹量出来的射程找最远角度：", best_num.to_pandas().to_dict())

# %% 5. 浏览参数空间：sel 和 plot
section("5. sel 和 plot")
three = traj.sel(speed=20, angle=[30, 45, 60])
fig, ax = plt.subplots(figsize=(7, 3.5))
for ang in three["angle"].values:
    one = three.sel(angle=ang)
    ax.plot(one["x"], one["y"], label=f"{ang}°")
ax.set_xlabel("水平距离 (m)")
ax.set_ylabel("高度 (m)")
ax.set_title("初速度 20 m/s")
ax.legend()
fig.tight_layout()
fig.savefig(OUT / "three_angles.png", dpi=150)
plt.close(fig)

fig, ax = plt.subplots(figsize=(6, 4))
R.plot(x="angle", y="speed", ax=ax)  # 二维 DataArray 默认画成颜色图
fig.tight_layout()
fig.savefig(OUT / "range_map.png", dpi=150)
plt.close(fig)

grid = traj["y"].sel(angle=[15, 45, 75], speed=[10, 20, 30])
fg = grid.plot(x="t", col="angle", row="speed", figsize=(9, 6))
fg.fig.savefig(OUT / "height_grid.png", dpi=120)
plt.close(fg.fig)
print("画了三张图：three_angles.png、range_map.png、height_grid.png")
print("小图网格的形状（行 × 列）：", fg.axs.shape)

# %% 6. 存盘、读回
section("6. 存盘")
result = traj.assign(range=R, height=H)
result.to_netcdf(OUT / "projectile.nc")
back = xr.open_dataset(OUT / "projectile.nc")
print("读回来的变量：", list(back.data_vars))
print("射程的单位：", back["range"].attrs["units"], " 标题：", back.attrs["title"])
print("文件大小：", (OUT / "projectile.nc").stat().st_size // 1024, "KB")
print("读回来和原来一样：", bool(back["range"].equals(R)))
back.close()

# %% 7. 组合数增长很快：先算内存，必要时用 Dask
section("7. 内存")
fine_angle = param("angle", np.arange(0, 90.5, 0.5), "degree")  # 181 个
fine_speed = param("speed", np.arange(10, 30.1, 0.5), "m/s")  # 41 个
fine_t = param("t", np.round(np.arange(0, 6.2, 0.001), 3), "s")  # 6200 个
n = fine_angle.size * fine_speed.size * fine_t.size
print("细网格的组合数：", n, " 一个 float64 变量约", round(n * 8 / 1e6), "MB")
lazy_t = fine_t.chunk(t=1000)  # 只把 t 分块，其他照旧
lazy_y = fine_speed * np.sin(np.deg2rad(fine_angle)) * lazy_t - 0.5 * G * lazy_t**2
print("lazy_y 报告的大小：", round(lazy_y.nbytes / 1e6), "MB（还没真正算，也没占这么多内存）")
print(
    "lazy_y 是 dask 数组：",
    type(lazy_y.data).__name__,
    " 分块：",
    lazy_y.chunksizes["t"][:3],
    "...",
)
H_fine = lazy_y.max("t").compute()  # 只把最后的二维结果算出来
print("H_fine 的形状：", H_fine.shape, " 最大值", float(H_fine.max().round(2)), "m")
print("公式 30²/(2g) =", round(30**2 / (2 * G), 2), "m")

# %% 8. 常见坑
section("8. 常见坑")
# 坑 1：角度直接放进 np.sin，没换成弧度
R_deg = speed**2 * np.sin(2 * angle) / G
print("坑 1 没换弧度：最远角度", R_deg.idxmax("angle").to_pandas().to_dict())
# 坑 2：参数用普通 NumPy 数组，没有维度名，形状对不上就报错
try:
    np.arange(5, 90, 5) * np.arange(10, 35, 5)
except ValueError as err:
    print("坑 2：ValueError:", err)
# 坑 3：维度名写错，速度也叫 angle，坐标按值对齐，悄悄只剩重叠的几个
bad_speed = xr.DataArray(np.arange(10, 35, 5), dims="angle", coords={"angle": np.arange(10, 35, 5)})
bad = bad_speed**2 * np.sin(2 * np.deg2rad(angle)) / G
print("坑 3 维度名写错：", bad.dims, bad.shape, " 剩下的角度：", bad["angle"].values.tolist())
# 坑 4：落地以后的点没去掉，射程量大了
x_all = speed * np.cos(theta) * t  # 没有 where
print(
    "坑 4 不去掉落地后的点：speed=20、45° 量出射程",
    float(x_all.sel(speed=20, angle=45).max().round(1)),
    "m，正确是",
    float(R.sel(speed=20, angle=45).round(1)),
    "m",
)
