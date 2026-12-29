# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 5 集：与 NumPy、pandas 互通

xarray 和 pandas、NumPy 怎么互相转换：长表 → set_index → to_xarray → 多维数组，再转回去；
数据先写成一个小 CSV 文件，再读进来。最后看两个细节：缺的格子会填 NaN；稀疏的长表转换后很占内存。

运行：在本文件夹里 ``uv run --with xarray python ep05_numpy_pandas.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 先把成绩写成一个 CSV 文件
from pathlib import Path

text = """student,subject,score
A01,Math,90
A01,English,85
A02,Math,78
"""
Path("scores.csv").write_text(text, encoding="utf-8")
print(Path("scores.csv").read_text(encoding="utf-8"))

# %% [2] 用 pandas 读进来
import numpy as np
import pandas as pd
import xarray as xr

df = pd.read_csv("scores.csv")
print(df)

# %% [3] 第一步：把两列变成行索引
indexed = df.set_index(["student", "subject"])
print(indexed)
print(type(indexed.index).__name__)

# %% [4] 第二步：变成 Dataset
ds = indexed.to_xarray()
print(ds)

# %% [5] 只取一列，得到 DataArray
da = indexed["score"].to_xarray()
print(da)

# %% [6] 反过来：变回长表
s = da.to_series()
print(s)

# %% [7] 去掉没有数的行
print(s.dropna())

# %% [8] Dataset 变回表格
print(ds.to_dataframe())
print(ds.to_dataframe().reset_index())

# %% [9] 只要数，不要标签
print(da.to_numpy())

# %% [10] NumPy 数组变成 DataArray
arr = np.array([[85, 90], [92, 78]])
full = xr.DataArray(
    arr,
    dims=("student", "subject"),
    coords={"student": ["A01", "A02"], "subject": ["English", "Math"]},
)
print(full.to_pandas())

# %% [11] 再加一列：第几次考试
text2 = """student,subject,exam,score
A01,Math,1,90
A01,Math,2,94
A01,English,1,85
A01,English,2,88
A02,Math,1,78
A02,Math,2,81
A02,English,1,92
"""
Path("scores2.csv").write_text(text2, encoding="utf-8")
long = pd.read_csv("scores2.csv")
print(len(long))

# %% [12] 三列索引，三个维度
score = long.set_index(["student", "subject", "exam"])["score"].to_xarray()
print(score.sizes)
print(score.sel(student="A02").to_pandas())

# %% [13] 按维度算，NaN 自动跳过
print(int(score.isnull().sum()))
print(score.mean("exam").to_pandas())

# %% [14] 来回转一圈，数据没有变
back = score.to_series().dropna().astype(int)
orig = long.set_index(["student", "subject", "exam"])["score"].sort_index()
print(back.equals(orig))

# %% [15] 表格类的汇总，交给 pandas
print(long.groupby("subject")["score"].agg(["count", "mean", "max"]))

# %% [16] 常见坑一：同一个格子有两行
try:
    dup = pd.concat([df, df.head(1)])
    dup.set_index(["student", "subject"])["score"].to_xarray()
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [17] 常见坑二：稀疏的长表
n = 2000
sparse = pd.DataFrame(
    {"student": [f"S{i}" for i in range(n)], "course": [f"C{i}" for i in range(n)], "score": 80.0}
)
big = sparse.set_index(["student", "course"])["score"].to_xarray()
print(len(sparse), big.size)
print(big.nbytes / 1e6, "MB")
print(float(big.isnull().mean()))

# %% [18] 练一练
print(score.sel(subject="Math", exam=2).to_series())
