# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 41 集：把数据存进文件再读回来：文本、CSV、JSON 与路径

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 41 集：把数据存进文件再读回来：
# 文本、CSV、JSON 与路径
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 文本文件：写
# 把它写进文件。open 的第一个参数，是文件名；第二个是方式，w 是 write，写；第三个，
# 写明编码，用 UTF-8。
# %% [1]
text = """姓名,语文,数学,英语
小明,85,92,78
小红,90,88,95
小刚,72,65,80
小丽,88,91,84
"""

with open("scores.csv", "w", encoding="utf-8") as f:
    n = f.write(text)
print(n)

# a 和 x，各试一次。先在末尾加一个人；再用 x 去新建同名的文件，它拒绝了，说：文件已经存在。
# %% [2]
with open("scores.csv", "a", encoding="utf-8") as f:
    f.write("小华,60,75,70\n")

# open("scores.csv", "x", encoding="utf-8")

# 为了和后面的画面一致，再用 w，把原来的五行重新写一遍：小华，就没有了。
# %% [3]
with open("scores.csv", "w", encoding="utf-8") as f:
    f.write(text)

# 文本文件：读
# 读回来。read，一次全部读出来，得到一个字符串，文件不大的时候，最方便。
# %% [4]
with open("scores.csv", encoding="utf-8") as f:
    content = f.read()
print(content[:12])
print(content == text)

# 只想读一行，用 readline；想把每一行放进一个列表，用 readlines。
# %% [5]
with open("scores.csv", encoding="utf-8") as f:
    first = f.readline()
    rest = f.readlines()
print(repr(first))
print(rest)

# 文件很大，就一行一行地读：把文件对象，直接放进 for 循环。每次只有一行在内存里，几十个
# GB 的文件，也不怕。
# %% [6]
with open("scores.csv", encoding="utf-8") as f:
    for line in f:
        print(repr(line))

# 每一行的末尾，都带着换行符，用第 11 集的 strip，去掉它。再用 split，
# 拆成一格一格。来算一算每个人的平均分。
# %% [7]
with open("scores.csv", encoding="utf-8") as f:
    next(f)
    for line in f:
        name, *marks = line.strip().split(",")
        marks = [int(m) for m in marks]
        print(name, sum(marks) / 3)

# 表格：csv 模块
# 自己用 split 拆，有个问题：如果某一格里面，本来就有逗号呢？比如“北京,海淀”，就会拆错。
# 标准库的 csv 模块，会处理好这些。里面最基本的，是 csv.reader：每一行，
# 变成一个列表。
# %% [8]
import csv

lines = ["名字,地址", '小明,"北京,海淀"']
print(lines[1].split(","))
print(list(csv.reader(lines)))

# 更常用的，是 DictReader：每一行，变成一个字典，表头就是键。用名字取，比记第几列，
# 清楚多了。
# %% [9]
with open("scores.csv", encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
print(rows[0])
print(len(rows))

# 要注意：读出来的，全都是文字，要算，就要自己变成数。newline=""，是 csv
# 模块要求的写法，让它自己处理换行，照着写就好。
# %% [10]
for r in rows:
    print(r["姓名"], int(r["语文"]) + int(r["数学"]) + int(r["英语"]))

# 写表格，用 DictWriter：先告诉它有哪几列，writeheader 写表头，
# writerows 写所有的行。
# %% [11]
totals = []
for r in rows:
    marks = [int(r[k]) for k in ("语文", "数学", "英语")]
    totals.append({"姓名": r["姓名"], "总分": sum(marks)})

with open("totals.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["姓名", "总分"])
    w.writeheader()
    w.writerows(totals)

with open("totals.csv", encoding="utf-8") as f:
    print(f.read())

# 字典和列表：json 模块
# 表格，每一行的样子都一样。可是有的数据，是一层套一层的，比如字典里，还有列表。这时候用
# JSON：几乎所有的语言都认识的一种格式。
# %% [12]
import json

data = {"班级": "一班", "学生": ["小明", "小红"], "交了": True, "备注": None}

text = json.dumps(data, ensure_ascii=False, indent=2)
print(text)

# 去掉 s，就是直接写进文件、从文件读：dump，存下来；load，读回来，和原来一模一样。
# %% [13]
with open("class.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

with open("class.json", encoding="utf-8") as f:
    back = json.load(f)

print(back == data)
print(back["学生"][0])

# 路径：pathlib
# 文件一多，就要分文件夹，要拼路径。标准库的 pathlib，把路径变成一个对象，用斜杠，
# 就能把两段接起来。
# %% [14]
from pathlib import Path

folder = Path("data")
folder.mkdir(exist_ok=True)
p = folder / "note.txt"
print(p)
print(p.name, p.stem, p.suffix, p.exists())

# 只读写一次的小文件，还有更短的写法：write_text 和 read_text，
# 打开、读写、关上，一次做完。
# %% [15]
p.write_text("第一行\n第二行\n", encoding="utf-8")
print(p.read_text(encoding="utf-8").splitlines())
print(sorted(f.name for f in Path(".").glob("*.csv")))

# 深入一层：文件对象
# 深入一层：为什么文件，既能放进 with，又能放进 for？因为它同时遵守两套约定：有
# __enter__ 和 __exit__，是上下文管理器；有 __iter__ 和
# __next__，是迭代器。
# %% [16]
f = open("scores.csv", encoding="utf-8")
print(hasattr(f, "__enter__"), hasattr(f, "__next__"))
f.close()
print(f.closed)

# 还有一件事：文件里，存的其实只有字节。用 rb 打开，看到的就是字节；用文本方式打开，
# Python 帮你多做了一步：按编码，把字节变成文字。
# %% [17]
with open("scores.csv", "rb") as f:
    raw = f.read(6)
print(raw)
print(raw.decode("utf-8"))

# 四个常见坑
# 坑一：用 w 打开，原来的内容，当场就没了，哪怕你一个字都没有写。重要的文件，先复制一份，
# 或者用 x。
# %% [18]
p = Path("diary.txt")
p.write_text("很重要的内容", encoding="utf-8")

with open(p, "w", encoding="utf-8") as f:
    pass

print(repr(p.read_text(encoding="utf-8")))

# 坑二：读了两次，第二次是空的。文件对象记着读到哪里了，已经到了末尾。再读，就重新打开，或者用
# f.seek(0)，回到开头。
# %% [19]
with open("scores.csv", encoding="utf-8") as f:
    a = f.read()
    b = f.read()
    f.seek(0)
    c = f.read()
print(len(a), len(b), len(c))

# 坑三：JSON 的键，只能是字符串。dumps 变成文字，loads 再从文字读回来：整数的键，
# 存进去，读回来，就变成了文字，再用整数去查，就查不到了。
# %% [20]
d = {1: "一", 2: "二"}
back = json.loads(json.dumps(d))
print(back)
print(1 in back, "1" in back)

# 坑四：文件名对，却说找不到。FileNotFoundError，多半是因为当前的文件夹，
# 不是你以为的那个。用 Path.cwd() 看一看，现在到底在哪里。
# %% [21]
# open("score.csv", encoding="utf-8")

# 练一练
# 读，用 DictReader；算，用推导式；存，用 json.dump。
# %% [22]
with open("scores.csv", encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

subjects = ["语文", "数学", "英语"]
avg = {r["姓名"]: round(sum(int(r[s]) for s in subjects) / 3, 1) for r in rows}

with open("average.json", "w", encoding="utf-8") as f:
    json.dump(avg, f, ensure_ascii=False)

print(Path("average.json").read_text(encoding="utf-8"))
