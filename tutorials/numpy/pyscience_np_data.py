# SPDX-License-Identifier: GPL-3.0-or-later
"""
pyscience_np_data —— PyScience · NumPy 系列的示例数据

本系列只用简单、人人都能想象的模拟数据（固定随机种子，每次运行结果完全相同），
不含任何真实测量数据。气温和成绩与 xarray 系列的 ``pyscience_xr_data`` 数值完全相同，
只是这里全部返回普通的 NumPy 数组。

- ``make_tiny``：0 到 23 的迷你数组，形状 (2, 3, 4)；
- ``make_temps``：4 个城市 1 月份的逐小时气温，形状 (4, 31, 24)，单位 °C；
- ``make_scores``：A 班 5 名学生第 1 次考试 3 门课的成绩，形状 (5, 3)，整数；
- ``make_scores_all``：两个班 10 名学生 × 3 门课 × 3 次考试，缺考为 NaN。

后续各集用到的其他数据会陆续加进本文件。

用法：
    from pyscience_np_data import make_temps
    temps, city, day, hour = make_temps()
"""

import numpy as np

__all__ = [
    "SEED",
    "CITIES",
    "STUDENTS",
    "SUBJECTS",
    "make_tiny",
    "make_temps",
    "make_scores",
    "make_scores_all",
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

#: 两个班的学号，A 班 5 人、B 班 5 人
STUDENTS = ["A01", "A02", "A03", "A04", "A05", "B01", "B02", "B03", "B04", "B05"]
#: 3 门课（值是学分，xarray 系列里用作权重）
SUBJECTS = {"Chinese": 4, "Math": 5, "English": 3}
#: 缺考记录：(学生, 科目, 第几次考试)
ABSENT = [("A03", "Math", 2), ("B02", "Chinese", 3), ("B02", "Math", 3), ("B02", "English", 3)]


def make_tiny():
    """
    生成 0 到 23 的迷你数组，形状 (2, 3, 4)。

    与 xarray 系列第 1 集的迷你例子相同：数值就是 0, 1, …, 23，方便在屏幕上逐个对上。

    Returns
    -------
    numpy.ndarray
        整数数组，形状 (2, 3, 4)。
    """
    return np.arange(24).reshape(2, 3, 4)


def make_temps(seed=SEED):
    """
    生成 4 个城市 1 月份的逐小时气温（只用 NumPy）。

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
        气温，单位 °C，float64，形状 (4, 31, 24)，三个轴依次是城市、日期、时刻。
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


def make_scores_all(seed=SEED):
    """
    生成两个班 10 名学生、3 门课、3 次考试的成绩。

    每个学生有一个基础水平，加上科目难度和每次考试的随机波动，取整后限制在 0 到 100 分之间。
    缺考（见 ``ABSENT``）记为 NaN。数值与 xarray 系列的成绩完全相同，都是虚构的示意。

    Parameters
    ----------
    seed : int, optional
        随机种子，默认 2026。

    Returns
    -------
    scores : numpy.ndarray
        成绩，float64，形状 (10, 3, 3)，三个轴依次是学生、科目、考试；缺考为 NaN。
    students : list of str
        学号。
    subjects : list of str
        科目名：Chinese、Math、English。
    """
    rng = np.random.default_rng(seed + 5)
    level = rng.normal(76.0, 8.0, len(STUDENTS))  # 每个学生的基础水平
    offset = {"Chinese": 2.0, "Math": -3.0, "English": 0.0}  # 科目难度
    scores = np.full((len(STUDENTS), len(SUBJECTS), 3), np.nan)
    for i, stu in enumerate(STUDENTS):
        for j, sub in enumerate(SUBJECTS):
            for k, exam in enumerate((1, 2, 3)):
                score = level[i] + offset[sub] + rng.normal(0.0, 6.0)
                if (stu, sub, exam) in ABSENT:
                    continue
                scores[i, j, k] = int(np.clip(round(score), 0, 100))
    return scores, list(STUDENTS), list(SUBJECTS)


def make_scores(seed=SEED):
    """
    A 班 5 名学生第 1 次考试的成绩，形状 (5, 3)，整数。

    行是学生 A01–A05，列是 Chinese、Math、English。这是本系列最常用的小表格。

    Parameters
    ----------
    seed : int, optional
        随机种子，默认 2026。

    Returns
    -------
    numpy.ndarray
        int64 数组，形状 (5, 3)。
    """
    scores, _, _ = make_scores_all(seed)
    return scores[:5, :, 0].astype(np.int64)
