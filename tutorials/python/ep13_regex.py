# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 13 集：按规则找文字：正则表达式

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 13 集：按规则找文字：正则表达式
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 找一个，找全部
# 正则表达式放在标准库的 re 模块里。规则写成一个字符串，反斜杠 d 表示任意一个数字，
# 加号表示前面那一样，出现一次或者更多次。合起来就是：连续的一串数字。
# %% [1]
import re

m = re.search(r"\d+", "价格是128元")
m

# search 从左往右找，返回第一个找到的，结果是一个“匹配对象”，里面记着找到了什么，在哪里。
# group 取出找到的文字，start 和 end 是开始和结束的位置，同样是含头不含尾。
# %% [2]
print(m.group())
print(m.start(), m.end())

# 找不到的时候，返回的是 None。所以用之前，要先判断一下。
# %% [3]
m = re.search(r"\d+", "没有数字")
print(m)
if m:
    print(m.group())

# findall 找出全部，返回一个列表，里面都是字符串。
# %% [4]
re.findall(r"\d+", "a1b22c333")

# 描述规律：什么字符，多少个
# 那如果真的要找一个点，或者一个加号呢？前面加一个反斜杠，它就只表示自己，不再有特殊的意思。
# %% [5]
print(re.findall(r"1.5", "1.5 125"))
print(re.findall(r"1\.5", "1.5 125"))

# 现在来找日期。先看这段文字，编号和人都是虚构的。
# %% [6]
text = """小明，编号10000000001，2001-05-20 入学
小红，编号10000000002，2002-11-03 入学"""

# 四个数字，横线，两个数字，横线，两个数字，照着规律写下来就行。两个日期，一次都找到了。
# %% [7]
re.findall(r"\d{4}-\d{2}-\d{2}", text)

# 再找编号：11 位数字。为了防止从更长的数字里截出一段，前后各加一个反斜杠 b，
# 要求两边是单词的边界。可是这里一个也没找到！因为汉字也算文字，“号”和 1 之间，没有边界。
# %% [8]
print(re.findall(r"\d{11}", text))
print(re.findall(r"\b\d{11}\b", text))

# 分组：取出需要的部分
# 只找到日期还不够，想把年、月、日分开。用小括号，把要取出来的部分括起来，叫“分组”。
# groups 一次取出所有的组。
# %% [9]
m = re.search(r"(\d{4})-(\d{2})-(\d{2})", text)
print(m.group())
print(m.groups())
print(m.group(1))

# 括号一多，数字就不好认了。可以给每一组起个名字：括号里先写问号、大写的 P，再用尖括号写名字。
# 取的时候，直接写名字。
# %% [10]
m = re.search(r"(?P<name>\w+),(?P<score>\d+)", "小明,85")
print(m.group("name"), m.group("score"))

# finditer 可以配合 for，一个一个地取出匹配对象，这样，每一个都能用分组，
# 也能查到位置。
# %% [11]
for m in re.finditer(r"(\d{4})-(\d{2})-(\d{2})", text):
    year, month, day = m.groups()
    print(year, "年", m.start())

# 替换与拆分
# sub 是替换：第一个是规则，第二个是换成什么，第三个是文字。这里把连续的空白，都换成一个空格。
# %% [12]
re.sub(r"\s+", " ", "a   b \t c")

# 替换的内容里，还可以用上分组：反斜杠 1，就是第一组的内容。这样就能把日期的顺序倒过来。
# %% [13]
re.sub(r"(\d{4})-(\d{2})-(\d{2})", r"\3/\2/\1", "2001-05-20")

# 字符串自己的 split，只能按一种符号拆。re.split 可以同时按好几种：
# 逗号、分号、顿号，或者空格，人随手写的文字，用它很方便。
# %% [14]
re.split(r"[,;、\s]+", "苹果,香蕉;梨、桃 李")

# 同一条规则要用很多次，就先用 compile 准备好，给它一个名字，后面直接用，代码也更好读。
# %% [15]
date = re.compile(r"\d{4}-\d{2}-\d{2}")
print(date.findall(text))
print(date.search("没有日期"))

# 贪婪与非贪婪
# 看一个经典的例子：想找出每一对尖括号里的内容。规则写成：尖括号，任意字符任意多个，尖括号。
# 结果却是一整段！
# %% [16]
re.findall(r"<.*>", "<a><b>")

# 在星号后面加一个问号，就变成“非贪婪”：先尽可能少地吃，不够再多吃一个。这样就得到了两段。
# %% [17]
re.findall(r"<.*?>", "<a><b>")

# 深入一层：回溯，和突然变慢的规则
# 实际测一下。文字是一串 a，最后加一个 b，让它匹配不上。每多两个 a，时间就变成大约 4 倍。
# 24 个 a，就超过了 1 秒；照这样下去，40 个 a，要等一整天。
# %% [18]
import time

for n in [18, 20, 22, 24]:
    start = time.perf_counter()
    re.search(r"(a+)+$", "a" * n + "b")
    print(n, time.perf_counter() - start)

# 怎么办？最好的办法，是把规则写简单：这里一个加号就够了。3.11 开始，还可以用“原子组”，
# 写成问号加大于号，意思是：吃下去的，就不再吐回来。马上就能得出“匹配不上”的结论。
# %% [19]
for n in [18, 20, 22, 24]:
    start = time.perf_counter()
    re.search(r"(?>a+)+$", "a" * n + "b")
    print(n, time.perf_counter() - start)

# 四个常见坑
# 坑一：忘了写 r。在普通字符串里，反斜杠 b 是另一个特殊字符，叫退格符，于是什么也找不到，
# 而且不报错。
# %% [20]
print(re.findall("\bcat\b", "cat concat"))
print(re.findall(r"\bcat\b", "cat concat"))

# 坑二：用错了 match。match 只从开头开始匹配，search 才在整段里找，
# fullmatch 要求从头到尾全部符合，适合检查格式。3.15 给 match
# 加了一个更清楚的名字，叫 prefixmatch。
# %% [21]
print(re.match(r"\d", "a1"))
print(re.search(r"\d", "a1"))
print(re.fullmatch(r"\d+", "123a"))

# 坑三：规则里有分组的时候，findall 返回的是每一组的内容，不是整段。想要整段，又要分组，
# 就用 finditer。
# %% [22]
re.findall(r"(\d{4})-(\d{2})", "2001-05 2002-11")

# 最后，补充一个小功能：把 re.IGNORECASE 写在第三个位置，就不区分大小写。
# %% [23]
re.findall(r"python", "Python PYTHON", re.IGNORECASE)
