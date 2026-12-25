# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 26 集：实战二——两个班级的多次考试成绩分析

三次考试、每次一张“学生 × 科目”的成绩表，再加一张学生名单，整理成一个 Dataset，然后：
    拼接          xr.concat(三张表, dim="exam")
    合并名单      xr.merge([成绩, 名单], join=...)
    加权总分      score.weighted(学分).mean("subject")
    排名          (-total).rank("student")（rank 需要装 bottleneck）
    分班比较      total.groupby("class_name").mean()
    分数段        total.groupby_bins(total, bins=[...])
    进步          total.sel(exam=3) - total.sel(exam=1)
    出图、导出    .plot.line(x="exam", hue="student")、to_dataframe()
缺考记为 NaN，不要当成 0 分。

运行（在本文件所在的文件夹里；rank 需要 bottleneck，出图需要 matplotlib）：
    uv run --with xarray --with bottleneck --with matplotlib python ep26_scores_analysis.py

文件里的 ``# %%`` 把代码分成了几个单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。
只使用模拟数据。
"""

# %% 0. 准备
import shutil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 不弹窗口，直接存成图片
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr
from matplotlib import font_manager
from pyscience_xr_data import SUBJECTS, make_scores_long

OUT = Path("ep26_files")  # 本集写出的文件都放在这个文件夹里
shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir()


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


def use_chinese_font():
    """
    在本机已经装好的字体里，挑一个能显示中文的，设为 matplotlib 的默认字体。

    Parameters
    ----------
    None

    Returns
    -------
    str or None
        选中的字体名；一个都没找到时返回 None（中文会显示成方框）。
    """
    candidates = [
        "Noto Sans CJK SC",
        "Microsoft YaHei",
        "SimHei",
        "PingFang SC",
        "Heiti SC",
        "Source Han Sans SC",
        "WenQuanYi Micro Hei",
    ]
    installed = {f.name for f in font_manager.fontManager.ttflist}
    for name in candidates:
        if name in installed:
            plt.rcParams["font.sans-serif"] = [name] + plt.rcParams["font.sans-serif"]
            plt.rcParams["axes.unicode_minus"] = False
            return name
    return None


def exam_table(long, exam):
    """
    从成绩长表里取出一次考试，变成“学生 × 科目”的 DataArray（模拟每次考试发下来的一张表）。

    Parameters
    ----------
    long : pandas.DataFrame
        make_scores_long() 返回的长表。
    exam : int
        第几次考试，1 到 3。

    Returns
    -------
    xarray.DataArray
        维度 (student, subject)，缺考的位置是 NaN。
    """
    rows = long[long["exam"] == exam]  # 只留这次考试的行
    table = rows.pivot(index="student", columns="subject", values="score")
    return xr.DataArray(table, dims=("student", "subject"), name="score")


use_chinese_font()

# %% 1. 小例子：两名学生、两门课、两次考试
section("1. 小例子")
e1 = xr.DataArray(
    [[80.0, 90.0], [70.0, 60.0]],
    dims=("student", "subject"),
    coords={"student": ["S1", "S2"], "subject": ["Math", "English"]},
)
e2 = xr.DataArray(
    [[85.0, np.nan], [75.0, 65.0]],
    dims=("student", "subject"),
    coords={"student": ["S1", "S2"], "subject": ["Math", "English"]},
)
small = xr.concat([e1, e2], dim=pd.Index([1, 2], name="exam"))  # 新维度 exam，带坐标 1、2
print(small)
credit = xr.DataArray([3.0, 1.0], dims="subject", coords={"subject": ["Math", "English"]})
w = small.weighted(credit).mean("subject")  # 按学分加权，缺考那门不参与
print("加权总分：\n", w.round(2).to_pandas())
print("S1 第 2 次（英语缺考）只算数学：", float(w.sel(student="S1", exam=2)))
print("排名（1 是第一）：\n", (-w).rank("student").to_pandas())

# %% 2. 三次考试的成绩表拼成一个三维数组
section("2. 三次考试拼起来")
long = make_scores_long()
tables = [exam_table(long, k) for k in (1, 2, 3)]
print("三张表的学生数：", [t.sizes["student"] for t in tables])  # 第 3 次 B02 全部缺考，表里没有他
score = xr.concat(tables, dim=pd.Index([1, 2, 3], name="exam"), join="outer")  # 学生取并集
print("拼好以后：", dict(score.sizes), " 科目：", list(score.subject.values))
print("缺考（NaN）个数：", int(score.isnull().sum()))
missing = score.to_series()  # 变成以 (exam, student, subject) 为索引的长表
print("缺考的位置（exam, student, subject）：", missing[missing.isna()].index.tolist())

# %% 3. 合并学生名单
section("3. 合并学生名单")
roster = xr.Dataset(
    {"class_name": ("student", ["A"] * 5 + ["B"] * 6)},
    coords={
        "student": ["A01", "A02", "A03", "A04", "A05", "B01", "B02", "B03", "B04", "B05", "B06"]
    },
)  # B06 是刚转来的学生，还没参加过考试
merged_outer = xr.merge([score.to_dataset(), roster], join="outer")
merged_inner = xr.merge([score.to_dataset(), roster], join="inner")
print(
    "join='outer' 的学生数：",
    merged_outer.sizes["student"],
    " join='inner'：",
    merged_inner.sizes["student"],
)
print(
    "outer 里 B06 的成绩全是 NaN：", bool(merged_outer["score"].sel(student="B06").isnull().all())
)
ds = merged_inner.set_coords("class_name")  # 只分析参加过考试的学生，班级当作坐标
credits = xr.DataArray(
    [4, 5, 3], dims="subject", coords={"subject": ["Chinese", "Math", "English"]}
)
ds = ds.assign_coords(credit=credits.sel(subject=ds.subject))  # 学分：语文 4、数学 5、英语 3
print(ds)

# %% 4. 加权总分
section("4. 加权总分")
ds["total"] = ds["score"].weighted(ds["credit"]).mean("subject")
ds["total"].attrs = {"units": "分", "long_name": "学分加权平均分"}
print(ds["total"].round(1).to_pandas())
a03 = ds["score"].sel(student="A03", exam=2)  # 语文、英语有分，数学缺考
by_hand = (a03.sel(subject="Chinese") * 4 + a03.sel(subject="English") * 3) / (4 + 3)
print(
    "A03 第 2 次（数学缺考）：",
    round(float(ds["total"].sel(student="A03", exam=2)), 2),
    " 手算（语文、英语按 4:3）：",
    round(float(by_hand), 2),
)
print("B02 第 3 次（全部缺考）：", float(ds["total"].sel(student="B02", exam=3)))

# %% 5. 排名
section("5. 排名")
ds["rank"] = (-ds["total"]).rank("student")  # 分数越高名次越小，所以先取负号
print(ds["rank"].to_pandas())
top = ds["total"].sel(exam=3).idxmax("student")
print("第 3 次考试第一名：", str(top.values), round(float(ds["total"].sel(exam=3).max()), 1))

# 变体：百分位排名，pct=True 时名次变成 0 到 1 之间的比例（1 表示最高分）
pct = ds["total"].rank("student", pct=True)
print(
    "第 3 次 B04 的百分位：",
    float(pct.sel(student="B04", exam=3)),
    " B05：",
    round(float(pct.sel(student="B05", exam=3)), 3),
)

# %% 6. 按班级比较、分数段
section("6. 按班级比较")
by_class = ds["total"].groupby("class_name").mean()
print(by_class.round(2).to_pandas())
bins = [0, 60, 70, 80, 90, 100]
t3 = ds["total"].sel(exam=3)
counts = t3.groupby_bins(t3, bins).count()
counts = counts.fillna(0).astype(int)  # 没有人的分数段 count 出来是 NaN，换成 0
print(
    "第 3 次考试各分数段人数：",
    dict(zip([str(b) for b in counts.total_bins.values], counts.values.tolist())),
)

# 变体：按班级、按科目比较（score 本身就有 subject 维度）
by_class_subject = ds["score"].sel(exam=3).groupby("class_name").mean()
print("第 3 次各班各科平均：\n", by_class_subject.round(1).to_pandas())

# %% 7. 进步
section("7. 进步")
progress = ds["total"].sel(exam=3) - ds["total"].sel(exam=1)
print(progress.round(1).to_pandas())
print("进步最多：", str(progress.idxmax("student").values), round(float(progress.max()), 1))

# 变体：各科的平均进步
diff = ds["score"].sel(exam=3) - ds["score"].sel(exam=1)
subject_progress = diff.mean("student")
print("各科平均进步：", subject_progress.round(2).to_pandas().to_dict())

# %% 8. 出图和导出
section("8. 出图和导出")
fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
groups = ds["total"].groupby("class_name")
for ax, (cls, group) in zip(axes, groups):
    group.plot.line(x="exam", hue="student", marker="o", ax=ax)
    ax.set_title(f"{cls} 班")
    ax.set_xticks([1, 2, 3])
plt.tight_layout()
plt.savefig(OUT / "progress.png", dpi=150)
plt.close("all")
table = ds[["total", "rank"]].to_dataframe()
table.to_csv(OUT / "total_rank.csv")
print("导出的表格前 3 行：\n", table.head(3).round(1))
print("表格行数：", len(table))

# %% 8b. 对照：用 pandas 算加权总分
section("8b. pandas 对照")
df = long.assign(credit=long["subject"].map(SUBJECTS))  # 每行加上这门课的学分
df["weighted"] = df["score"] * df["credit"]
cols = ["weighted", "credit"]
sums = df.groupby(["exam", "student"])[cols].sum()
sums["total"] = sums["weighted"] / sums["credit"]
print("pandas 结果的行数：", len(sums), "（B02 第 3 次没有行，不是 NaN）")
xr_total = ds["total"].to_series().dropna()
print("和 xarray 的 total 最大差：", float((sums["total"] - xr_total).abs().max()))

# %% 9. 常见坑
section("9. 常见坑")
# 坑 1：把缺考当成 0 分
as_zero = ds["score"].fillna(0).weighted(ds["credit"]).mean("subject")
print(
    "坑 1 B02 第 3 次：NaN 时",
    float(ds["total"].sel(student="B02", exam=3)),
    " 当成 0 分时",
    float(as_zero.sel(student="B02", exam=3)),
)
print(
    "    B 班第 3 次平均：正确",
    round(float(by_class.sel(class_name="B", exam=3)), 2),
    " 当成 0 分",
    round(float(as_zero.groupby("class_name").mean().sel(class_name="B", exam=3)), 2),
)
# 坑 2：rank 默认从小到大
print(
    "坑 2 不取负号，第 3 次 B05 的名次：",
    float(ds["total"].rank("student").sel(student="B05", exam=3)),
    " 取负号后：",
    float(ds["rank"].sel(student="B05", exam=3)),
)
# 坑 3：名单对不上时用 join="exact" 会直接报错
try:
    xr.merge([score.to_dataset(), roster], join="exact")
except ValueError as err:
    print("坑 3", type(err).__name__ + ":", str(err).splitlines()[0][:70])
# 坑 4：concat 时没给 exam 坐标
bare = xr.concat(tables, dim="exam", join="outer")
print("坑 4 没给坐标时 exam 的坐标：", "exam" in bare.coords)
picked = bare.sel(exam=1)  # 没有坐标时，sel 把 1 当成位置：拿到的是第 2 次考试！
print(
    "    bare.sel(exam=1) 等于第 1 次考试吗？",
    bool(picked.equals(tables[0].reindex(student=bare.student))),
    " 等于第 2 次吗？",
    bool(picked.equals(tables[1].reindex(student=bare.student))),
)
