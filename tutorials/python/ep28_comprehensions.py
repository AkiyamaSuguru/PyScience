# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 28 集：一行造出列表、字典与集合：推导式

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 28 集：一行造出列表、字典与集合：推导式
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 从循环到推导式
# 先看熟悉的写法：每个成绩加 5 分，放进一个新列表。
# %% [1]
scores = [85, 42, 92, 58, 78]

new = []
for s in scores:
    new.append(s + 5)
new

# 换成推导式，一行：方括号表示要造一个列表，先写放进去什么，再写从哪里一个个取。结果完全一样。
# %% [2]
[s + 5 for s in scores]

# 加条件：两种 if
# 试一下：42 和 58 不及格，被挡在外面，剩下的三个，加了 5 分。
# %% [3]
[s + 5 for s in scores if s >= 60]

# 还有一种 if，写在前面，配着 else。它不挡掉谁，而是给每一个，选一个结果。第 8 集和第
# 9 集讲过，这叫条件表达式。
# %% [4]
["及格" if s >= 60 else "不及格" for s in scores]

# 造字典和集合
# 外面换成花括号，前面写“键冒号值”，就是字典推导式。名字和成绩两个列表，按位置配成一个字典。
# %% [5]
names = ["小明", "小红", "小刚"]
marks = [85, 92, 78]
{names[i]: marks[i] for i in range(3)}

# 下一集会学 zip，配对更方便。已经有的字典，也可以加工：比如把键和值对调，或者只留下 80
# 分以上的。
# %% [6]
d = {"小明": 85, "小红": 92, "小刚": 78}
print({v: k for k, v in d.items()})
print({k: v for k, v in d.items() if v >= 80})

# 没有冒号的花括号，是集合推导式。比如，一篇短文里，出现了哪些不同长度的词。重复的长度，只留一个。
# %% [7]
text = "the cat and the bird sing"
{len(w) for w in text.split()}

# 两层：表格和摊平
# 第 21 集留下一个问题：怎么造一个三行三列、互不影响的表格？里面的方括号，造一行；外面的循环，
# 重复三次，每次都真的造一行新的。
# %% [8]
grid = [[0] * 3 for i in range(3)]
grid[0][0] = 1
grid

# 反过来，把两层的列表摊平成一层，要写两个 for。顺序和普通的两层循环一样：外面的在前，
# 里面的在后。
# %% [9]
rows = [[1, 2], [3], [4, 5]]
[x for row in rows for x in row]

# 3.15 新增了更短的写法：在前面加一个星号，意思是“把这一行拆开，全部放进来”。和第 20
# 集的星号，是同一个想法。
# %% [10]
[*row for row in rows]

# 两个星号，用来合并好几个字典，后面的盖住前面的。旧版本没有这两种写法，会报语法错误，要写成两个
# for。
# %% [11]
dicts = [{"a": 1, "b": 2}, {"b": 20, "c": 3}]
{**d for d in dicts}

# 深入一层：名字和内存
# 深入一层，第一件事：推导式里的名字，会不会跑到外面？第 9 集讲过，普通的 for
# 循环结束以后，循环变量还在。推导式不一样：里面的 x，不影响外面的 x。
# %% [12]
x = "原来的"
[x * 2 for x in range(3)]
print(x)

# 第二件事：圆括号的版本。它不马上造出全部结果，而是一个“要一个，给一个”的对象，叫生成器。
# %% [13]
g = (n * n for n in range(5))
print(g)
print(sum(g))

# 直接放进函数的括号里时，可以少写一对圆括号。读起来就像一句话：及格的人数，是多少；不及格里面，
# 最高分是多少。
# %% [14]
print(sum(1 for s in scores if s >= 60))
print(max(s for s in scores if s < 60))

# 四个常见坑
# 坑一：把两种 if 的位置写反了。后面的 if，不能跟 else，会报语法错误。要 else，
# 就搬到 for 的前面。
# %% [15]
# [s for s in scores if s >= 60 else 0]

# 坑三：为了副作用写推导式，比如只是想打印。这样会造出一个全是 None 的没用的列表。
# 只是要做事，不要结果，就写普通的 for。
# %% [16]
[print(s) for s in [1, 2]]

# 坑四：以为推导式会改原来的列表。它永远造一个新的，原来的不变。想让原来的名字指向新列表，
# 要自己赋值。
# %% [17]
scores = [85, 42, 92]
[s + 5 for s in scores]
print(scores)
scores = [s + 5 for s in scores]
print(scores)

# 练一练
# 第一步和第二步，可以合成一行：后面的 if，用 endswith 判断；前面用切片，
# 去掉最后四个字符。第三步，换成花括号和冒号。
# %% [18]
files = ["a.csv", "note.txt", "score.csv", "pic.png"]
names = [f[:-4] for f in files if f.endswith(".csv")]
print(names)
print({n: len(n) for n in names})
