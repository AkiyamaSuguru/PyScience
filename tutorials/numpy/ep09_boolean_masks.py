# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 9 集：布尔索引与条件：用掩码挑数据

本集讲布尔索引与条件：比较运算得到布尔数组（掩码），用 a[mask] 取值和赋值，
用 &、|、~ 组合条件（必须加括号），count_nonzero、any、all 统计，np.nonzero 找位置，
np.where、np.select、np.clip 按条件替换和分档。示例是 5 名学生 3 门课的成绩 scores
和 4 个城市 1 月逐小时气温 temps。

运行：在本文件夹里 ``uv run --with numpy python ep09_boolean_masks.py``
（NumPy 2.5.5，Python 3.12 及以上）。
所有示例只用模拟数据。``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
"""

# %% [1] 导入
import numpy as np
from pyscience_np_data import make_scores, make_scores_all, make_temps

# %% [2] 比较运算得到布尔数组
scores = make_scores()
print(scores)
mask = scores < 70
print(mask)
print(mask.dtype, mask.shape)

# %% [3] 用掩码取值：a[mask]
low = scores[mask]
print(low)
print(low.shape)
print(np.shares_memory(scores, low))

# %% [4] 用掩码赋值：低于 70 的补到 70
s2 = scores.copy()
s2[s2 < 70] = 70
print(s2)

# %% [5] 一维掩码挑整行：数学低于 70 的学生
print(scores[:, 1] < 70)
print(scores[scores[:, 1] < 70])
print(scores[scores[:, 1] < 70].shape)

# %% [6] 组合条件：& 且，| 或，~ 非
mid = (scores >= 70) & (scores < 80)
print(scores[mid])
print(scores[(scores < 65) | (scores > 85)])
print(scores[~mask])

# %% [7] 常见报错：用 and 连接两个数组
try:
    mid = scores >= 70 and scores < 80
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [8] 常见报错：& 两边不加括号
try:
    mid = scores >= 70 & scores < 80
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [9] 变体写法：np.logical_and 和 np.isin
print(scores[np.logical_and(scores >= 70, scores < 80)])
print(np.isin(scores, [62, 64]))

# %% [10] 为什么：& 比比较运算先算
print(70 & scores)

# %% [11] 统计：有几个、有没有、是不是全部
print(np.count_nonzero(mask))
print(mask.sum(axis=0))
print(mask.any(axis=1))
print((scores >= 60).all())

# %% [12] 布尔数组求平均：所占比例
print(mask.mean().round(2))
print(mask.mean(axis=0))

# %% [13] 在哪里：np.nonzero 和 np.argwhere
rows, cols = np.nonzero(mask)
print(rows)
print(cols)
print(np.argwhere(mask))

# %% [14] np.where 三个参数：按条件二选一
print(np.where(scores < 70, 70, scores))
print(np.where(scores >= 80, "A", "-"))

# %% [15] np.select：分成多档
grade = np.select([scores >= 80, scores >= 70], ["A", "B"], default="C")
print(grade)
for g in ["A", "B", "C"]:
    print(g, np.count_nonzero(grade == g))

# %% [16] 条件的顺序很重要：先满足的先算
wrong = np.select([scores >= 70, scores >= 80], ["B", "A"], default="C")
print(np.count_nonzero(wrong == "A"))

# %% [17] np.clip：把数值夹在一个范围里
print(np.clip(scores, 65, 85))
print(np.clip(scores, None, 80))

# %% [18] 常见报错：掩码形状对不上
try:
    picked = scores[np.array([True, False, True])]
except IndexError as e:
    print(f"{type(e).__name__}: {e}")

# %% [19] 常见的坑：NaN 和谁比都是 False
all_scores, students, subjects = make_scores_all()
math = all_scores[:, 1, :]
print(math)
print(np.nan < 0, np.nan == np.nan)
lt = np.count_nonzero(math < 70)
ge = np.count_nonzero(~(math >= 70))
print(lt, ge)
print(np.count_nonzero(np.isnan(math)))

# %% [20] 实战：哪些时刻在 0 度以下
temps, city, day, hour = make_temps()
freezing = temps < 0
print(np.count_nonzero(freezing, axis=(1, 2)))
print(freezing[1].any(axis=1).sum())

# %% [21] 哈尔滨零下时刻的平均气温
harbin = temps[3]
print(harbin[harbin < 0].mean().round(1))
print(harbin[harbin < 0].shape)

# %% [22] 想保留形状：用 np.where 填 NaN
cold = np.where(temps < 0, temps, np.nan)
print(cold.shape)
print(np.nanmean(cold[3]).round(1))
