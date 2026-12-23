# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 9 集：组合数据 —— concat、merge 与 combine

    xr.concat：把几份同样的东西沿一个维度接起来（新维度或已有维度）
    xr.merge：把不同的变量放进同一个 Dataset
    xr.combine_by_coords：看坐标自动决定怎么拼
组合时 xarray 按标签对齐。标签对不上时，结果由 join 决定；
xarray 正在把 join 的默认值从 "outer" 改成 "exact"，所以本集都把 join 显式写出来。

本集先用两个学生、两门课的小成绩表演示，
再换成两个班 10 名学生、3 门课、3 次考试的模拟成绩。

运行（在本文件所在的文件夹里）：
    uv run --with xarray python ep09_combine.py
或者装好 xarray 之后：
    python ep09_combine.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import warnings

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


# %% 1. 小成绩表：期中、期末各一张
section("1. 小成绩表")
coords = {"student": ["A01", "A02"], "subject": ["Math", "English"]}
mid = xr.DataArray([[90, 85], [78, 88]], dims=("student", "subject"), coords=coords, name="score")
final = xr.DataArray([[95, 80], [82, 91]], dims=("student", "subject"), coords=coords, name="score")
print(mid.values)
print(final.values)

# %% 2. concat：沿新维度 exam 接起来
section("2. concat 新维度")
both = xr.concat([mid, final], dim="exam", join="exact")  # 两份坐标完全一样，用 exact
both = both.assign_coords(exam=["mid", "final"])  # 给新维度配上标签
print(both)

# %% 3. concat：沿已有维度 student 接起来
section("3. concat 已有维度")
b01 = xr.DataArray([[70, 75]], dims=("student", "subject"),
                   coords={"student": ["B01"], "subject": ["Math", "English"]}, name="score")
more = xr.concat([mid, b01], dim="student", join="exact")  # 学生 2 个 + 1 个 = 3 个
print(more.student.values)
print(more.values)

# %% 4. merge：把不同的变量放进同一个 Dataset
section("4. merge")
info = xr.Dataset({"class_name": ("student", ["A", "A"])}, coords={"student": ["A01", "A02"]})
merged = xr.merge([both.to_dataset(), info], join="exact", compat="no_conflicts")
print(merged)

# %% 5. 名单对不上：join 决定结果
section("5. join")
final2 = final.assign_coords(student=["A01", "A03"])  # 期末名单里没有 A02，多了 A03
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    r = xr.concat([mid, final2], dim="exam")  # 不写 join：现在默认 outer，并给出 FutureWarning
print("不写 join 的学生:", r.student.values)
print(r.values)
print("警告:", caught[0].category.__name__, "——", str(caught[0].message).split(".")[0])
print('join="inner" 的学生:', xr.concat([mid, final2], dim="exam", join="inner").student.values)
try:
    xr.concat([mid, final2], dim="exam", join="exact")
except ValueError as err:  # AlignmentError 是 ValueError 的子类
    print('join="exact":', type(err).__name__)

# %% 6. 换成正常大小的数据：两个班的成绩
section("6. 两个班的成绩")
df = make_scores_long()  # 长表：student, class_name, subject, exam, score
cls_a = df[df.class_name == "A"].set_index(["student", "subject", "exam"])[["score"]].to_xarray()
cls_b = df[df.class_name == "B"].set_index(["student", "subject", "exam"])[["score"]].to_xarray()
print("A 班:", dict(cls_a.sizes), " B 班:", dict(cls_b.sizes))
scores = xr.concat([cls_a, cls_b], dim="student", join="exact")  # 沿 student 接起来
print("concat:", dict(scores.sizes))
auto = xr.combine_by_coords([cls_b, cls_a], join="exact")  # 顺序给反了也没关系
print("combine_by_coords 的学生顺序:", auto.student.values)
print("两种结果相等:", auto.equals(scores))
info = df.drop_duplicates("student").set_index("student")[["class_name"]].to_xarray()
full = xr.merge([scores, info], join="exact", compat="no_conflicts")
print(full)
print("各班平均分:", full.score.groupby(full.class_name).mean(...).round(1).values)
