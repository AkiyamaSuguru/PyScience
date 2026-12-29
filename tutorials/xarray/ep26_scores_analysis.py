# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 26 集：实战二：两个班级的三次考试

实战二：两个班 6 名学生、3 次考试、3 门课的成绩。把三张名单不同的表拼成一份，合并班级信息，
按学分加权，排名，比较两个班，看进步，画图，最后导出成表格。

在本文件夹里运行：
``uv run --with xarray --with matplotlib --with bottleneck python ep26_scores_analysis.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 三次考试，三个 CSV
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import xarray as xr

exam1 = """student,Chinese,Math,English
A01,86,70,64
A02,90,81,75
A03,78,95,88
B01,72,60,81
B02,85,92,79
B03,93,77,90
"""
exam2 = """student,Chinese,Math,English
A01,88,74,70
A02,91,,78
A03,80,97,85
B01,75,66,80
B02,84,90,83
B03,92,80,91
"""
exam3 = """student,Chinese,Math,English
A01,89,82,73
A02,92,85,80
A03,79,96,90
B01,77,71,84
B03,90,83,92
"""
for k, text in enumerate([exam1, exam2, exam3], start=1):
    Path(f"exam{k}.csv").write_text(text, encoding="utf-8")


# %% [2] 读一张表
def read_exam(k):
    """
    读第 k 次考试的成绩。

    Parameters
    ----------
    k : int
        第几次考试。

    Returns
    -------
    xarray.DataArray
        维度 (student, subject)。
    """
    df = pd.read_csv(f"exam{k}.csv", index_col="student")
    return xr.DataArray(df, dims=("student", "subject"), name="score")

# %% [3] 三张表的学生一样多吗
tables = [read_exam(k) for k in [1, 2, 3]]
for a in tables:
    print(a.sizes["student"], a.student.values)

# %% [4] 第 1 步：沿 exam 拼起来
score = xr.concat(tables, dim="exam", join="outer").assign_coords(exam=[1, 2, 3])
print(score.sizes)
print(score.isnull().sum("subject").to_pandas())

# %% [5] 第 2 步：合并班级信息
roster = xr.Dataset(
    {"class_name": ("student", ["A", "A", "A", "B", "B", "B", "B"])},
    coords={"student": ["A01", "A02", "A03", "B01", "B02", "B03", "B04"]},
)
ds = xr.merge([score.to_dataset(name="score"), roster], join="inner").set_coords("class_name")
print(ds.coords)

# %% [6] 第 3 步：加权总分
credit = xr.DataArray([5, 4, 3], dims="subject", coords={"subject": ["Math", "Chinese", "English"]})
ds["total"] = ds.score.weighted(credit).mean("subject")
print(ds.total.round(1).to_pandas())

# %% [7] 手算核对两格
print(round((86 * 4 + 70 * 5 + 64 * 3) / 12, 1))
print(round((91 * 4 + 78 * 3) / 7, 1))

# %% [8] 第 4 步：排名
ds["rank"] = (-ds.total).rank("student")
print(ds["rank"].to_pandas())

# %% [9] 第 5 步：两个班比较
print(ds.total.groupby("class_name").mean().round(1).to_pandas())
print(ds.score.sel(exam=3).groupby("class_name").mean().round(1).to_pandas())

# %% [10] 各分数段有几个人
last = ds.total.sel(exam=3)
level = last.groupby_bins(last, [0, 70, 80, 90, 100])
print(level.count().to_series())

# %% [11] 第 6 步：谁进步最多
gain = ds.total.sel(exam=3) - ds.total.sel(exam=1)
print(gain.round(1).to_series())
print(gain.idxmax("student").values)

# %% [12] 第 7 步：画图
fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, name in zip(axes, ["A", "B"], strict=True):
    part = ds.total.where(ds.class_name == name, drop=True)
    part.plot.line(x="exam", hue="student", marker="o", ax=ax)
    ax.set_title(f"class {name}")
    ax.set_xticks([1, 2, 3])
    ax.set_ylim(40, 92)
plt.tight_layout()
plt.show()

# %% [13] 第 8 步：导出成表格
table = ds[["total", "rank"]].to_dataframe().round(1)
table.to_csv("result.csv")
print(table.head(4))

# %% [14] 坑：把缺考当成 0 分
wrong = ds.score.fillna(0).weighted(credit).mean("subject")
print(ds.total.sel(exam=3).groupby("class_name").mean().round(1).values)
print(wrong.sel(exam=3).groupby("class_name").mean().round(1).values)

# %% [15] 坑：排名忘了取负号
print(ds.total.sel(exam=1).rank("student").to_series())

# %% [16] 练一练
sub = ds.score.sel(exam=3) - ds.score.sel(exam=1)
print(sub.mean("student").round(1).to_series())
