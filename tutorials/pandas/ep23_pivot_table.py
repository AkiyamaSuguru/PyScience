# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 23 集：数据透视表与交叉表

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 23 集：数据透视表与交叉表
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# pivot_table：一步一步做出来
# 先建流水账，八笔生意，三个城市，两种商品。
# %% [1]
import pandas as pd
sale = pd.DataFrame({
    "城市": ["北京", "北京", "上海", "上海", "广州", "北京", "上海", "北京"],
    "商品": ["苹果", "牛奶", "苹果", "牛奶", "苹果", "苹果", "苹果", "牛奶"],
    "数量": [10, 5, 8, 6, 12, 20, 4, 7],
    "金额": [50, 60, 40, 72, 60, 100, 20, 84],
})
sale

# 照着刚才的四件事，写出来。index="城市"，放到行上；columns="商品"，放到列上；
# values="金额"，填在中间；aggfunc="sum"，碰到一起就加起来，func 是
# function，函数。
# %% [2]
sale.pivot_table(index="城市", columns="商品",
                 values="金额", aggfunc="sum")

# 没卖过，就是 0，用 fill_value=0 填上，也因为没有了缺失，整数不再带小数点。
# %% [3]
sale.pivot_table(index="城市", columns="商品",
                 values="金额", aggfunc="sum",
                 fill_value=0)

# 报表还要有合计。margins=True，margin 是“边缘”，在最右边和最下面，加上合计。
# 默认的名字叫 All，用 margins_name 改成中文。
# %% [4]
sale.pivot_table(index="城市", columns="商品",
                 values="金额", aggfunc="sum", fill_value=0,
                 margins=True, margins_name="合计")

# 右下角，486，是全部的销售额。和流水账直接求和，比一比，一样，说明没有漏掉。
# %% [5]
print(sale["金额"].sum())

# columns 可以不写，就只按城市汇总。values 也可以写几列，数量和金额，一起看。
# %% [6]
sale.pivot_table(index="城市",
                 values=["数量", "金额"],
                 aggfunc="sum")

# 不同的列，不同的算法，给 aggfunc 一个字典。数量求和，金额求每笔的平均。
# %% [7]
sale.pivot_table(index="城市",
                 aggfunc={"数量": "sum", "金额": "mean"})

# 和 groupby 的关系
# 其实，透视表，就是上两集的分组，加上一步搬动。按城市和商品，两列分组，求和，再用
# unstack，把商品那一层，搬到列上。
# %% [8]
sale.groupby(["城市", "商品"])["金额"].sum().unstack()

# crosstab：数个数，算占比
# 还有一个更简单的，叫交叉表，pd.crosstab，专门用来数个数：每个城市，每种商品，
# 各有几笔。给它两列就行，行在前，列在后。
# %% [9]
pd.crosstab(sale["城市"], sale["商品"])

# 它最方便的，是算占比，normalize，第 18 集见过。写 "index"，每一行加起来是
# 1：上海的三笔里，三分之一是牛奶，三分之二是苹果。
# %% [10]
pd.crosstab(sale["城市"], sale["商品"],
            normalize="index").round(2)

# 写 "columns"，每一列加起来是 1：卖出的牛奶里，三分之一在上海，三分之二在北京。
# %% [11]
pd.crosstab(sale["城市"], sale["商品"],
            normalize="columns").round(2)

# 刚才是按笔数算的。想按金额算占比，就先做透视表，再用第 17 集的 div，除以每一行的合计。
# %% [12]
t = sale.pivot_table(index="城市", columns="商品",
                     values="金额", aggfunc="sum", fill_value=0)
t.div(t.sum(axis=1), axis=0).round(2)

# 第二个例子：班级与等级
# 再看一份完全不同的数据，熟悉一下。七个学生，记着班级和等级。
# %% [13]
t2 = pd.DataFrame({
    "班级": ["一班", "一班", "一班", "二班", "二班", "二班", "二班"],
    "等级": ["优秀", "及格", "优秀", "及格", "及格", "优秀", "不及格"],
})
t2

# 问题一：每个班，每个等级，各有几个人？两列都是类别，要数个数，所以用交叉表。
# %% [14]
pd.crosstab(t2["班级"], t2["等级"])

# 问题二：哪个班的优秀率更高？一班 3 个人，二班 4 个人，人数不同，直接比个数，不公平，
# 要看占比，而且是在“自己班里”的占比，所以按行。
# %% [15]
pd.crosstab(t2["班级"], t2["等级"],
            normalize="index").round(2)

# 常见的坑
# 坑一，最常见：忘了写 aggfunc。它默认求的是平均，不是求和！北京的苹果，成了 75，
# 看起来很正常，其实是错的。
# %% [16]
sale.pivot_table(index="城市", columns="商品",
                 values="金额")

# 坑二，透视表的左上角，有“商品”和“城市”两个字，它们是列标签和行标签的名字，不是数据。
# 想变回普通的表，再存成文件，先去掉列标签的名字，再 reset_index。
# %% [17]
t.rename_axis(columns=None).reset_index()

# 练一练
# 第一题：换一下 values 就行。
# %% [18]
sale.pivot_table(index="城市", columns="商品",
                 values="数量", aggfunc="sum", fill_value=0,
                 margins=True, margins_name="合计")

# 第二题：找最大的一格，用分组更方便，结果是一列，再用 idxmax，得到两层标签：北京，苹果。
# %% [19]
g = sale.groupby(["城市", "商品"])["金额"].sum()
print(g.idxmax())
