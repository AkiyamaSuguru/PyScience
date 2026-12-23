# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 1 集：裸数组的烦恼 —— 为什么需要 xarray

每一部分都先用一个能整个看清的小数组（2 × 3 × 4，数值就是 0 到 23）演示，
再把同样的代码用在虚拟拉曼面扫描（30 × 20 × 800）上。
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
from pyscience_xr_data import make_raman_map, make_raman_numpy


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
small = np.arange(24).reshape(2, 3, 4)
print(small)
print("small.shape:", small.shape)  # 约定：轴 0 = x，轴 1 = y，轴 2 = 波数（只记在脑子里）

# .mean(axis=k)：沿第 k 号轴求平均，这个轴就消失了
print("small.mean(axis=1)  # 沿 y 平均（正确）")
print(small.mean(axis=1))
print("small.mean(axis=0)  # 手滑写成 0：其实是沿 x 平均")
print(small.mean(axis=0))

# 按波数取一张图：先把物理量换算成下标
wn_small = np.array([1000, 1200, 1400, 1600])
dist = np.abs(wn_small - 1400)  # 每个波数离 1400 有多远
k = int(np.argmin(dist))  # 最小值所在的下标
print("dist:", dist, " k:", k)
print("small[:, :, k]:")
print(small[:, :, k])  # 冒号 = 这一轴全要，k = 这一轴只要第 k 个

# 换一个软件导出，轴顺序变成 (y, x, 波数)
# .transpose(1, 0, 2)：新的第 0、1、2 号轴分别是原来的第 1、0、2 号轴
small_yx = small.transpose(1, 0, 2)
print("small_yx.shape:", small_yx.shape)
again = small_yx.mean(axis=1)  # 同一行代码，现在却是沿 x 平均
# np.allclose(a, b)：两个数组每个元素都（几乎）相等时返回 True
print("np.allclose(again, small.mean(axis=0)):", np.allclose(again, small.mean(axis=0)))

# %% 2. NumPy：虚拟拉曼面扫描
section("2. NumPy · 拉曼面扫描")
data, x, y, wn = make_raman_numpy()
print("data.shape:", data.shape)  # (30, 20, 800)：三个数字，没有名字
print("x:", x[:3], "...", "y:", y[:3], "...", "wn:", wn[:3], "...")  # 坐标只能另外存

col_mean = data.mean(axis=1)  # 正确：沿 y 平均
col_typo = data.mean(axis=0)  # 手滑写成 0
print("axis=1 ->", col_mean.shape, "   axis=0 ->", col_typo.shape)  # 两个都不报错

k = int(np.argmin(np.abs(wn - 1580)))
g_map = data[:, :, k]
print("k =", k, " wn[k] =", wn[k], " g_map.shape:", g_map.shape)

data_yx = data.transpose(1, 0, 2)
col_mean_again = data_yx.mean(axis=1)
print("data_yx.shape:", data_yx.shape, "  axis=1 ->", col_mean_again.shape)
print("和“写错的”结果相同吗？", np.allclose(col_mean_again, col_typo))

# %% 3. pandas：小数组的长表
section("3. pandas · 小数组")
x_s = np.array([0, 1])
y_s = np.array([0, 1, 2])
# np.meshgrid(..., indexing="ij")：给数组里的每个数配上它的 x、y、波数坐标，
# 得到三个和 small 形状相同的坐标数组
X, Y, W = np.meshgrid(x_s, y_s, wn_small, indexing="ij")
print("X.shape:", X.shape)
# .ravel()：把三维数组按顺序摊平成一维；pd.DataFrame：每个一维数组成为一列
df_s = pd.DataFrame(
    {"x": X.ravel(), "y": Y.ravel(), "wavenumber": W.ravel(), "intensity": small.ravel()}
)
print("df_s.shape:", df_s.shape)
print(df_s.head(6))

# groupby：把 x 和 wavenumber 都相同的行分成一组（每组 3 行，对应 3 个 y）
# ["intensity"].mean()：每组的强度求平均
grouped = df_s.groupby(["x", "wavenumber"])["intensity"].mean()
print("分组平均（两层索引）：")
print(grouped.head(4))
# .unstack("wavenumber")：把 wavenumber 这一层索引“立起来”变成列
print(grouped.unstack("wavenumber"))

# %% 4. pandas：拉曼面扫描的长表
section("4. pandas · 拉曼面扫描")
X, Y, W = np.meshgrid(x, y, wn, indexing="ij")
df = pd.DataFrame(
    {"x": X.ravel(), "y": Y.ravel(), "wavenumber": W.ravel(), "intensity": data.ravel()}
)
print("df.shape:", df.shape)
col_mean_pd = df.groupby(["x", "wavenumber"])["intensity"].mean().unstack("wavenumber")
print("col_mean_pd.shape:", col_mean_pd.shape)
print("和 NumPy 正确结果一致吗？", np.allclose(col_mean_pd.to_numpy(), col_mean))

# memory_usage(deep=True).sum()：整个表占用的字节数
df_mb = df.memory_usage(deep=True).sum() / 1e6
print(f"ndarray: {data.nbytes / 1e6:.2f} MB   长表: {df_mb:.2f} MB")

# 回到三维：sort_values 排序 → 取强度列 → to_numpy 得到数组 → reshape 成三维
back = df.sort_values(["x", "y", "wavenumber"])["intensity"].to_numpy().reshape(30, 20, 800)
print("排序 + reshape 回到三维：", back.shape, np.array_equal(back, data))

# pivot_table：行用 (x, y) 组合，列用波数，把三维压扁成二维的宽表
wide = df.pivot_table(index=["x", "y"], columns="wavenumber", values="intensity")
print("宽表 shape:", wide.shape)

# %% 5. xarray：小数组
section("5. xarray · 小数组")
# xr.DataArray：把数组、维度名字、坐标放在一起
da = xr.DataArray(
    small,
    dims=("x", "y", "wavenumber"),  # 按轴的顺序给每个轴起名字
    coords={"x": x_s, "y": y_s, "wavenumber": wn_small},  # 每个维度的坐标值
    name="intensity",
)
print(da)

print("da.mean('y'):")  # 直接说“沿 y 平均”
print(da.mean("y"))

try:
    da.mean("z")  # 没有叫 z 的维度
except ValueError as err:
    print("ValueError:", err)

da_yx = da.transpose("y", "x", "wavenumber")  # 用名字指定新顺序
print("da_yx.dims:", da_yx.dims)
# xr.testing.assert_allclose(a, b)：数值和坐标都一致时什么也不输出，不一致就报错
xr.testing.assert_allclose(da_yx.mean("y"), da.mean("y"))
print("顺序变了，mean('y') 的结果仍然一致")

print("da.sel(wavenumber=1400):")  # 按坐标值取，不用换算下标
print(da.sel(wavenumber=1400))

# %% 6. xarray：拉曼面扫描
section("6. xarray · 拉曼面扫描")
raman = xr.DataArray(
    data,
    dims=("x", "y", "wavenumber"),
    coords={"x": x, "y": y, "wavenumber": wn},
    name="intensity",
    attrs={"units": "counts"},  # attrs：一个普通字典，放单位等说明
)
print("raman.sizes:", dict(raman.sizes))
col_mean_xr = raman.mean("y")
print("raman.mean('y'):", col_mean_xr.dims, col_mean_xr.shape)
print("和 NumPy 正确结果一致吗？", np.allclose(col_mean_xr.to_numpy(), col_mean))
print("结果的坐标：", list(col_mean_xr.coords))
g_map_xr = raman.sel(wavenumber=1580)
print("raman.sel(wavenumber=1580):", g_map_xr.dims, g_map_xr.shape)
print("和 NumPy 下标取值一致吗？", np.array_equal(g_map_xr.to_numpy(), g_map))

# %% 7. 本系列的虚拟实验室：直接生成带标签的拉曼面扫描
section("7. 虚拟实验室")
lab = make_raman_map()
print(lab.dims, lab.shape)
print("attrs:", lab.attrs)
print("xarray", xr.__version__, "| numpy", np.__version__, "| pandas", pd.__version__)
