# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 1 集：裸数组的烦恼 —— 为什么需要 xarray

同一份虚拟拉曼面扫描，分别用 NumPy 数组、pandas 长表和 xarray.DataArray 来处理，
对比“axis=1 到底是什么”这个问题在三者中的答案。

运行（在本文件所在的文件夹里）：
    uv run --with xarray python ep01_why_xarray.py
或者装好 xarray 之后：
    python ep01_why_xarray.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用 pyscience_xr_data.py 生成的模拟数据。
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


# %% 1. 只用 NumPy：数据是一个“裸”的三维数组
section("1. NumPy")
data, x, y, wn = make_raman_numpy()
print("data.shape:", data.shape)  # (30, 20, 800)：三个数字，没有名字
print("x:", x[:3], "...", "y:", y[:3], "...", "wn:", wn[:3], "...")  # 坐标只能另外存

# 1.1 全图平均谱：对两个空间轴求平均
mean_spec = data.mean(axis=(0, 1))
print("mean_spec.shape:", mean_spec.shape)

# 1.2 每一列的平均谱：沿 y 方向平均。y 是第 1 个轴（从 0 数）
col_mean = data.mean(axis=1)  # 正确
col_typo = data.mean(axis=0)  # 手滑写成 0：其实是沿 x 平均
print("axis=1 ->", col_mean.shape, "   axis=0 ->", col_typo.shape)  # 两个都不报错

# 1.3 1580 cm⁻¹ 处的强度图：先把物理量换算成下标
k = int(np.argmin(np.abs(wn - 1580)))
g_map = data[:, :, k]
print("k =", k, " wn[k] =", wn[k], " g_map.shape:", g_map.shape)

# 1.4 换一个软件导出，轴顺序变成 (y, x, wavenumber)，同一行代码照常运行
data_yx = data.transpose(1, 0, 2)
col_mean_again = data_yx.mean(axis=1)  # 还是“axis=1”，现在却是沿 x 平均
print("data_yx.shape:", data_yx.shape, "  axis=1 ->", col_mean_again.shape)
print("和“写错的”结果相同吗？", np.allclose(col_mean_again, col_typo))

# %% 2. 用 pandas：长表（每个数据点一行）
section("2. pandas")
X, Y, W = np.meshgrid(x, y, wn, indexing="ij")
df = pd.DataFrame(
    {"x": X.ravel(), "y": Y.ravel(), "wavenumber": W.ravel(), "intensity": data.ravel()}
)
print("df.shape:", df.shape)
print(df.head(3))

# 按名字分组求平均：意思清楚，但要“分组再展开”绕一圈
col_mean_pd = df.groupby(["x", "wavenumber"])["intensity"].mean().unstack("wavenumber")
print("col_mean_pd.shape:", col_mean_pd.shape)
print("和 NumPy 正确结果一致吗？", np.allclose(col_mean_pd.to_numpy(), col_mean))

# 代价：坐标被一行一行重复存储
df_mb = df.memory_usage(deep=True).sum() / 1e6
print(f"ndarray: {data.nbytes / 1e6:.2f} MB   长表: {df_mb:.2f} MB")

# 想从长表回到三维数组：先按 x、y、wavenumber 排好序，再自己 reshape
back = df.sort_values(["x", "y", "wavenumber"])["intensity"].to_numpy().reshape(30, 20, 800)
print("排序 + reshape 回到三维：", back.shape, np.array_equal(back, data))

# 宽表也只能把三维“压扁”成二维：行是 (x, y) 组合，列是波数
wide = df.pivot_table(index=["x", "y"], columns="wavenumber", values="intensity")
print("宽表 shape:", wide.shape)

# %% 3. 用 xarray：给每个轴起名字，坐标跟着数据走
section("3. xarray")
raman = xr.DataArray(
    data,
    dims=("x", "y", "wavenumber"),
    coords={"x": x, "y": y, "wavenumber": wn},
    name="intensity",
    attrs={"units": "counts"},
)
print("raman.sizes:", dict(raman.sizes))

col_mean_xr = raman.mean("y")  # 沿 y 平均，直接写名字
print("raman.mean('y'):", col_mean_xr.dims, col_mean_xr.shape)
print("和 NumPy 正确结果一致吗？", np.allclose(col_mean_xr.to_numpy(), col_mean))

# 结果仍然带着剩下的坐标，下一步取值、画图不用再找 x 和 wn 数组
print("结果的坐标：", list(col_mean_xr.coords))

# 名字写错会直接报错，而不是悄悄算错
try:
    raman.mean("z")
except ValueError as err:
    print("ValueError:", err)

# 轴顺序变了，同一行代码结果不变
raman_yx = raman.transpose("y", "x", "wavenumber")
print("raman_yx.dims:", raman_yx.dims)
xr.testing.assert_allclose(raman_yx.mean("y"), raman.mean("y"))
print("顺序变了，mean('y') 的结果仍然一致")

# 按物理量取值：不用自己换算下标
g_map_xr = raman.sel(wavenumber=1580)
print("raman.sel(wavenumber=1580):", g_map_xr.dims, g_map_xr.shape)
print("和 NumPy 下标取值一致吗？", np.array_equal(g_map_xr.to_numpy(), g_map))

# %% 4. 本系列的虚拟实验室：直接生成带标签的拉曼面扫描
section("4. 虚拟实验室")
lab = make_raman_map()
print(lab.dims, lab.shape)
print("attrs:", lab.attrs)
print("xarray", xr.__version__, "| numpy", np.__version__, "| pandas", pd.__version__)
