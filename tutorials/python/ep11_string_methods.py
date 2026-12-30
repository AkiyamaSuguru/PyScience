# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 11 集：处理文字：字符串的常用方法与格式化（字符串下）

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 11 集：处理文字：
# 字符串的常用方法与格式化（字符串下）
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 按位置取：下标与切片
# 第 5 集用过方括号取第一个字符，位置从 0 开始数。也可以从后往前数：-1 是最后一个，-2
# 是倒数第二个。
# %% [1]
s = "Python"
print(s[0], s[-1])

# 想取一段，就写两个位置，中间用冒号隔开，这叫“切片”。s[1:3] 从位置 1 开始，到位置
# 3 之前停下，得到 y 和 t。规则是：含头，不含尾。
# %% [2]
s[1:3]

# 头不写，就从最开始取；尾不写，就一直取到最后。切片在列表里也一样能用，第 21 集还会细讲。
# %% [3]
print(s[:2])
print(s[2:])

# 拆开与合并
# 现在来处理那三行文字。三个引号，可以直接写三行。注意第二行，开头多了两个空格，是故意留的。
# %% [4]
text = """小明,85
  小红,92
小刚,78.5"""

# 第一步，拆成一行一行。splitlines 按换行拆开，得到一个列表，里面是三个字符串。
# %% [5]
lines = text.splitlines()
lines

# 第二步，去掉多余的空格。strip 去掉首尾的空白，包括空格、制表符和换行；中间的空格不会动。
# %% [6]
lines[1].strip()

# 第三步，按逗号拆开。split 括号里写分隔的符号，结果是一个列表，两个都是字符串。所以 85
# 要算数，还得先用 float 变成数字。
# %% [7]
"小明,85".split(",")

# 反过来，把几段合成一段，用 join。它的写法有点特别：前面写用什么来连接，
# 括号里放要连接的那些字符串。
# %% [8]
"-".join(["2026", "12", "30"])

# 为什么是分隔符点 join，而不是列表点 join？因为括号里不一定是列表。
# 只要能一个一个取出字符串，都可以放进去：看它能做什么，不看它是什么类型。
# %% [9]
"-".join("abc")

# 查找与替换
# in 判断在不在里面，第 9 集用过。find 告诉你在哪里，返回第一次出现的位置，
# 找不到就返回 -1。count 数出现了几次。
# %% [10]
s = "banana"
print("nan" in s)
print(s.find("a"), s.find("z"))
print(s.count("a"))

# startswith 和 endswith，判断开头和结尾，很适合检查文件名。isdigit
# 判断是不是全由数字组成，小数点不算数字，所以 1.5 得到 False。
# %% [11]
print("report.csv".endswith(".csv"))
print("123".isdigit())
print("1.5".isdigit())

# replace 把一段换成另一段，默认全部都换。upper 变大写，lower 变小写，
# 比较英文时，先都变成小写，就不怕大小写不同。
# %% [12]
print("2026/12/30".replace("/", "-"))
print("Python".upper(), "Python".lower())

# f-string：把值写进文字
# 到现在为止，我们都用逗号把几样东西一起打印。更灵活的办法是 f-string：在引号前面加一个
# f，花括号里写名字或者算式，运行时，会换成它的值。
# %% [13]
name = "小明"
score = 85.25
print(f"{name}考了{score}分")

# 花括号里可以写任何表达式。后面加一个冒号，再写格式，就能控制它显示成什么样。.1f 表示保留
# 1 位小数。
# %% [14]
print(f"{score + 5}")
print(f"{score:.1f}")

# 调试的时候，还有一个好用的写法：在名字后面加一个等号，连名字带值一起打印出来。
# %% [15]
print(f"{score=}")

# 打印成绩单
# 把前面学的合起来，打印一张成绩单。先看整体：一行一行地取，去掉空格，按逗号拆开，再用
# f-string 排好。
# %% [16]
total = 0
for line in lines:
    name, score = line.strip().split(",")
    total += float(score)
    print(f"{name:<4}{float(score):>6.1f}")
print(f"平均{total / len(lines):>8.2f}")

# 还有一种新写法，3.14 开始有的 t-string，把 f 换成 t。它不马上拼成文字，
# 而是把固定的部分和要填的值分开保存，得到一个模板对象。值是小刚，因为循环结束后，name
# 停在最后一个。好处是，别的程序可以先检查、处理，再拼起来。现在知道有它就行，平时用
# f-string。
# %% [17]
t = t"你好，{name}"
print(t.strings)
print(t.values)

# 深入一层：为什么大量拼接要用 join
# 实际测一下。perf_counter 来自标准库的 time，是一个精确的秒表，前后各读一次，
# 相减就是用了多少秒。拼接二十万个字，用了将近 1 秒。
# %% [18]
import time

start = time.perf_counter()
s = ""
for i in range(200_000):
    s += "字"
print(time.perf_counter() - start)

# 换一种做法：先把每一段放进列表，最后用 join 一次合并。它会先算好总长度，只申请一次内存，
# 每个字只抄一次。
# %% [19]
start = time.perf_counter()
parts = []
for i in range(200_000):
    parts.append("字")
s = "".join(parts)
print(time.perf_counter() - start)

# 三个常见坑
# 坑一，最常见：调用了方法，却没有接住结果。name.upper() 算出了大写，但是 name
# 自己没有变，因为字符串不能改，方法只能返回一个新的。要写成 name =
# name.upper()。
# %% [20]
name = "tom"
name.upper()
print(name)
name = name.upper()
print(name)

# 坑二，find 找不到返回 -1，而 -1 又是一个合法的位置，表示最后一个字符！忘了判断，
# 就会悄悄取错。想要找不到就报错，用 index。
# %% [21]
s = "hello"
s[s.find("z")]

# %% [22]
# s.index("z")

# 坑三，split 不写括号里的内容，和写一个空格，结果不一样。不写，是按任意多个空白拆，
# 首尾的也去掉；写一个空格，就严格按每一个空格拆，会多出空字符串。处理人写的文字，
# 通常用不写的那种。
# %% [23]
print(" a  b ".split())
print(" a  b ".split(" "))

# 练一练
# 答案是这样。先用 split 拆成单词；对每个单词，第一个字母用切片取出来，变大写，
# 再接上剩下的；最后用短横线 join 起来。
# %% [24]
words = []
for w in "the zen of python".split():
    words.append(w[0].upper() + w[1:])
"-".join(words)
