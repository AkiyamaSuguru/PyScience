# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 9 集：让程序做判断和重复：if、while、for 与 match

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 9 集：让程序做判断和重复：
# if、while、for 与 match
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# if：如果……就……
# 先看最简单的判断。如果分数大于等于 60，就打印“及格”。if 后面写条件，最后加一个冒号；
# 下一行往右缩进四个空格，是条件成立时要做的事。
# %% [1]
score = 85
if score >= 60:
    print("及格")

# 不成立时想做另一件事，就加 else，意思是“否则”。要分好几档，就在中间加 elif，它是
# else if 的缩写，“否则，如果”。
# %% [2]
if score >= 90:
    print("优")
elif score >= 80:
    print("良")
elif score >= 60:
    print("及格")
else:
    print("不及格")

# 只是二选一时，可以写成一行，这叫条件表达式，上一集见过。读法是：给出“及格”，如果分数大于等于
# 60，否则，给出“不及格”。
# %% [3]
"及格" if score >= 60 else "不及格"

# 条件可以是任何对象，因为上一集讲过，任何对象都分真假。想问列表里有没有东西，直接写 if
# 加列表的名字就行。
# %% [4]
cart = []
if cart:
    print("购物车里有东西")
else:
    print("购物车是空的")

# for：一个一个取出来
# 现在把五个分数放进一个列表。要把它们一个一个拿出来处理，用 for。这一行读作：对于
# scores 里的每一个 s，做下面的事。
# %% [5]
scores = [85, 92, 58, 76, 64]
for s in scores:
    print(s)

# 用它来算总分。先准备一个 total，等于 0；每取出一个分数，就加进去；循环结束，total
# 就是总分 375。最后的 print 没有缩进，所以不在循环里，只运行一次。
# %% [6]
total = 0
for s in scores:
    total += s
print(total)

# 再找出最高分。先假设第一个就是最高的；然后每取出一个，如果比现在的最高分还高，就换成它。
# 循环里可以再放 if，缩进就更深一层。
# %% [7]
best = scores[0]
for s in scores:
    if s > best:
        best = s
print(best)

# 学会了原理，平时用现成的内置函数就行。sum 求和，max 求最大，min 求最小，
# 结果和自己写的一样。
# %% [8]
print(sum(scores), max(scores), min(scores))

# 想知道某个值在不在里面，用 in。它给出 True 或者 False。for 里的 in
# 和这里的 in，写法一样，但意思不同：一个是“从里面取”，一个是“在不在里面”。
# %% [9]
print(58 in scores)
print(100 in scores)

# range：依次给出一串整数
# 想重复固定的次数，用 range。range(5) 依次给出 0、1、2、3、4，一共五个，从
# 0 开始，不包括 5。
# %% [10]
for i in range(5):
    print(i)

# 如果又想要值，又想要它是第几个，用 enumerate，它每次给出两样：位置和值。
# 前面用两个名字接住，就像第 4 集讲的同时赋值。
# %% [11]
for i, s in enumerate(scores):
    print(i, s)

# 深入一层：循环里的名字
# 这就解释了两件事。第一，循环结束以后，s 还在，贴着最后一个值。
# %% [12]
for s in scores:
    pass
s

# 第二，在循环里给 s 重新赋值，改不了列表。s 等于 0，只是把标签挪走了，
# 列表里的箭头没有动过。这正是第 5 集的规则：换对象，只影响这一个名字。
# %% [13]
for s in scores:
    s = 0
scores

# while：条件成立就继续
# 例子：1 块钱，每年翻一倍，几年能超过 100 块？只要钱还不到 100，就继续：翻一倍，
# 年数加 1。7 年，128 块。
# %% [14]
money = 1
years = 0
while money <= 100:
    money *= 2
    years += 1
print(years, money)

# 中途退出：break、continue 和循环的 else
# 找到想要的东西，就不用再找了。break 的作用是：立刻退出整个循环。这里找第一个不及格的分数，
# 找到 58，就停下，后面的 76 和 64 根本没有看。
# %% [15]
for s in scores:
    if s < 60:
        print("找到了", s)
        break

# 那如果全都及格呢？循环后面可以加一个 else，它的意思是：循环正常走完，没有遇到 break，
# 才运行。换一组全及格的分数试试，就打印出“没有不及格的”。
# %% [16]
for s in [85, 92, 76]:
    if s < 60:
        print("找到了", s)
        break
else:
    print("没有不及格的")

# continue 是跳过这一次，直接进入下一轮。这里不及格的就跳过，只打印及格的分数。
# %% [17]
for s in scores:
    if s < 60:
        continue
    print(s)

# 两个较新的写法：:= 和 match
# 先看冒号等于，因为长得像海象的眼睛和牙，外号叫“海象运算符”。它在条件里顺便起一个名字：先算出
# scores 的长度，起名叫 n，再和 3 比较。后面就可以直接用 n，不用再算一遍。
# %% [18]
if (n := len(scores)) > 3:
    print(n)

# 再看 match，Python 3.10 加入的。它拿一个值，去和几种样子依次对照，对上哪一种，
# 就走哪一条。来处理几种简单的命令。
# %% [19]
command = ["add", "小明"]
match command:
    case ["add", name]:
        print("添加", name)
    case ["del", name]:
        print("删除", name)
    case _:
        print("看不懂")

# case 后面还可以加 if，叫“守卫”。这里的 n 能对上任何值，但是只有大于 0，
# 才走这一条。
# %% [20]
match 7:
    case 0:
        print("零")
    case n if n > 0:
        print("正数", n)
    case _:
        print("负数")

# 三个常见坑
# 坑一：缩进不对。该缩进的没有缩进，会报 IndentationError，缩进错误，它说：第
# 1 行的 if 后面，应该有一个缩进的代码块。同一块里的几行，缩进也必须一样多，统一用四个空格。
# %% [21]
# if score > 60:
# print("及格")

# 坑二：在条件里把两个等号写成一个。一个等号是起名字，不能放在 if 里，Python 会提醒你：
# 是不是想写两个等号？
# %% [22]
# if score = 85:
#     print(score)

# 坑三：一边循环，一边删除列表里的值。想把两个 2 都删掉，remove 是列表的方法，
# 删掉第一个等于它的值。结果还剩一个 2！
# %% [23]
nums = [1, 2, 2, 3]
for n in nums:
    if n == 2:
        nums.remove(n)
nums

# 所以记住：不要在循环里增删正在循环的列表。正确的做法是把要留下的放进一个新列表，第 18
# 集和第 28 集都会讲到。
# %% [24]
keep = []
for n in [1, 2, 2, 3]:
    if n != 2:
        keep.append(n)
keep

# 一句话记住
# 这一集对应理念四：看能做什么。for 能从列表里取，能从 range 里取，
# 也能从字符串里一个字一个字地取。它不关心对象是什么类型，只要对方会“一个一个地给”。
# 这背后的约定，第 29 集揭晓。
# %% [25]
for ch in "你好":
    print(ch)
