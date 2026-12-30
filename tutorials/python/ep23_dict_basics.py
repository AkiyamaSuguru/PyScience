# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 23 集：字典（上）：用名字（键）找数据

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 23 集：字典（上）：用名字（键）找数据
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 创建，按键取值
# 字典用花括号写，每一项是一对：冒号前面叫“键”，后面叫“值”。键，就是用来查找的名字；值，
# 是对应的内容。
# %% [1]
d = {"小明": 85, "小红": 92, "小刚": 78}
print(d["小红"])
print(len(d))

# 空字典，是一对空的花括号。也可以用 dict 来造：写成“名字等于值”，键自动变成字符串；
# 或者给它一串两个两个的元组。
# %% [2]
print({})
print(dict(a=1, b=2))
print(dict([("小明", 85), ("小红", 92)]))

# 取一个不存在的键，会报 KeyError，后面写着那个找不到的键。
# %% [3]
# d["小丽"]

# 不确定有没有，就用 get。没有这个键，它交出 None，不报错；还可以给第二个参数，
# 没有的时候，就用它代替。
# %% [4]
print(d.get("小丽"))
print(d.get("小丽", 0))
print(d.get("小红", 0))

# 修改、添加、删除
# 给一个键赋值：键已经在，就换掉原来的值；键不在，就添加新的一对。写法完全一样。
# %% [5]
d["小明"] = 88
d["小丽"] = 95
d

# 所以，同一个键，在字典里只会有一个。写的时候重复了，后面的会盖住前面的。
# %% [6]
{"小明": 85, "小明": 88}

# 删除有两种：del 只管删；pop 删掉，还把值交给你，同样可以给第二个参数，没有的时候不报错。
# %% [7]
del d["小刚"]
print(d.pop("小丽"))
print(d.pop("小丽", "没有这个人"))
print(d)

# 判断有没有这个键，用 in。注意，它看的是键，不是值。想看值，要写 d.values()。
# %% [8]
print("小红" in d)
print(92 in d)
print(92 in d.values())

# 遍历
# 用 for 直接循环一个字典，取出来的是键。
# %% [9]
d = {"小明": 85, "小红": 92, "小刚": 78}
for name in d:
    print(name)

# 大多数时候，键和值都要，就用 items。它每次交出一个元组，两个元素，用上一部分学的解包，
# 正好拆成名字和成绩。
# %% [10]
for name, score in d.items():
    print(f"{name}：{score} 分")

# 想按成绩排名，就把 items 交给 sorted，key 取第二个，也就是成绩。
# 排完是一个列表，里面是元组；需要字典，就再用 dict 造一次。
# %% [11]
ranked = sorted(d.items(), key=lambda p: p[1], reverse=True)
print(ranked)
print(dict(ranked))

# 合并与更新
# 两个字典合成一个，用竖线。两边都有的键，用后面那个的值。
# %% [12]
first = {"小明": 85, "小红": 92}
fix = {"小红": 95, "小丽": 80}
print(first | fix)
print(first)

# 它造一个新的字典，原来的不变。想直接改原来的，就写竖线等号，或者用 update，效果一样，
# 一次加好几个，也用它。
# %% [13]
first |= fix
print(first)

# update 试一下：收下一个字典，把里面的都并进来。还有一个造字典的办法，
# dict.fromkeys：给一串键，每个都配上同一个值。
# %% [14]
first.update({"小刚": 78, "小明": 88})
print(first)
print(dict.fromkeys(["语文", "数学"], 0))

# 最常用的写法：计数
# 来做一件很实用的事：统计一句话里，每个字出现了几次。准备一个空字典，一个字一个字地取，
# 原来有几次，没有就算 0，再加 1。
# %% [15]
text = "知之为知之不知为不知"
count = {}
for ch in text:
    count[ch] = count.get(ch, 0) + 1
count

# 还有一种情况：值是一个列表，要往里面添加。setdefault 的意思是：有这个键，就取出来；
# 没有，就先放一个默认的进去，再取出来。这样后面可以直接 append。
# %% [16]
groups = {}
for name, cls in [("小明", "一班"), ("小红", "二班"), ("小刚", "一班")]:
    groups.setdefault(cls, []).append(name)
groups

# 字典套字典
# 每个学生，不只有一门成绩怎么办？值可以是另一个字典：外层按名字找到人，里层按科目找到分数。
# %% [17]
school = {
    "小明": {"语文": 80, "数学": 90},
    "小红": {"语文": 95, "数学": 82},
}
print(school["小红"]["数学"])

# 从左往右读：先取出小红的那个字典，再从里面取数学。修改和添加，也是同样的写法。
# %% [18]
school["小红"]["英语"] = 78
print(school["小红"])

# 遍历的时候，外面一层循环，里面再用一层。这里用 sum 和 values，直接算出每个人的总分。
# %% [19]
for name, marks in school.items():
    print(name, sum(marks.values()), marks.get("英语", "缺考"))

# 深入一层：引用，和会更新的视图
# 所以上一集讲的复制问题，字典也有。copy 只复制一层，里面的列表还是共用的；要彻底分开，就用
# deepcopy。
# %% [20]
a = {"小明": [85]}
b = a.copy()
b["小明"].append(90)
a

# 再看 keys、values、items。它们交出来的不是列表，叫“视图”，好像开了一扇窗，
# 看的是字典现在的样子。
# %% [21]
d = {"小明": 85}
names = d.keys()
print(names)
d["小红"] = 92
print(names)

# 四个常见坑
# 坑一：一边循环，一边增删键。列表会漏掉，字典则直接报错：循环的时候，大小变了。解决办法，是先用
# list 把键固定下来，再循环。
# %% [22]
d = {"小明": 85, "小红": 42}
# for name in d:
#     if d[name] < 60:
#         del d[name]

# 像这样：循环的是一份固定的列表，删字典里的，就没有关系了。
# %% [23]
d = {"小明": 85, "小红": 42}
for name in list(d):
    if d[name] < 60:
        del d[name]
d

# 坑二：键不能用列表。报错说得很清楚：列表不可哈希，不能当字典的键。原因下一集细讲，改成元组就行。
# %% [24]
# {[1, 2]: "a"}

# %% [25]
{(1, 2): "a"}

# 坑三：1 和 True，会被当成同一个键，因为它们相等，哈希值也一样。所以同一个字典里，
# 不要把数字和真假混着当键。
# %% [26]
{1: "整数", True: "真", 1.0: "小数"}

# 坑四：记成别的语言的写法，比如 put。3.15 会直接告诉你正确的写法：d[k] = v。
# 终端：
# ```text
# $ python -c "{}.put('a', 1)"
# Traceback (most recent call last):
#   File "<string>", line 1, in <module>
#     {}.put('a', 1)
#     ^^^^^^
# AttributeError: 'dict' object has no attribute 'put'. Use d[k] = v.
# ```
# 练一练
# 和刚才数字的次数，是一样的想法：只需要循环 values，数每个班出现了几次。
# %% [27]
cls = {"小明": "一班", "小红": "二班", "小刚": "一班"}
size = {}
for c in cls.values():
    size[c] = size.get(c, 0) + 1
size
