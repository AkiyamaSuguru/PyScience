# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 20 集：元组：不能改的序列，与一次拆开多个值（解包）

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 20 集：元组：不能改的序列，
# 与一次拆开多个值（解包）
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 造元组：起作用的是逗号
# 元组用圆括号来写，取元素、切片、len、in，都和列表一样。
# %% [1]
city = ("上海", 8.5, "多云")
print(city[0], city[-1])
print(len(city), "上海" in city)

# 唯一的区别是不能改。换掉一个，报错；也没有 append、remove 这些方法。
# 它自己的方法只有两个。
# %% [2]
# city[1] = 9.0

# index，问一个东西在第几个位置，从 0 数起；count，数一数，某个东西出现了几次。
# 这两个，列表也有，用法一样。
# %% [3]
marks = (85, 92, 85, 78)
print(marks.index(92))
print(marks.count(85))

# 注意一个细节：真正造出元组的，是逗号，不是括号。不写括号，也是元组；一个数字加括号，
# 只是普通的括号，结果还是整数；只有一个元素的元组，后面必须带一个逗号。
# %% [4]
print(type((1, 2)), type(1))
point = 3, 5
print(point)
print(type((1)), type((1,)))

# 空元组比较特别，只写一对圆括号。tuple 可以把别的东西，一个个取出来，放进元组。
# %% [5]
print(())
print(tuple("abc"))
print(tuple([1, 2, 3]))

# 解包：一次拆开几个值
# 第 4 集用过多重赋值，它的背后就是元组。右边把几个值打包成一个元组，左边再一个个拆开，
# 贴上名字，这叫“解包”。
# %% [6]
t = 3, 5
x, y = t
print(x, y)

# 所以交换两个名字，一行就够了：右边先打包，再拆给左边。
# %% [7]
x, y = y, x
print(x, y)

# 循环里也能直接解包。每一条记录是一个元组，取出来的时候，马上拆成城市和气温两个名字，
# 代码读起来很清楚。
# %% [8]
records = [("上海", 8.5), ("北京", -3.0), ("广州", 18.2)]
for city, temp in records:
    print(f"{city}：{temp} 度")

# 想要编号，就加上第 9 集的 enumerate。它每次交出一个编号，和一条记录；
# 记录自己又是一个元组，所以套一层括号，一起拆开。
# %% [9]
for i, (city, temp) in enumerate(records, start=1):
    print(i, city, temp)

# 不只是元组，列表、字符串，凡是能一个个取出来的，都可以解包。嵌套的也行，按照同样的形状写就好。
# %% [10]
a, b, c = "xyz"
print(a, b, c)
name, (year, month) = ["小明", (2001, 5)]
print(name, year, month)

# 个数必须对得上。三个值，两个名字，就报 ValueError：太多了，要的是两个，来了三个。
# %% [11]
# a, b = 1, 2, 3

# 不知道有多少个，就用星号。first 拿第一个，last 拿最后一个，中间剩下的全部，
# 放进一个列表，交给 middle。
# %% [12]
first, *middle, last = [1, 2, 3, 4, 5]
print(first, middle, last)

# 同样的办法，还可以取出第一个和其余的，用来处理一行数据特别方便：第一个是名字，
# 后面有几门成绩都行。
# %% [13]
line = "小明,80,90,85"
name, *marks = line.split(",")
print(name, marks)

# 这个星号，和第 14 集函数里的星号，是同一个想法：收集多余的。没有多余的，就得到一个空列表。
# 有些值不想要，习惯上用一个下划线来接，表示“这个我不用”。
# %% [14]
first, *rest = [1]
print(first, rest)
_, temp = ("上海", 8.5)
print(temp)

# 函数返回几个值，接的时候也是解包。比如第 6 集的 divmod，交出的就是一个元组。
# %% [15]
q, r = divmod(17, 5)
print(q, r)

# 比大小，与多条件排序
# 元组可以比大小，规则像比较两个单词：先比第一个，分出大小就结束；一样，再比第二个，依次往后。
# %% [16]
print((1, 9) < (2, 0))
print((1, 2) < (1, 3))

# key 函数返回一个元组：第一个是负的成绩，成绩越高，负数越小，就排在越前面；第二个是名字，
# 成绩一样的时候，才会用到它。
# %% [17]
students = [("Tom", 85), ("Lucy", 92),
            ("Jack", 92), ("Amy", 78)]
sorted(students, key=lambda s: (-s[1], s[0]))

# 深入一层：不能改，带来了什么
# 第一个好处：省空间。列表要准备随时变长，除了格子，还要记住预留了多少；元组长度固定，不用这些。
# 同样三个元素，元组更小。
# %% [18]
import sys

print(sys.getsizeof([1, 2, 3]))
print(sys.getsizeof((1, 2, 3)))

# 第三个好处：可以当字典的键。要当键，一个对象必须“可哈希”。hash 函数，
# 把一个对象算成一个整数；内容一样，算出来就一样。能算的才能当键，原因第 24 集细讲。
# %% [19]
print(hash((1, 2)) == hash((1, 2)))
print(hash("abc") == hash("abc"))

# 列表就不能算，因为它会变。内容一变，算出来的数也要变，就再也找不到了。所以 Python
# 干脆不让算，报错 unhashable，意思是“不可哈希”。
# %% [20]
# hash([1, 2])

# 那么，元组里面装着一个列表呢？元组自己不能改，可是里面的列表能改，第 5 集讲过。
# 所以它也不能算。只有里面装的全都不能改，这个元组才可哈希。
# %% [21]
# hash((1, [2, 3]))

# 三个常见坑
# 坑一：忘了逗号。想要只有一个元素的元组，写成了括号加 1，得到的是整数。反过来，
# 行尾多打了一个逗号，数字就悄悄变成了元组！
# %% [22]
a = (1)
print(type(a))
b = 5,
print(b)

# 坑二：解包的个数对不上。报错会告诉你，要几个，来了几个。不确定个数，就用星号。
# %% [23]
# name, score = ["小明"]

# 坑三：给元组 append。3.15 新增了提示：你是不是想用列表？要“添加”，可以用加号，
# 造一个新的元组；经常要加，就该用列表。
# 终端：
# ```text
# $ python -c "().append(1)"
# Traceback (most recent call last):
#   File "<string>", line 1, in <module>
#     ().append(1)
#     ^^^^^^^^^
# AttributeError: 'tuple' object has no attribute 'append'. Did you mean to use a 'list' object?
# ```
# %% [24]
(1, 2) + (3,)

# 练一练
# 小明和小红，总分都是 255。key 返回一个元组：负的总分，和负的数学成绩。循环里用星号解包，
# 把三门成绩收进一个列表。
# %% [25]
data = [("小明", 80, 90, 85), ("小红", 95, 82, 78),
        ("小刚", 70, 60, 88)]
ranked = sorted(data, key=lambda r: (-sum(r[1:]), -r[2]))
for name, *marks in ranked:
    print(name, marks, sum(marks))
