# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · pandas 系列 第 1 集：pandas 是什么：给数据加上名字

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：pandas 3.1.2，Python 3.14。Copyright (C) 2027 AkiyamaSuguru (PyScience)
"""

# PyScience · pandas 系列 第 1 集：pandas 是什么：给数据加上名字
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 pandas
# 3.1.2、Python 3.14（Linux）。内存地址、计时这类数字每台电脑都不同。
# 装好环境
# 现在来安装。这里用 uv，一个管理 Python 项目的工具。先建一个项目，名字随便取，这里叫
# pandas-notes；再进到这个文件夹里。
# 终端：
# ```text
# $ uv init pandas-notes --no-package
# Initialized project `pandas-notes` at `/home/me/pandas-notes`
# $ cd pandas-notes
# ```
# 然后用 uv add 装五个库。pandas 是主角；jupyterlab，是敲代码用的笔记本。
# 终端：
# ```text
# $ uv add pandas jupyterlab openpyxl pyarrow matplotlib
# Using CPython 3.14.6
# Creating virtual environment at: .venv
# Resolved 106 packages in 694ms
# Installed 101 packages in 166ms
# ```
# 如果你习惯用 pip，写成这样，也可以。
# 终端：
# ```text
# $ pip install pandas jupyterlab openpyxl pyarrow matplotlib
# ```
# 装好以后，用这一行打开 Jupyter Lab。浏览器会自动打开，新建一个笔记本，就可以开始了。
# 终端：
# ```text
# $ uv run jupyter lab
# ```
# 笔记本怎么用
# 笔记本由一个个格子组成。在格子里写代码，按 Shift+Enter，就运行这一格，
# 结果显示在格子下面。左边的数字，是运行的顺序。
# %% [1]
import pandas as pd
pd.__version__

# 建出第一张表
# 现在把成绩表敲进去。先写一个字典：键是列的名字，值是一个列表，装着这一列从上到下的数据。
# 每个列表，长度要一样，这里都是五个。
# %% [2]
data = {
    "姓名": ["小明", "小红", "小刚", "小丽", "小华"],
    "语文": [88, 92, 75, 96, 81],
    "数学": [92, 85, 58, 78, 95],
    "英语": [79, 90, 66, 88, 84],
}
df = pd.DataFrame(data)
df

# 取一列，算一列
# 第一件事，取一列。方括号里写列名，列名是文字，所以要加引号。
# %% [3]
df["数学"]

# 第二件事，算这一列的平均。在后面加一个点，写 mean()，再加一对括号。mean
# 就是“平均”。
# %% [4]
df["数学"].mean()

# 结果写着 np.float64(81.6)，真正的值就是 81.6；前面的部分，是在说它是
# NumPy 的小数类型。NumPy 是 pandas 底下的一个数值计算库。不想看到它，用
# print 打印就行。
# %% [5]
print(df["数学"].mean())

# 按条件挑出几行
# 第三件事，找出谁的数学不及格。先写条件：数学这一列，小于 60。
# %% [6]
df["数学"] < 60

# 再把这个条件，放进 df 的方括号里。pandas 就只留下 True 的那几行。找到了，
# 是小刚，58 分。
# %% [7]
df[df["数学"] < 60]

# 加一列
# 第四件事，算每个人的总分。等号左边，写一个新的列名；右边，三列直接相加。相加的时候，
# 是同一行的三个数加在一起。
# %% [8]
df["总分"] = df["语文"] + df["数学"] + df["英语"]
df

# 最后，按总分从高到低排一下。sort_values 的意思是“按值排序”，第一个参数写按哪一列；
# ascending=False 的意思是“不要从小到大”，也就是从大到小。小红第一，267 分。
# %% [9]
df.sort_values("总分", ascending=False)

# 三个常见的坑
# 坑一：列名忘了加引号。Python 会把它当成一个变量，去找叫“数学”的变量，找不到，就报
# NameError。看到这个错误，先检查引号。
# %% [10]
# df[数学]

# 坑二：列名写错了，或者根本没有这一列。报的是 KeyError，后面写着它找不到的名字。
# 报错很长，不用怕，先看最后一行，再看箭头指着的那一行，就够了。
# %% [11]
# df["物理"]

# 坑三：一格里写了两个表，只显示了最后一个。因为笔记本只自动显示最后一行的值。前面的想看，就要用
# print。print 出来的是纯文字，样子和自动显示的不同，内容是一样的。
# %% [12]
print(df)

# 练一练
# 第一题：“大于等于”写成 >=，条件放进方括号，挑出三个人：小红、小丽、小华。
# %% [13]
df[df["英语"] >= 80]

# 第二题：取出语文这一列，再用 max()，答案是 96。
# %% [14]
print(df["语文"].max())
