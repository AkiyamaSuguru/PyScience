# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 5 集：与 NumPy、pandas 互通

“长表”（一行一条记录）和“多维数组”（每个维度一个轴）是同一份信息的两种排法：
    长表 → 多维：set_index 把几列变成 MultiIndex，再 to_xarray()，每一层索引变成一个维度
    多维 → 长表：to_series() / to_dataframe()，每个维度变回 MultiIndex 的一层
    多维 → NumPy：to_numpy() 取出底下的数组

本集先用一个只有 3 行的小长表演示，再换成两个班级的考试成绩（86 行）。

运行（在本文件所在的文件夹里）：
    uv run --with xarray python ep05_numpy_pandas.py
或者装好 xarray 之后：
    python ep05_numpy_pandas.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import numpy as np
import pandas as pd
import xarray as xr
from pyscience_xr_data import make_scores_long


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


# %% 1. 一个小长表：一行一条成绩
section("1. 小长表")
df = pd.DataFrame({
    "student": ["A01", "A01", "A02"],
    "subject": ["Math", "English", "Math"],
    "score": [90, 85, 78],
})  # A02 没有 English 的成绩
print(df)

# %% 2. 长表 → 多维：set_index + to_xarray
section("2. set_index")
indexed = df.set_index(["student", "subject"])  # 把两列变成两层的行索引（MultiIndex）
print(indexed)

section("2b. to_xarray")
ds = indexed.to_xarray()  # DataFrame → Dataset：每一层索引变成一个维度，每一列变成一个变量
print(ds)
da = indexed["score"].to_xarray()  # 只取 score 这一列（Series）→ DataArray
print(da)

# %% 3. 多维 → 长表 / NumPy
section("3. to_series / to_dataframe / to_numpy")
print(da.to_series())  # 每个维度变回 MultiIndex 的一层；缺的组合是 NaN
print(da.to_series().dropna())  # 去掉 NaN，回到原来的 3 条记录
print(ds.to_dataframe())  # Dataset → DataFrame，每个变量一列
print(da.to_numpy())  # 只要数：底下的 NumPy 数组
print("from_series 和 to_xarray 结果一样:", xr.DataArray.from_series(indexed["score"]).equals(da))

# %% 4. 正常大小的数据：两个班级的成绩
section("4. 成绩长表")
long = make_scores_long()
print(long.head())
print("行数:", len(long))  # 10 人 × 3 科 × 3 次 = 90，缺考 4 条，剩 86 行

score = (
    long.set_index(["student", "subject", "exam"])  # 三列 → 三层索引
    ["score"]  # 取出分数这一列
    .to_xarray()  # 变成三维 DataArray
)
print(score)
print("缺考（NaN）的个数:", int(score.isnull().sum()))
# 各科平均分，顺序：Chinese、English、Math
print("各科平均分:", score.mean(["student", "exam"]).round(1).values)
print(score.sel(student="B02"))  # B02 第 3 次考试全部缺考

# %% 5. 什么时候回到 pandas：表格类的汇总
section("5. 回到 pandas")
back = score.to_series().dropna().astype(int)  # 多维 → 长表，去掉缺考，换回整数
orig = (long.set_index(["student", "subject", "exam"])["score"]
        .sort_index())  # 原来的长表，按索引排好序
print("来回转一圈，数据没变:", back.equals(orig))
table = (long.groupby(["class_name", "subject"])["score"]
         .mean().round(1).unstack())
print(table)  # 按班级、科目求平均，排成一张二维表

# %% 6. 常见坑：稀疏的长表会被 NaN 填满
section("6. 稀疏长表")
n = 2000
sparse = pd.DataFrame({
    "student": [f"S{i:04d}" for i in range(n)],
    # 每个学生只选了一门、各不相同的课
    "course": [f"C{i:04d}" for i in range(n)],
    "score": np.full(n, 80.0),
}).set_index(["student", "course"])["score"]
dense = sparse.to_xarray()
print("长表行数        :", len(sparse))
print("多维数组形状    :", dense.shape)
print("格子数          :", dense.size)
print("NaN 占比        :", f"{float(dense.isnull().mean()):.4f}")
print("多维数组内存（MB）:", round(dense.nbytes / 1e6, 1))
