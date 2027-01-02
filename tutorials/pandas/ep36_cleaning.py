# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 36 集：实战一：清理一份乱七八糟的成绩单

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 36 集：实战一：清理一份乱七八糟的成绩单
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 片头
# 老师发来一份成绩单，八行，六列。看着不多，毛病却有十一种。直接求平均？会报错，或者，更糟糕，
# 得到一个错的数。
# 文件 `成绩单.csv`：
# ```text
# 姓名,班 级,语文,数学,英语,登记日期
#  小明,1班,88,92,79,2026-01-05
# 小红,一班,92分,85,,2026/1/6
# 小刚,二班,75,缺考,66,2026-01-05
# 小丽,2班,80,780,88,2026-01-07
# 小明,一班,88,92,79,2026-01-05
# 小华 ,三班,95,96,94,2026-01-06
# 小军,3班,-1,72,70,2026-01-08
# 小美,二班,,81,９０,2026-01-08
# ```
# 第一步：只看，不改
# 先把文件写出来，这样你可以跟着做。用的是第 11 集的办法，Path，加 write_text。
# %% [1]
from pathlib import Path

text = """姓名,班 级,语文,数学,英语,登记日期
 小明,1班,88,92,79,2026-01-05
小红,一班,92分,85,,2026/1/6
小刚,二班,75,缺考,66,2026-01-05
小丽,2班,80,780,88,2026-01-07
小明,一班,88,92,79,2026-01-05
小华 ,三班,95,96,94,2026-01-06
小军,3班,-1,72,70,2026-01-08
小美,二班,,81,９０,2026-01-08
"""
Path("成绩单.csv").write_text(text, encoding="utf-8")

# 读进来，起名叫 raw，原始的。有一条规矩：原始文件，永远不改；读进来的 raw，也不改。这样，
# 哪一步错了，随时可以从头再来。
# %% [2]
import pandas as pd
raw = pd.read_csv("成绩单.csv")
raw

# 再看每列的情况，用 info。三科成绩，应该是数字，现在全是文字，说明里面，
# 一定混进了不是数字的东西。
# %% [3]
raw.info()

# 有的毛病，眼睛看不出来，要用代码照一照。columns.tolist()，列名里，
# “班”和“级”中间，有一个空格；姓名的列表，小明前面，小华后面，也有空格。
# %% [4]
print(raw.columns.tolist())
print(raw["姓名"].tolist())
print(raw["班 级"].value_counts().index.tolist())

# 第二步：修文字，去重复
# 先修列名，rename，改成“班级”。再修姓名，str.strip()，去掉两头的空格。班级，
# 用 replace，写一个对照的字典，把数字的写法，统一成汉字。
# %% [5]
df = raw.rename(columns={"班 级": "班级"})
df["姓名"] = df["姓名"].str.strip()
df["班级"] = df["班级"].replace(
    {"1班": "一班", "2班": "二班", "3班": "三班"})
df["班级"].value_counts()

# 先看看重复的是哪些，keep=False，是把重复的，全都列出来。两行，一模一样，是登记了两次。
# %% [6]
df[df.duplicated(keep=False)]

# 去掉一个。核对：八行，变成七行，正好少了一行。
# %% [7]
df = df.drop_duplicates(ignore_index=True)
print(len(raw), len(df))

# 第三步：修数字
# 现在修数字，最容易出错的一步。最省事的写法，是 pd.to_numeric，加上
# errors="coerce"，读不懂的，全变成缺失值。但是，先别急着用，看看哪些值，
# 会被它变没了。
# %% [8]
subs = ["语文", "数学", "英语"]
for c in subs:
    bad = pd.to_numeric(df[c], errors="coerce").isna()
    print(c, df.loc[bad & df[c].notna(), c].tolist())

# 所以，先把它们变成读得懂的样子。str.normalize("NFKC")，normalize
# 是“规范化”，它把全角的字符，换成普通的；再把“分”字去掉；最后才转换。
# %% [9]
for c in subs:
    s = df[c].str.normalize("NFKC").str.replace("分", "")
    df[c] = pd.to_numeric(s, errors="coerce")
df

# 再看范围。满分 100，不在 0 到 100 之间的，挑出来。melt，先变成长表，第 27
# 集学过，这样，三科可以一起查。
# %% [10]
long = df.melt(id_vars="姓名", value_vars=subs,
               var_name="科目", value_name="分数")
long[(long["分数"] < 0) | (long["分数"] > 100)]

# 把决定，写成代码。where，满足条件的留下，不满足的，变成缺失值，负 1 就没了。
# 旁边写上注释，说明为什么这么改。以后别人看到，才知道这个 78，是从哪来的。
# %% [11]
# 问过老师：780 是 78 多打了一个 0
df.loc[df["姓名"] == "小丽", "数学"] = 78
# 问过老师：-1 表示缺考
df["语文"] = df["语文"].where(df["语文"] >= 0)
df[subs].describe().loc[["min", "max"]]

# 第四步：修日期，处理缺失
# 日期，有两种写法，用 format="mixed"，一个一个地认。2026/1/6，年在最前面，
# 不会有歧义，所以可以放心。
# %% [12]
df["登记日期"] = pd.to_datetime(df["登记日期"], format="mixed")
print(df["登记日期"].dtype)
print(df["登记日期"].min(), df["登记日期"].max())

# 缺失值，数一数，每科缺几个。要不要用 fillna 填上？想一想：缺考，填 0？平均分会被拉低，
# 不公平；填平均？等于凭空给了一个成绩。所以，这里不填，留着缺失。
# %% [13]
df[subs].isna().sum()

# 求平均的时候，mean 会自动跳过缺失的。但是，要让看表的人知道，所以，再加一列，缺了几科。
# %% [14]
df["平均"] = df[subs].mean(axis=1).round(1)
df["缺几科"] = df[subs].isna().sum(axis=1)
df

# 第五步：核对，写成流程
# 最后的核对，不要靠眼睛，写成规则，让电脑查。用 Python 的 assert，
# 意思是“我断定”：后面的条件，如果是真的，什么都不发生；如果是假的，就报错，停下来。
# %% [15]
assert df["姓名"].is_unique
assert df["班级"].isin(["一班", "二班", "三班"]).all()
assert df[subs].min().min() >= 0
assert df[subs].max().max() <= 100
print("全部通过")

# 如果不满足，是什么样子？故意写一条错的，说有八个人。逗号后面，是报错的时候，要说的话。
# %% [16]
# assert len(df) == 8, "人数不对，应该是 8 个人"

# 第一个，修文字。assign，一次改两列，原来的表不动。
# %% [17]
def fix_text(t):
    names = {"1班": "一班", "2班": "二班", "3班": "三班"}
    t = t.rename(columns={"班 级": "班级"})
    return t.assign(
        姓名=t["姓名"].str.strip(),
        班级=t["班级"].replace(names),
    )

# 第二个，修数字。三科，做同样的事：规范化，去掉“分”，转成数字，不在 0 到 100 之间的，
# 先一律当作缺失，以后再去问。
# %% [18]
def fix_scores(t):
    t = t.copy()
    for c in ["语文", "数学", "英语"]:
        s = t[c].str.normalize("NFKC").str.replace("分", "")
        x = pd.to_numeric(s, errors="coerce")
        t[c] = x.where(x.between(0, 100))
    return t

# 再用 pipe，把它们接起来，第 20 集学过。从上往下读，就是整个清理的过程：读进来，修文字，
# 去重复，修数字，修日期。
# %% [19]
clean = (
    pd.read_csv("成绩单.csv")
    .pipe(fix_text)
    .drop_duplicates(ignore_index=True)
    .pipe(fix_scores)
    .assign(登记日期=lambda t: pd.to_datetime(t["登记日期"],
                                          format="mixed"))
)
clean

# 别忘了，问过老师的那一处，也要写进去。和刚才一步一步改出来的表，比一比，equals，完全一样。
# %% [20]
clean.loc[clean["姓名"] == "小丽", "数学"] = 78
print(clean.equals(df[clean.columns]))

# 最后，导出成 Excel，交给老师。另存一个新名字，不要盖掉原来的文件。
# %% [21]
clean.to_excel("成绩单_干净.xlsx", index=False)
pd.read_excel("成绩单_干净.xlsx").head(3)

# 练一练
# 第一题，分组，选三列，求平均。
# %% [22]
clean.groupby("班级")[subs].mean().round(1)

# 第二题，把日期，归到月份，第 32 集的 to_period，再看，是不是都等于 2026 年
# 1 月。
# %% [23]
month = clean["登记日期"].dt.to_period("M")
assert (month == "2026-01").all()
print("通过")
