# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 18 集：列表（上）：能装任何东西的有序容器

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 18 集：列表（上）：能装任何东西的有序容器
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 创建、读取、修改
# 列表第 2 集就用过了，这里从头讲。方括号里，用逗号隔开，就是一个列表。空的方括号，是空列表；
# list 可以把别的东西，一个个拆开放进列表。
# %% [1]
cart = ["牛奶", "鸡蛋", "面包"]
print(cart, len(cart))
print([])
print(list("abc"))

# 按位置取，和字符串一样：从 0 开始数，-1 是最后一个，切片取一段。
# %% [2]
print(cart[0], cart[-1])
print(cart[0:2])

# 和字符串不同的是，列表能改。给某个位置赋值，就换掉了那一个，列表还是原来的列表。
# %% [3]
cart[1] = "鸭蛋"
cart

# 位置超出了范围，会报错 IndexError。list index out of range，
# 意思就是位置不存在。三个元素，最后一个的位置是 2，不是 3。
# %% [4]
# cart[3]

# 添加
# 最常用的是 append，在末尾加一个。
# %% [5]
cart = ["牛奶", "鸡蛋"]
cart.append("面包")
cart

# insert 插到中间：第一个是位置，第二个是内容。放到位置 0，就是插到最前面，
# 后面的全部往后挪一格。
# %% [6]
cart.insert(0, "苹果")
cart

# 想一次加好几个，用 extend。它把括号里的东西一个个取出来，依次加到末尾。
# %% [7]
cart.extend(["茶叶", "盐"])
cart

# append 和 extend 的区别，一定要看清楚。都给一个列表，append
# 把整个列表当成一个元素，放进去；extend 把它拆开，一个个放进去。
# %% [8]
a = [1, 2]
a.append([3, 4])
print(a, len(a))

b = [1, 2]
b.extend([3, 4])
print(b, len(b))

# 删除
# 删除有几种办法，看你手里有什么。知道位置，用 pop：它删掉那一个，还会把它交给你。括号里不写，
# 就删最后一个。
# %% [9]
cart = ["苹果", "牛奶", "鸡蛋", "面包"]
last = cart.pop()
first = cart.pop(0)
print(last, first, cart)

# 只知道内容，用 remove。它从头找，删掉第一个相同的，后面还有一样的，不会动。
# %% [10]
nums = [1, 2, 3, 2]
nums.remove(2)
nums

# 找不到就报错 ValueError。所以不确定的时候，先用 in 判断一下。
# %% [11]
# nums.remove(9)

# 第 4 集的 del，也能删：按位置，或者按切片，一次删一段。它只管删，不会把东西交给你。
# clear 是全部清空。
# %% [12]
nums = [10, 20, 30, 40, 50]
del nums[0]
del nums[1:3]
print(nums)
nums.clear()
print(nums)

# 最常见的用法：一个个收集
# 列表最常见的用法，是配合循环，一个个地收集结果。先准备一个空列表，循环里，符合条件的，就
# append 进去，最后得到的，就是筛选好的结果。
# %% [13]
scores = [85, 42, 92, 58, 78]
passed = []
for s in scores:
    if s >= 60:
        passed.append(s)
passed

# 加工也是一样的：取一个，算一算，放进新列表。第 28 集会学一种更短的写法，叫推导式，
# 做的事情就是这个。
# %% [14]
doubled = []
for s in passed:
    doubled.append(s * 2)
doubled

# 查找与排序
# 查找和字符串几乎一样：in 看在不在；index 看第一次出现在哪里，count 看有几个。
# %% [15]
scores = [85, 92, 78, 92]
print(92 in scores)
print(scores.index(92))
print(scores.count(92))

# 第 9 集用过的 sum、max、min，也都可以直接用在列表上。这些不是列表的方法，
# 而是内置函数，因为它们不只对列表有用。
# %% [16]
print(sum(scores), max(scores), min(scores))

# 排序有两种写法。sorted，第 16 集讲过，交出一个新的列表，原来的不变；sort
# 是列表自己的方法，就在原来的列表上排，不造新的。
# %% [17]
print(sorted(scores))
print(scores)
scores.sort()
print(scores)

# sort 也有 key 和 reverse，用法完全一样。reverse 单独作为方法，
# 是把列表原地倒过来，不排序。
# %% [18]
scores.sort(reverse=True)
print(scores)
scores.reverse()
print(scores)

# 两个列表能不能比较？两个等号，比的是内容：个数一样，每个位置都相等，就是 True；is
# 比的是身份，这两个是不同的对象，所以是 False。第 3 集讲过。
# %% [19]
a = [1, 2, 3]
b = [1, 2, 3]
print(a == b, a is b)

# 深入一层：列表里装的是箭头
# 深入一层：列表里面，到底装的是什么？看这个例子，里面有整数，有字符串，还有另一个列表。
# %% [20]
box = [1, "a", [2, 3]]
for x in box:
    print(type(x))

# 列表里面还有列表，怎么取到最里面？从左往右，一层层取：box[2] 先取到里面的列表，
# 再写一个方括号，取它的第 0 个。
# %% [21]
box = [1, "a", [2, 3]]
print(box[2])
print(box[2][0])

# 验证一下。一个很短的字符串，和一个一百万字的字符串，放进列表，两个列表的大小一样。
# %% [22]
import sys

print(sys.getsizeof(["a"]))
print(sys.getsizeof(["a" * 1_000_000]))

# 这也解释了一个现象：同一个列表，可以放进另一个列表两次。改其中一个，两个地方都变了，
# 因为它们是同一个对象。
# %% [23]
inner = [0]
box = [inner, inner]
box[0].append(1)
box

# 四个常见坑
# 坑一，就是开头的问题：sort 是在原来的列表上排，它自己交出的是 None。
# 再用原来的名字去接，名字就贴到了 None 上，排好的列表反而丢了。
# %% [24]
nums = [3, 1, 2]
nums = nums.sort()
print(nums)

# 坑二：一边循环，一边删除同一个列表，会漏掉元素，原因第 9 集讲过。正确的做法有两种：
# 循环它的一份副本，或者用一个新列表，收集要留下的。
# %% [25]
nums = [1, 2, 2, 3]
for n in nums.copy():
    if n == 2:
        nums.remove(n)
nums

# 坑三：不同类型混在一起，不能排序，因为整数和字符串，没有办法比大小。
# %% [26]
# [3, "a", 1].sort()

# 坑四：记错方法名，比如别的语言里叫 push。3.15 新增了提示：直接告诉你，Python
# 里叫 append。这个提示在终端里能看到：在 JupyterLab 里新建一个终端，
# python -c 后面，可以直接写一小段代码。
# 终端：
# ```text
# $ python -c "[].push(1)"
# Traceback (most recent call last):
#   File "<string>", line 1, in <module>
#     [].push(1)
#     ^^^^^^^
# AttributeError: 'list' object has no attribute 'push'. Did you mean '.append'?
# ```
# 练一练
# 一种做法：先用 sorted 排好，得到新列表，原来的不变；排好以后，最小的在开头，
# 最大的在末尾，用切片去掉头尾；再求平均。
# %% [27]
scores = [85, 92, 78, 60, 99]
middle = sorted(scores)[1:-1]
print(middle, sum(middle) / len(middle))
print(scores)
