# SPDX-License-Identifier: GPL-3.0-or-later
"""
pyscience_xr_data —— PyScience · xarray 系列的“虚拟实验室”示例数据

本系列所有演示只用这里生成的模拟数据（固定随机种子，每次运行结果完全相同），
不含任何真实实验数据。目前提供：

- ``make_raman_numpy`` / ``make_raman_map``：虚拟拉曼面扫描，x(30) × y(20) × wavenumber(800)。

后续各集用到的炉温日志、XRD 谱等数据会陆续加进本文件。

用法：
    from pyscience_xr_data import make_raman_map
    raman = make_raman_map()
"""

import numpy as np

__all__ = ["make_raman_numpy", "make_raman_map", "lorentzian"]

#: 虚拟拉曼面扫描的默认随机种子
RAMAN_SEED = 2026


def lorentzian(w, center, fwhm, height):
    """
    洛伦兹峰形。

    Parameters
    ----------
    w : numpy.ndarray
        波数，单位 cm⁻¹。可以是任意形状，按 NumPy 规则与其余参数广播。
    center : float or numpy.ndarray
        峰位，单位 cm⁻¹。
    fwhm : float or numpy.ndarray
        半高全宽，单位 cm⁻¹。
    height : float or numpy.ndarray
        峰高（峰位处的强度）。

    Returns
    -------
    numpy.ndarray
        各波数处的强度，形状为所有参数广播后的形状。
    """
    half = fwhm / 2.0
    return height * half**2 / ((w - center) ** 2 + half**2)


def make_raman_numpy(seed=RAMAN_SEED):
    """
    生成虚拟拉曼面扫描的“裸数组”版本（只用 NumPy）。

    模拟一块碳化硅涂层表面的拉曼面扫描：碳化硅的 TO、LO 峰（约 796、970 cm⁻¹）
    和碳的 D、G 峰（约 1350、1585 cm⁻¹）。左下方有一块富碳区域，
    碳化硅峰位随 x 方向缓慢偏移；再叠加荧光背景、噪声和少量宇宙射线尖峰。
    所有参数都是虚构的。

    Parameters
    ----------
    seed : int, optional
        随机种子，默认 2026。种子相同，生成的数据完全相同。

    Returns
    -------
    intensity : numpy.ndarray
        强度，float64，形状 (30, 20, 800)，三个轴依次是 x、y、wavenumber。
    x : numpy.ndarray
        x 方向位置，单位 µm，形状 (30,)，取值 0, 1, …, 29。
    y : numpy.ndarray
        y 方向位置，单位 µm，形状 (20,)，取值 0, 1, …, 19。
    wavenumber : numpy.ndarray
        拉曼位移，单位 cm⁻¹，形状 (800,)，取值 200, 202, …, 1798。
    """
    rng = np.random.default_rng(seed)
    x = np.arange(30, dtype=float)
    y = np.arange(20, dtype=float)
    wavenumber = np.arange(200.0, 1800.0, 2.0)

    # 二维网格：X、Y 形状 (30, 20)，再加一个长度为 1 的轴，方便和波数广播
    X, Y = np.meshgrid(x, y, indexing="ij")
    carbon = 0.15 + 0.85 * np.exp(-((X - 8.0) ** 2 + (Y - 6.0) ** 2) / (2 * 4.5**2))
    sic = 1.0 - 0.6 * carbon
    shift = 1.5 * np.sin(2 * np.pi * X / 30.0)  # 碳化硅峰位的缓慢偏移
    carbon, sic, shift = carbon[..., None], sic[..., None], shift[..., None]
    w = wavenumber[None, None, :]

    signal = (
        lorentzian(w, 796.0 + shift, 7.0, 900.0 * sic)
        + lorentzian(w, 970.0 + shift, 14.0, 260.0 * sic)
        + lorentzian(w, 1350.0, 60.0, 700.0 * carbon)
        + lorentzian(w, 1585.0, 45.0, 820.0 * carbon)
    )
    background = 120.0 * np.exp(-(w - 200.0) / 900.0) + 40.0 + 20.0 * carbon
    intensity = signal + background
    intensity = intensity + rng.normal(0.0, 1.0, intensity.shape) * np.sqrt(intensity)

    # 少量宇宙射线尖峰：随机像素上的单个波数点突然变得很高
    for _ in range(6):
        i, j, k = rng.integers(30), rng.integers(20), rng.integers(800)
        intensity[i, j, k] += rng.uniform(1500.0, 3000.0)
    return intensity, x, y, wavenumber


def make_raman_map(seed=RAMAN_SEED):
    """
    生成虚拟拉曼面扫描的 xarray.DataArray 版本。

    数据与 :func:`make_raman_numpy` 完全相同，只是加上了维度名、坐标、名字和属性。

    Parameters
    ----------
    seed : int, optional
        随机种子，默认 2026。

    Returns
    -------
    xarray.DataArray
        名字为 ``"intensity"``，维度 ``("x", "y", "wavenumber")``，
        形状 (30, 20, 800)；坐标 x、y（µm）和 wavenumber（cm⁻¹），
        attrs 中记录单位、激光波长和积分时间（均为虚构）。
    """
    import xarray as xr  # 只有这个函数需要 xarray

    intensity, x, y, wavenumber = make_raman_numpy(seed)
    return xr.DataArray(
        intensity,
        dims=("x", "y", "wavenumber"),
        coords={
            "x": ("x", x, {"units": "µm"}),
            "y": ("y", y, {"units": "µm"}),
            "wavenumber": ("wavenumber", wavenumber, {"units": "cm⁻¹", "long_name": "Raman shift"}),
        },
        name="intensity",
        attrs={
            "units": "counts",
            "laser_wavelength_nm": 532.0,
            "integration_time_s": 2.0,
            "note": "PyScience 模拟数据",
        },
    )
