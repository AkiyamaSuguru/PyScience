# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 25 集：集合：去重与交并差，以及不能改的 frozendict

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 25 集：集合：去重与交并差，以及不能改的
# frozendict
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 认识集合
# 集合也用花括号，不过里面没有冒号，只有一个个元素。写了两个 3，只留下一个：集合里的元素，
# 不会重复。
# %% [1]
s = {3, 1, 2, 3}
print(s)
print(len(s))

# 所以它最简单的用处，就是去重。把一个列表交给 set，重复的就没有了；需要列表，再用 list
# 变回来。
# %% [2]
nums = [5, 3, 5, 1, 3]
print(set(nums))
print(list(set(nums)))

# 想去重，又想保持原来的先后，怎么办？用上两集讲过的字典：键不会重复，而且保持添加的顺序。
# dict.fromkeys 造一个字典，再取出它的键。
# %% [3]
list(dict.fromkeys(nums))

# 添加用 add，已经有了的，再加一次，也没有变化。删除有两个：discard，没有也不报错；
# remove，没有就报错。
# %% [4]
s = {1, 2}
s.add(3)
s.add(3)
s.discard(100)
s.remove(1)
s

# 判断在不在里面，用 in，和字典一样快，是 O(1)。所以要反复判断“在不在”的时候，用集合，
# 不用列表。
# %% [5]
import timeit

in_list = "x = list(range(100_000))"
in_set = "x = set(range(100_000))"
print(timeit.timeit("99_999 in x", in_list, number=1000))
print(timeit.timeit("99_999 in x", in_set, number=1000))

# 交集、并集、差集
# 两张名单：画画课有小明、小红、小刚；音乐课有小红和小丽。画成两个圆，重叠的部分，
# 就是两门都选了的人。
# %% [6]
a = {"小明", "小红", "小刚"}
b = {"小红", "小丽"}

# 用代码算一下。为了每次打印的顺序一样，这里用 sorted 排一下，交出的是列表。
# %% [7]
print(sorted(a & b))
print(sorted(a | b))
print(sorted(a - b))
print(sorted(a ^ b))

# 也可以写成方法，读起来更像句子：intersection、union、difference。
# 方法还有一个好处：括号里可以直接放列表，不用先变成集合。
# %% [8]
print(a.intersection(["小红", "小丽"]))
print(len(a.union(b)))

# 还能比较大小：小于等于，表示“前面的，全都在后面里”，叫“子集”。比如检查：这几个人，
# 是不是都在名单里。
# %% [9]
need = {"小明", "小红"}
print(need <= a)
print(need <= b)

# 这些符号后面加一个等号，就是直接改原来的集合。a |= b，把 b 里的都并进来，效果和
# update 一样。一次添加好几个，就用它。
# %% [10]
s = {1, 2}
s |= {2, 3}
s.update([4, 5])
s

# 再看一个实际的例子：招聘。需要会三样，小明会其中两样。一个减号，就知道还缺什么；一个小于等于，
# 就知道够不够。
# %% [11]
need = {"Python", "英语", "写作"}
has = {"Python", "写作", "画画"}
print(need - has)
print(need <= has)

# 不能改的版本
# 集合自己能改，所以不能当字典的键，也不能放进另一个集合。需要的时候，用 frozenset，
# frozen 是“冻住”的意思。造好以后，就不能再加、再删了，所以可以当键。
# %% [12]
pair = frozenset(["小明", "小红"])
distance = {pair: 3.5}
print(distance[frozenset(["小红", "小明"])])

# 字典也有了冻住的版本：frozendict，3.15 新增的内置类型。读取和普通字典完全一样，
# 只是不能改。
# %% [13]
point = frozendict(x=1, y=2)
print(point["x"], point)
print(point | {"y": 20})

# 竖线合并，会造一个新的，原来的不变。想直接改里面的值，就报错。
# %% [14]
# point["x"] = 5

# 因为不能改，它也可以当字典的键、放进集合，前提是里面的值也都不能改，和元组是同一个道理。
# 两个内容一样的 frozendict，不管顺序，都相等，哈希值也相等。
# %% [15]
p = frozendict(x=1, y=2)
q = frozendict(y=2, x=1)
print(p == q, hash(p) == hash(q))
print({p: "同一个点"}[q])

# 深入一层：没有值的字典
# 所以字典有的特点，集合也有：判断在不在，平均是 O(1)；里面的元素，必须可哈希，不能放列表。
# %% [16]
# {[1, 2], [3]}

# 四个常见坑
# 坑一：空的花括号，不是空集合，而是空字典！因为字典先用了这个写法。空集合，要写 set()。
# %% [17]
print(type({}))
print(type(set()))

# 坑二：想按位置取。集合没有顺序，就没有“第几个”，报错说它不支持方括号。需要第几个，就先用
# sorted 变成排好的列表。
# %% [18]
s = {3, 1, 2}
# s[0]

# %% [19]
sorted(s)[0]

# 坑三：把一个字符串交给 set，得到的是一个个字，而不是一个词。想要一个词，就写成花括号，
# 或者放进列表里。
# %% [20]
print(sorted(set("banana")))
print({"banana"})

# 坑四：以为 frozendict 是 dict 的一种。它们是两个独立的类型，用
# isinstance 检查，得到 False。如果你的函数里有这样的检查，传进来
# frozendict 就会走错路。
# %% [21]
isinstance(frozendict(x=1), dict)

# 练一练
# 第一步，用 set 都变成集合，重复的就没有了。今天新来的：今天减去昨天；两天都来的：交集。
# %% [22]
yesterday = ["小明", "小红", "小明"]
today = ["小红", "小刚", "小丽", "小红"]
y, t = set(yesterday), set(today)
print(sorted(t - y))
print(t & y)
