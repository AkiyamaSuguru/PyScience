# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 9 集：组合数据：concat、merge 与 combine

把几份数据拼成一份：concat 沿一个维度接起来，merge 把不同的变量放在一起，combine_by_coords
看坐标自动排好。两份数据的标签对不齐时，join 参数决定留下哪些。数据是直接写出来的小成绩表。

在本文件夹里运行：
``uv run --with xarray python ep09_combine.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 期中、期末两张小表
import xarray as xr

mid = xr.DataArray(
    [[90, 85], [78, 92]],
    dims=("student", "subject"),
    coords={"student": ["A01", "A02"], "subject": ["Math", "English"]},
    name="score",
)
final = xr.DataArray(
    [[94, 88], [81, 90]],
    dims=("student", "subject"),
    coords={"student": ["A01", "A02"], "subject": ["Math", "English"]},
    name="score",
)
print(mid.to_pandas())

# %% [2] concat 沿一个新的维度
both = xr.concat([mid, final], dim="exam", join="exact")
print(both.dims, both.shape)

# %% [3] 给新维度配上标签
both = both.assign_coords(exam=["mid", "final"])
print(both.sel(student="A01").to_pandas())
print((both.sel(exam="final") - both.sel(exam="mid")).to_pandas())

# %% [4] concat 沿已有的维度
b01 = xr.DataArray(
    [[70, 75]],
    dims=("student", "subject"),
    coords={"student": ["B01"], "subject": ["Math", "English"]},
    name="score",
)
print(xr.concat([mid, b01], dim="student", join="exact").to_pandas())

# %% [5] 科目的顺序不同也不会接错
b01_r = b01.sel(subject=["English", "Math"])
print(b01_r.subject.values)
print(xr.concat([mid, b01_r], dim="student", join="outer").to_pandas())

# %% [6] merge 把不同的变量放在一起
info = xr.Dataset(
    {"class_name": ("student", ["一班", "二班"])},
    coords={"student": ["A01", "A02"]},
)
full = xr.merge([both, info], join="exact")
print(full)

# %% [7] 同名变量不一样，就报错
try:
    xr.merge([mid, final], join="exact", compat="no_conflicts")
except xr.MergeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [8] 换个名字就能放在一起
print(xr.merge([mid.rename("mid"), final.rename("final")], join="exact"))

# %% [9] 名单对不上：期末少了 A02，多了 A03
final2 = xr.DataArray(
    [[94, 88], [66, 71]],
    dims=("student", "subject"),
    coords={"student": ["A01", "A03"], "subject": ["Math", "English"]},
    name="score",
)

# %% [10] outer：两边出现过的都要
print(xr.concat([mid, final2], dim="exam", join="outer").sel(subject="Math").to_pandas())

# %% [11] inner：只要两边都有的
print(xr.concat([mid, final2], dim="exam", join="inner").student.values)

# %% [12] exact：不一样就报错
try:
    xr.concat([mid, final2], dim="exam", join="exact")
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [13] left：以第一份为准
print(xr.concat([mid, final2], dim="exam", join="left").student.values)

# %% [14] 不写 join，会看到提醒
out = xr.concat([mid, final2], dim="exam")

# %% [15] 名单里有还没考过试的学生
roster = xr.Dataset(
    {"class_name": ("student", ["一班", "二班", "一班"])},
    coords={"student": ["A01", "A02", "A09"]},
)
a = xr.merge([mid, roster], join="outer")
b = xr.merge([mid, roster], join="inner")
print(a.student.values, b.student.values)
print(a.score.sel(student="A09").values)

# %% [16] 提前试用将来的默认值
try:
    with xr.set_options(use_new_combine_kwarg_defaults=True):
        xr.concat([mid, final2], dim="exam")
except xr.AlignmentError as e:
    print(f"{type(e).__name__}: {e}")

# %% [17] 只对齐，不拼接
m2, f2 = xr.align(mid, final2, join="outer")
print(m2.sel(subject="Math").values)
print(f2.sel(subject="Math").values)

# %% [18] combine_by_coords：看坐标自动排好
part1 = mid.sel(student=["A01"]).to_dataset()
part2 = mid.sel(student=["A02"]).to_dataset()
auto = xr.combine_by_coords([part2, part1], join="exact")
print(auto.student.values)
print(auto.score.values)

# %% [19] combine_nested：按你摆的格子拼
grid = [[part1, part2]]
print(xr.combine_nested(grid, concat_dim=["exam", "student"], join="exact").sizes)

# %% [20] 常见坑：同一个学生接了两遍
twice = xr.concat([mid, mid.sel(student=["A01"])], dim="student", join="exact")
print(twice.student.values)
print(twice.drop_duplicates("student").student.values)

# %% [21] 练一练
for how in ("outer", "inner", "left"):
    print(how, xr.concat([mid, final2], dim="exam", join=how).sizes["student"])
