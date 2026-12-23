# SPDX-License-Identifier: GPL-3.0-or-later
"""
pyscience_xr_data —— PyScience · xarray 系列的示例数据

本系列只用简单、人人都能想象的模拟数据（固定随机种子，每次运行结果完全相同），
不含任何真实测量数据。目前提供：

- ``make_temps_numpy`` / ``make_temps``：4 个城市 1 月份的逐小时气温，
  city(4) × day(31) × hour(24)，单位 °C；
- ``make_weather``：4 个城市 2026 年全年的逐小时天气（气温、相对湿度、降水量），
  time(8760) × city(4) 的 xarray.Dataset（第 2 集起使用）；
- ``make_scores_long``：两个班 10 名学生 3 门课 3 次考试的成绩长表（pandas.DataFrame），
  有几条缺考记录（第 5 集起使用）。

后续各集用到的学生成绩等数据会陆续加进本文件。

用法：
    from pyscience_xr_data import make_temps
    temps = make_temps()
"""

import numpy as np

__all__ = [
    "CITIES",
    "CITY_INFO",
    "make_temps_numpy",
    "make_temps",
    "make_weather",
    "make_scores_long",
]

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


#: 4 个城市的纬度（°N）和海拔（m），都是大致的示意值
CITY_INFO = {
    "Beijing": (39.9, 44.0),
    "Shanghai": (31.2, 4.0),
    "Guangzhou": (23.1, 21.0),
    "Harbin": (45.8, 142.0),
}

#: 天气记录用到的城市参数（都是虚构的示意值）：
#: 年平均气温 °C、季节变化幅度 °C、一天里的变化幅度 °C、平均相对湿度 %、下雨的基础概率
WEATHER_PARAMS = {
    "Beijing": (12.5, 15.0, 5.0, 55.0, 0.030),
    "Shanghai": (17.0, 11.0, 3.5, 75.0, 0.060),
    "Guangzhou": (22.5, 7.5, 4.0, 78.0, 0.075),
    "Harbin": (5.0, 21.0, 5.5, 65.0, 0.030),
}


def _season(month):
    """
    把月份换成季节名（3–5 月春，6–8 月夏，9–11 月秋，12–2 月冬）。

    Parameters
    ----------
    month : numpy.ndarray
        月份，取值 1 到 12 的整数数组。

    Returns
    -------
    numpy.ndarray
        与 ``month`` 形状相同的字符串数组，取值 "春"、"夏"、"秋"、"冬"。
    """
    names = np.array(["冬", "冬", "春", "春", "春", "夏", "夏", "夏", "秋", "秋", "秋", "冬"])
    return names[np.asarray(month) - 1]


def make_weather(seed=SEED, dirty=False):
    """
    生成 4 个城市 2026 年全年逐小时天气记录的 xarray.Dataset。

    三个变量共享 time 和 city 两个维度：

    - temperature：气温，°C。年平均气温 + 季节变化（1 月中旬最冷）+ 一天里的变化
      （下午 3 点最热）+ 几天尺度的随机起伏（冷空气来去）+ 一点随机波动，保留 1 位小数；
    - humidity：相对湿度，%。气温高的时候偏低，夏季偏高，限制在 15 到 100 之间，取整数；
    - precipitation：降水量，mm（每小时）。大多数小时为 0，夏季更容易下雨，保留 1 位小数。

    坐标：time（2026-01-01 00:00 到 2026-12-31 23:00，逐小时，8760 个）、
    city（4 个城市）、lat（纬度，只依赖 city）、elevation（海拔，只依赖 city）、
    season（季节，只依赖 time）。所有数值都是虚构的示意，不是真实的天气记录。

    Parameters
    ----------
    seed : int, optional
        随机种子，默认 2026。种子相同，生成的数据完全相同。
    dirty : bool, optional
        默认 False。为 True 时，额外加入少量缺失值（NaN）和明显错误的气温读数
        （99.9 °C，模拟传感器故障），用来练习数据清洗。

    Returns
    -------
    xarray.Dataset
        维度 time(8760) × city(4)，数据变量 temperature、humidity、precipitation，
        每个变量的 attrs 里记录 units 和 long_name。
    """
    import pandas as pd
    import xarray as xr

    rng = np.random.default_rng(seed)
    time = pd.date_range("2026-01-01 00:00", "2026-12-31 23:00", freq="h")
    city = np.array(list(WEATHER_PARAMS))
    nt, nc = time.size, city.size
    p = np.array(list(WEATHER_PARAMS.values()))  # (4, 5)
    annual, season_amp, day_amp, hum0, rain0 = (p[:, k] for k in range(5))

    doy = (time.day_of_year.to_numpy() - 1) + time.hour.to_numpy() / 24  # 一年中的第几天（小数）
    hour = time.hour.to_numpy()
    seasonal = -np.cos(2 * np.pi * (doy - 15) / 365)  # 1 月中旬最低，7 月中旬最高，(nt,)
    diurnal = np.sin(2 * np.pi * (hour - 9) / 24)  # 下午 3 点最高，(nt,)

    # 几天尺度的随机起伏（模拟冷空气来去）：逐日的一阶自回归序列，再插值到每个小时
    nd = 366
    walk = np.zeros((nd, nc))
    for i in range(1, nd):
        walk[i] = 0.8 * walk[i - 1] + rng.normal(0.0, 1.5, nc)
    walk -= walk.mean(axis=0)
    days = np.arange(nd)
    drift = np.stack([np.interp(doy, days, walk[:, j]) for j in range(nc)], axis=1)

    temp = (annual + season_amp * seasonal[:, None] + day_amp * diurnal[:, None] + drift
            + rng.normal(0.0, 0.5, (nt, nc)))

    hum = (hum0 + 8.0 * seasonal[:, None] - 12.0 * diurnal[:, None] - 1.5 * drift
           + rng.normal(0.0, 4.0, (nt, nc)))
    hum = np.clip(hum, 15, 100)

    rain_p = rain0 * (1 + 0.8 * seasonal[:, None])  # 夏季更容易下雨
    raining = rng.random((nt, nc)) < rain_p
    precip = np.where(raining, rng.gamma(0.8, 2.5, (nt, nc)), 0.0)
    hum = np.where(raining, np.maximum(hum, 85.0), hum)

    temp, hum, precip = np.round(temp, 1), np.round(hum), np.round(precip, 1)

    if dirty:
        for arr in (temp, hum, precip):
            idx = rng.choice(nt * nc, size=int(0.004 * nt * nc), replace=False)
            arr.flat[idx] = np.nan
        bad = rng.choice(nt * nc, size=12, replace=False)
        temp.flat[bad] = 99.9

    lat = [CITY_INFO[c][0] for c in city]
    elev = [CITY_INFO[c][1] for c in city]
    dims = ("time", "city")
    return xr.Dataset(
        data_vars={
            "temperature": (dims, temp, {"units": "°C", "long_name": "气温"}),
            "humidity": (dims, hum, {"units": "%", "long_name": "相对湿度"}),
            "precipitation": (dims, precip, {"units": "mm", "long_name": "小时降水量"}),
        },
        coords={
            "time": time,
            "city": city,
            "lat": ("city", lat, {"units": "°N", "long_name": "纬度"}),
            "elevation": ("city", elev, {"units": "m", "long_name": "海拔"}),
            "season": ("time", _season(time.month.to_numpy())),
        },
        attrs={"title": "4 个城市 2026 年逐小时天气（模拟）", "note": "PyScience 模拟数据"},
    )


#: 成绩数据用到的学生和科目：A 班、B 班各 5 人；科目和学分都是虚构的示意
STUDENTS = ["A01", "A02", "A03", "A04", "A05", "B01", "B02", "B03", "B04", "B05"]
SUBJECTS = {"Chinese": 4, "Math": 5, "English": 3}
#: 缺考记录：(学生, 科目, 第几次考试)
ABSENT = [("A03", "Math", 2), ("B02", "Chinese", 3), ("B02", "Math", 3), ("B02", "English", 3)]


def make_scores_long(seed=SEED):
    """
    生成两个班级的考试成绩“长表”：一行是一个学生一门课一次考试的分数。

    A 班、B 班各 5 名学生，3 门课（Chinese、Math、English），3 次考试。每个学生有一个
    基础水平，加上科目难度和每次考试的随机波动，取整后限制在 0 到 100 分之间。
    缺考的记录（见 ``ABSENT``）直接不出现在表里，所以一共 10 × 3 × 3 − 4 = 86 行。
    所有分数都是虚构的示意。

    Parameters
    ----------
    seed : int, optional
        随机种子，默认 2026。种子相同，生成的数据完全相同。

    Returns
    -------
    pandas.DataFrame
        86 行，列依次是 student（学号）、class_name（班级，"A" 或 "B"）、
        subject（科目）、exam（第几次考试，1 到 3）、score（分数，整数）。
    """
    import pandas as pd

    rng = np.random.default_rng(seed + 5)
    level = rng.normal(76.0, 8.0, len(STUDENTS))  # 每个学生的基础水平
    offset = {"Chinese": 2.0, "Math": -3.0, "English": 0.0}  # 科目难度
    rows = []
    for i, stu in enumerate(STUDENTS):
        for sub in SUBJECTS:
            for exam in (1, 2, 3):
                score = level[i] + offset[sub] + rng.normal(0.0, 6.0)
                if (stu, sub, exam) in ABSENT:
                    continue
                rows.append((stu, stu[0], sub, exam, int(np.clip(round(score), 0, 100))))
    return pd.DataFrame(rows, columns=["student", "class_name", "subject", "exam", "score"])
