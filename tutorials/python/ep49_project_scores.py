# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 49 集：实战一：学生成绩管理小程序

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 49 集：实战一：学生成绩管理小程序
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 第一步：看数据，读进来
# 新建一个文件，scores.csv。第一行是表头：姓名、班级，和三门课；下面，每行一个学生。
# 文件 `scores.csv`：
# ```text
# 姓名,班级,语文,数学,英语
# 小明,一班,85,92,78
# 小红,一班,90,88,95
# 小刚,一班,72,65,80
# 小丽,二班,88,91,84
# 小华,二班,95,97,93
# 小军,一班,60,55,71
# 小芳,二班,78,,82
# 小强,二班,66,70,58
# 小梅,一班,91,84,88
# 小龙,二班,八十,75,69
# 小雪,一班,83,90,87
# 小虎,二班,54,61,49
# ```
# 读进来。DictReader，把每一行变成一个字典，表头就是键。一共 12 行，每一格，
# 都是文字。
# %% [1]
# 数据文件在 ep49_files 文件夹里，先进入那个文件夹
import os
from pathlib import Path

os.chdir(Path(__file__).parent / "ep49_files")

import csv

with open("scores.csv", encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

print(len(rows))
print(rows[0])

# 第二步：一个学生用什么装
# 数据类，第 36 集讲过，写上有哪些数据就行：名字、班级；三门成绩，放在一个字典里，科目是键，
# 以后加一门课，不用改这个类。
# %% [2]
from dataclasses import dataclass

@dataclass
class Student:
    name: str
    cls: str
    marks: dict

    @property
    def total(self):
        return sum(m for m in self.marks.values() if m is not None)

    @property
    def average(self):
        return self.total / len(self.marks)

# 先造一个学生，试一试。每写好一小块，就马上试，不要等全部写完。
# %% [3]
s = Student("小明", "一班", {"语文": 85, "数学": 92, "英语": 78})
print(s.total, s.average)

# 第三步：变成数字，处理错误
# 写一个函数，把一行文字，变成一个学生。三门课，一门一门地看；空的，记成 None，表示缺考；
# 不空的，用 int 变成数字。
# %% [4]
subjects = ["语文", "数学", "英语"]

def parse(row):
    marks = {}
    for sub in subjects:
        text = row[sub].strip()
        marks[sub] = int(text) if text else None
    return Student(row["姓名"], row["班级"], marks)

parse(rows[0])

# 遇到“八十”，int 会抛出 ValueError，不能让整个程序停住，也不能装作没看见。
# 办法是：接住它，记在一张错误清单里，接着处理下一个。
# %% [5]
students, errors = [], []
for i, row in enumerate(rows, start=2):
    try:
        students.append(parse(row))
    except ValueError as e:
        errors.append(f"第 {i} 行 {row["姓名"]}：{e}")

print(len(students), "个学生")
print(errors)

# 知道了错在哪里，就去改源头。这里我们替他改好，再读一次。真实的工作里，应该去问录成绩的人，
# 不能自己猜。
# %% [6]
rows[9]["语文"] = "80"
students.append(parse(rows[9]))
print(len(students), students[-1].name, students[-1].total)

# 第四步：排名，按班级统计
# 排名次：按总分，从高到低；总分一样，按语文。key 返回一个元组，前面加负号，就是从高到低，第
# 20 集的办法。
# %% [7]
ranked = sorted(students, key=lambda s: (-s.total, -s.marks["语文"]))
for s in ranked[:5]:
    print(s.name, s.total)

# 并列怎么算？名次，等于“比我高的有几个人，再加一”。一样高的，比他们高的人数一样，
# 名次自然就一样。
# %% [8]
def rank(s):
    return 1 + sum(1 for t in students if t.total > s.total)

print([(s.name, rank(s)) for s in ranked[:5]])

# 按班级分组：defaultdict(list)，同一个班的，放进同一个列表；
# 再算每个班、每门课的平均分。缺考的，这里不算进去。
# %% [9]
from collections import defaultdict

by_class = defaultdict(list)
for s in students:
    by_class[s.cls].append(s)

for cls, group in sorted(by_class.items()):
    for sub in subjects:
        got = [s.marks[sub] for s in group if s.marks[sub] is not None]
        print(cls, sub, f"{sum(got) / len(got):.1f}")

# 统计等级：平均分 90 以上优秀，80 以上良好，60 以上及格。用第 27 集的二分查找，
# 或者几个 if，都可以；Counter，数出每个等级有几个人。
# %% [10]
from collections import Counter

def level(s):
    if s.average >= 90:
        return "优秀"
    if s.average >= 80:
        return "良好"
    if s.average >= 60:
        return "及格"
    return "不及格"

count = Counter(level(s) for s in students)
count

# 第五步：打印成绩单
# 打印一张对齐的成绩单，先写一个函数，把一个学生，变成一行字。f-string 里，冒号后面，
# 大于号加 5，表示占 5 格，靠右；缺考的，打印一个横线。
# %% [11]
def line(s):
    cells = ["  -- " if m is None else f"{m:>5}" for m in s.marks.values()]
    marks = " ".join(cells)
    return f"{rank(s):>3}   {s.name}  {s.cls} {marks} {s.total:>6}  {level(s)}"

line(ranked[0])

# 然后，先打印表头，再一行一行地打印。看，一份乱糟糟的数据，变成了一张清楚的成绩单！一个汉字，
# 占两格的宽度，这里名字都是两个字，所以刚好对齐。
# %% [12]
print("名次  姓名  班级   语文  数学  英语   总分  等级")
for s in ranked:
    print(line(s))

# 第六步：存起来，读回来检查
# 最后，把结果存成 JSON，给别的程序用。JSON 不认识我们自己的类，先把每个学生，
# 变成一个字典。
# %% [13]
import json

result = [{"名次": rank(s), "姓名": s.name, "总分": s.total} for s in ranked]
with open("result.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

# 存完以后，马上读回来，和原来的比一比。一样，才能放心。
# %% [14]
with open("result.json", encoding="utf-8") as f:
    back = json.load(f)
print(back == result)
print(back[0])

# 练一练
# 每门课，先去掉缺考的人，再用 max，按这门课的分数来比。
# %% [15]
for sub in subjects:
    took = [s for s in students if s.marks[sub] is not None]
    best = max(took, key=lambda s: s.marks[sub])
    print(sub, best.name, best.marks[sub])
