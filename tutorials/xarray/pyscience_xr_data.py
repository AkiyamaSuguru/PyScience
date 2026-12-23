# SPDX-License-Identifier: GPL-3.0-or-later
"""
pyscience_xr_data —— PyScience · xarray 系列的示例数据

本系列只用简单、人人都能想象的模拟数据（固定随机种子，每次运行结果完全相同），
不含任何真实测量数据。目前提供：

- ``make_temps_numpy`` / ``make_temps``：4 个城市 1 月份的逐小时气温，
  city(4) × day(31) × hour(24)，单位 °C。

后续各集用到的天气记录、学生成绩等数据会陆续加进本文件。

用法：
    from pyscience_xr_data import make_temps
    temps = make_temps()
"""

import numpy as np

__all__ = ["CITIES", "make_temps_numpy", "make_temps"]

#: 示例数据的默认随机种子
SEED = 2026

#: 4 个城市，以及各自 1 月的日平均气温（°C）和一天里的气温变化幅度（°C），都是虚构的示意值
CITIES = {
    "Beijing": (-3.0, 5.0),
    "Shanghai": (5.0, 3.5),
    "Guangzhou": (14.0, 4.0),
    "Harbin": (-18.0, 5.5),
}


def make_temps_numpy(seed=SEED):
    """
    生成 4 个城市 1 月份逐小时气温的“裸数组”版本（只用 NumPy）。

    每个城市每天的气温是一条“凌晨最冷、下午 3 点最热”的正弦曲线：
    日平均气温 + 变化幅度 × sin(2π(hour − 9) / 24)。日平均气温每天随机缓慢起伏
    （模拟冷空气来去），再加上一点随机波动，最后保留 1 位小数。所有数值都是虚构的。

    Parameters
    ----------
    seed : int, optional
        随机种子，默认 2026。种子相同，生成的数据完全相同。

    Returns
    -------
    temps : numpy.ndarray
        气温，单位 °C，float64，形状 (4, 31, 24)，三个轴依次是 city、day、hour。
    city : numpy.ndarray
        城市名，形状 (4,)：Beijing、Shanghai、Guangzhou、Harbin。
    day : numpy.ndarray
        日期（1 月几号），形状 (31,)，取值 1, 2, …, 31。
    hour : numpy.ndarray
        时刻（几点钟），形状 (24,)，取值 0, 1, …, 23。
    """
    rng = np.random.default_rng(seed)
    city = np.array(list(CITIES))
    day = np.arange(1, 32)
    hour = np.arange(24)

    mean = np.array([m for m, _ in CITIES.values()])  # (4,)
    amp = np.array([a for _, a in CITIES.values()])  # (4,)
    # 日平均气温的起伏：随机游走后减去均值，形状 (4, 31)
    drift = np.cumsum(rng.normal(0.0, 1.0, (4, 31)), axis=1)
    drift -= drift.mean(axis=1, keepdims=True)
    daily = mean[:, None] + drift  # (4, 31)
    # 一天里的变化：形状 (24,)，下午 3 点最高
    shape = np.sin(2 * np.pi * (hour - 9) / 24)

    temps = daily[:, :, None] + amp[:, None, None] * shape[None, None, :]
    temps = temps + rng.normal(0.0, 0.4, temps.shape)
    return np.round(temps, 1), city, day, hour


def make_temps(seed=SEED):
    """
    生成 4 个城市 1 月份逐小时气温的 xarray.DataArray 版本。

    数据与 :func:`make_temps_numpy` 完全相同，只是加上了维度名、坐标、名字和属性。

    Parameters
    ----------
    seed : int, optional
        随机种子，默认 2026。

    Returns
    -------
    xarray.DataArray
        名字为 ``"temperature"``，维度 ``("city", "day", "hour")``，形状 (4, 31, 24)；
        坐标 city（城市名）、day（1 月几号）、hour（几点钟），
        attrs 中记录单位 °C 和说明。
    """
    import xarray as xr  # 只有这个函数需要 xarray

    temps, city, day, hour = make_temps_numpy(seed)
    return xr.DataArray(
        temps,
        dims=("city", "day", "hour"),
        coords={"city": city, "day": day, "hour": hour},
        name="temperature",
        attrs={"units": "°C", "long_name": "气温", "note": "PyScience 模拟数据"},
    )
