# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 27 集：结构化数组与掩码数组：NumPy 的边界

本集讲结构化数组与掩码数组：普通数组混放文字和数字时全部变成字符串；
用结构化 dtype（字段名 + 类型）存学生的姓名、班级和三科成绩，按字段取值、筛选、求和、按字段排序；
字段是视图；从 CSV 文件读成结构化数组；按班级求平均（循环写法和 np.unique + np.bincount 写法）；
用掩码数组标出缺考，求平均时自动跳过；masked_invalid、二维掩码数组、filled 和 compressed；
转成普通数组会丢掉掩码；np.char.chararray 在 NumPy 2.5 起已弃用。

运行：在本文件夹里 ``uv run --with numpy python ep27_structured_masked.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 普通数组混放文字和数字
import numpy as np

a = np.array([["Ann", 85], ["Bob", 92]])
print(a)
print(a.dtype)

# %% [2] 结构化 dtype：每个字段一个名字和类型
dt = np.dtype(
    [
        ("name", "U6"),
        ("cls", "U1"),
        ("math", "i4"),
        ("phys", "i4"),
        ("chem", "i4"),
    ]
)
print(dt.names)
print(dt.itemsize)

# %% [3] 建立结构化数组：5 名学生
s = np.array(
    [
        ("Ann", "A", 85, 92, 78),
        ("Bob", "B", 72, 65, 88),
        ("Cara", "A", 90, 81, 95),
        ("Dan", "B", 58, 74, 69),
        ("Eve", "A", 77, 88, 84),
    ],
    dtype=dt,
)
print(s.shape)
print(s[:2])

# %% [4] 先建空表，再按字段填
t = np.zeros(3, dtype=dt)
print(t[0])
t["name"] = ["Fay", "Gus", "Hal"]
t["math"] = [66, 79, 93]
print(t[["name", "math"]])

# %% [5] 按字段取值
print(s["name"])
print(s["math"])
print(s["math"].mean())

# %% [6] 取一条记录和几个字段
print(s[0])
print(s[0]["name"], s[0]["math"])
print(s[["name", "math"]][:2])

# %% [7] 按条件筛选
print(s[s["cls"] == "A"]["name"])
print(s["name"][s["math"] >= 80])

# %% [8] 三科总分
total = s["math"] + s["phys"] + s["chem"]
print(total)
print(s["name"][total.argmax()])

# %% [9] 按字段排序：order 参数
print(np.sort(s, order="math")["name"])
print(np.sort(s, order="math")["name"][::-1])
by2 = np.sort(s, order=["cls", "math"])
print(by2["name"])
print(by2["cls"])
print(by2["math"])

# %% [10] 字段是视图
m = s["math"]
m[3] = 60
print(s[3])
print(np.shares_memory(m, s))

# %% [11] 不存在的字段
try:
    s["bio"]
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [12] 从 CSV 文件读成结构化数组
with open("students.csv", "w", encoding="utf-8") as f:
    f.write("name,cls,math\n")
    f.write("Ann,A,85\n")
    f.write("Bob,B,72\n")
with open("students.csv", encoding="utf-8") as f:
    print(f.read())
r = np.genfromtxt(
    "students.csv", delimiter=",", names=True, dtype=None, encoding="utf-8"
)
print(r.dtype.names)
print(r["math"])

# %% [13] 按班级求平均：NumPy 写法
for c in ["A", "B"]:
    print(c, s["math"][s["cls"] == c].mean())

# %% [14] 不写循环：unique + bincount
cls_names, idx = np.unique(s["cls"], return_inverse=True)
print(cls_names, idx)
total = np.bincount(idx, weights=s["math"])
count = np.bincount(idx)
print(total, count)
print(total / count)

# %% [15] 缺考记成 -1：平均分错了
x = np.array([85, -1, 90, 58, -1])
print(x.mean())

# %% [16] 掩码数组：标出无效的位置
mx = np.ma.masked_array(x, mask=(x == -1))
print(mx)
print(mx.mean().round(2))
print(mx.count())

# %% [17] nan 当缺失值：masked_invalid
y = np.array([85, np.nan, 90, 58, np.nan])
my = np.ma.masked_invalid(y)
print(my)
print(my.mean().round(2), np.nanmean(y).round(2))

# %% [18] 二维成绩表：按科、按人求平均
g = np.array(
    [
        [85, 92, 78],
        [72, -1, 88],
        [90, 81, 95],
        [-1, 74, 69],
        [77, 88, -1],
    ]
)
gm = np.ma.masked_equal(g, -1)
print(gm.mean(axis=0))
print(gm.mean(axis=1).round(1))
print(gm.count(axis=0))

# %% [19] 掩码数组的运算：无效会传下去
two = gm[:, 0] + gm[:, 1]
print(two)
print(gm[1] * 2)

# %% [20] filled、compressed 和 mask
print(gm[1])
print(gm.mask[1])
print(gm.filled(0)[1])
print(gm[:, 1].compressed())

# %% [21] 转成普通数组会丢掉掩码
print(np.asarray(mx))
print(np.asarray(mx).mean())
print(mx.filled(0).mean())

# %% [22] np.char.chararray 已弃用
c = np.char.chararray((2,), itemsize=3)

# %% [23] 练一练：先想结果，再运行
a = np.array([3, 0, 5, 0, 7])
p = np.ma.masked_equal(a, 0)
print(p.sum(), p.mean(), p.count())
