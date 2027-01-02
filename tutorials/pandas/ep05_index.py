# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 5 集：Index：标签是怎样工作的

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 5 集：Index：标签是怎样工作的
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 把一列变成行标签
# 先建一张表，五个学生：学号、姓名、数学。现在的行标签，是自动编的 0 到 4。
# %% [1]
import pandas as pd
df = pd.DataFrame({
    "学号": [101, 102, 103, 104, 105],
    "姓名": ["小明", "小红", "小刚", "小丽", "小华"],
    "数学": [92, 85, 58, 78, 95],
})
df

# set_index，意思是“设置标签”。括号里写列名，就把这一列变成行标签。结果是一张新表，
# 所以起个新名字 d。
# %% [2]
d = df.set_index("姓名")
d

# 顺便说一下原来的 0 到 4。这种自动编的号，类型叫 RangeIndex，上一集见过。
# 它只记开头、结尾和步长，不用把每个数都存下来，所以很省内存。
# %% [3]
print(df.index)
print(d.index)

# 好处马上就能看到：loc 加方括号，写“小刚”，就取出了小刚的一整行。loc 专门按标签取行，
# 第 7 集会细讲，这里先会用就行。
# %% [4]
d.loc["小刚"]

# 不确定有没有这个人，直接取会报错，可以先用 in 问一下。和第 3 集的 Series 一样，
# 问的是标签：小刚在，小美不在。
# %% [5]
print("小刚" in d.index)
print("小美" in d.index)

# 想还原，用 reset_index()，意思是“重置标签”。姓名回到普通的列，行标签又变回 0
# 到 4。
# %% [6]
d.reset_index()

# 标签能不能改
# 标签本身，也是一种对象，类型叫 Index。看一下：里面是五个名字，name='姓名'，
# 就是刚才看到的标签的名字。
# %% [7]
d.index

# 它有一个脾气：不能只改其中一个。想把第 0 个改成“大明”，报错 TypeError：
# 标签不支持修改。
# %% [8]
# d.index[0] = "大明"

# 那改名字怎么办？用 rename，意思是“重新命名”。index= 后面写一个字典，
# 冒号左边是旧名字，右边是新名字；columns= 也一样，用来改列名。得到的是一张新表，d
# 没有变。
# %% [9]
d.rename(index={"小明": "大明"},
         columns={"数学": "数学成绩"})

# 如果只想改标签自己的名字，也就是左上角那个“姓名”，用 rename_axis。axis
# 是“轴”，这里指行标签这一边。
# %% [10]
d.rename_axis("学生").head(2)

# 要把标签全部换掉，就直接给 index 赋一个等长的列表。这里先用 copy() 复制一份再改，
# 免得影响后面。这时标签自己的名字也没有了，因为整个标签都换了新的。
# %% [11]
e = d.copy()
e.index = ["a", "b", "c", "d", "e"]
e

# 列名其实也是 Index。d.columns 和 d.index，是同一种东西，一个横着，
# 一个竖着。所以对行标签成立的规则，对列名也成立。
# %% [12]
print(d.columns)
print(type(d.columns))

# 标签重复了会怎样
# pandas 允许标签重复。比如班里有两个“小明”。
# %% [13]
two = pd.DataFrame({"数学": [92, 85, 70]},
                   index=["小明", "小红", "小明"])
two

# 这时候取“小明”，得到的是两行，不是一行。如果你以为只有一行，后面的计算就会出错。
# %% [14]
two.loc["小明"]

# 怎样提前发现？is_unique，意思是“是不是唯一”，False 就说明有重复。
# duplicated() 进一步指出是哪几个：第三个是 True，说明它在前面已经出现过了。
# %% [15]
print(two.index.is_unique)
print(two.index.duplicated())

# 按一份新名单重新排列
# 老师有一份点名册，顺序是小华、小明、小美。想让成绩按这个顺序排，小美是新来的，还没有成绩。用
# reindex，意思是“重新按标签排”。
# %% [16]
roll = ["小华", "小明", "小美"]
d.reindex(roll)

# 注意两点：有了 NaN，整数列又变成了小数；如果想给缺的人填一个值，写
# fill_value=0，缺的就填 0。而且，没有缺失，整数就保住了。
# %% [17]
d["数学"].reindex(roll, fill_value=0)

# 比较两份名单
# 标签还能像集合一样比较。报名的有四个人，来的有三个人。pd.Index
# 可以直接用列表造一个标签对象。
# %% [18]
signed = pd.Index(["小明", "小红", "小刚", "小丽"])
came = pd.Index(["小红", "小丽", "小美"])

# 三个问题，三个方法。报了名也来了的，是“交集”，intersection；报了名没来的，
# 是“差集”，difference；两边出现过的所有人，是“并集”，union。
# %% [19]
print(signed.intersection(came))
print(signed.difference(came))
print(signed.union(came))

# 注意，差集是有方向的：谁在前面，就从谁里面减。反过来写，得到的是来了、但没报名的人，小美。
# %% [20]
came.difference(signed)

# 常见的坑
# 坑二，旧教程里常写 inplace=True，意思是直接改原表。从 3.1 开始，在
# set_index、rename、sort_values 这一类方法里写它，会给出一个警告：
# 以后的版本会去掉这个参数。所以新代码里，统一写等号，存下来。
# %% [21]
tmp = df.copy()
tmp.set_index("姓名", inplace=True)

# 坑三，拿 reindex 去改名。结果新名字全都找不到数据，整张表变成 NaN。看到一整片
# NaN，先想想是不是标签没对上。
# %% [22]
d.reindex(["张明", "张红"])

# 练一练
# 第一题：先 set_index，再用 loc。学号是数字，所以 103 不用加引号。
# 取到的是小刚，58 分。这一行里，既有文字又有数字，所以类型写成 object，下一集就讲它。
# %% [23]
df.set_index("学号").loc[103]

# 第二题：用差集，d.index 在前面。括号里可以直接写列表，不用先造 Index。
# 有四个人不在名单上。
# %% [24]
d.index.difference(["小红", "小美"])
