# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 15 集：归约与统计

本集讲归约与统计：sum、mean、max、min、argmax、argmin、np.ptp 沿 axis 压掉一维；
axis 可以是元组；keepdims=True 让结果直接和原数组广播；方差、标准差与 ddof；
中位数 median、分位数 percentile / quantile 和 method=；含 NaN 时 mean 变成 nan，
改用 nanmean 等 nan 系列；cumsum 与 NumPy 2.1 新增的 cumulative_sum(include_initial=True)；
NumPy 2.4 起 np.sum(生成器) 直接报错；小整数类型求和的溢出。
示例是直接敲出来的小成绩表 scores（5 名学生 × 3 门课）和小气温表 temps（2 个城市 × 4 个时刻）。

运行：在本文件夹里 ``uv run --with numpy python ep15_reductions.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 导入 NumPy，敲出小成绩表
import numpy as np

scores = np.array(
    [[86, 70, 64], [72, 64, 82], [81, 78, 82], [80, 62, 73], [72, 67, 69]]
)
print(scores.shape)

# %% [2] sum：全部、每列、每行
print(scores.sum())
print(scores.sum(axis=0))
print(scores.sum(axis=1))

# %% [3] mean：每科平均与每人平均
print(scores.mean(axis=0))
print(scores.mean(axis=1).round(1))
print(scores.mean().round(2))

# %% [4] axis 可以是元组
print(scores.mean(axis=(0, 1)).round(2))
cube = np.arange(24).reshape(2, 3, 4)
print(cube.sum(axis=(1, 2)))

# %% [5] keepdims=True：结果直接和原数组运算
row = scores.mean(axis=1, keepdims=True)
print(row.shape)
print((scores - row).round(1)[:2])

# %% [6] 最高分、在哪一行、极差
print(scores.max(axis=0))
print(scores.argmax(axis=0))
print(np.ptp(scores, axis=0))

# %% [7] 每个人最弱的科目
print(scores.min(axis=1))
print(scores.argmin(axis=1))

# %% [8] 方差：按公式自己算一遍
x = scores[:, 0]
d = x - x.mean()
print(d)
print((d**2).sum() / 5, x.var())
print((d**2).sum() / 4, x.var(ddof=1))

# %% [9] 标准差：std 与 ddof
print(scores.std(axis=0).round(2))
print(scores.std(axis=0, ddof=1).round(2))

# %% [10] 中位数：排好序后中间那个
print(np.sort(scores[:, 1]))
print(np.median(scores, axis=0))

# %% [11] 百分位数与分位数
print(np.percentile(scores, 90, axis=0))
print(np.quantile(scores, [0.25, 0.5, 0.75], axis=0))

# %% [12] method=：落在两个数之间时怎么取
x = np.array([72, 72, 80, 81, 86])
print(np.quantile(x, 0.3))
print(np.quantile(x, 0.3, method="lower"))
print(np.quantile(x, 0.3, method="higher"))

# %% [13] 有人缺考：mean 变成 nan
sn = scores.astype(float)
sn[1, 2] = np.nan
print(sn[:2])
print(sn.mean(axis=0).round(1))

# %% [14] nan 系列：跳过 nan 再算
print(np.nanmean(sn, axis=0).round(1))
print(np.nanmax(sn, axis=0))
print(np.isnan(sn).sum())

# %% [15] 每个城市最热的时刻
temps = np.array([[-6.0, -1.5, 0.9, -3.2], [12.1, 15.8, 19.0, 14.6]])
hours = np.array([0, 6, 12, 18])
i = temps.argmax(axis=1)
print(i)
print(hours[i])

# %% [16] 累计：cumsum 与 cumulative_sum
rain = np.array([3, 0, 5, 2])
print(np.cumsum(rain))
print(np.cumulative_sum(rain, include_initial=True))

# %% [17] 版本注意：np.sum(生成器) 直接报错
try:
    bad = np.sum(k * k for k in range(4))
except TypeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [18] 两种改法
print(sum(k * k for k in range(4)))
sq = np.fromiter((k * k for k in range(4)), dtype=int)
print(sq, np.sum(sq))

# %% [19] 常见坑：小整数类型求和溢出
b = np.array([100, 100], dtype=np.int8)
print(b.sum(), b.sum().dtype)
print(b.sum(dtype=np.int8))

# %% [20] 练一练：先想结果，再运行
m = np.arange(12).reshape(3, 4)
print(m.sum(axis=0))
print(m.max(axis=1))
print(np.median(m))
