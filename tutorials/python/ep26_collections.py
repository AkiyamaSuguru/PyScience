# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 26 集：标准库里的专用容器：队列、计数器、默认字典与带名字的元组

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 26 集：标准库里的专用容器：
# 队列、计数器、默认字典与带名字的元组
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 排队：deque
# deque，读作 deck，是“双端队列”的意思。append 从右边进，popleft
# 从左边出。排在最前面的，就出来了。
# %% [1]
from collections import deque

queue = deque(["小明", "小红"])
queue.append("小刚")
print(queue.popleft(), "出来了")
queue

# 反过来也可以：appendleft，从左边插进去，比如有急事的人，先办；pop，
# 从右边拿走最后一个。两头，都能进出。
# %% [2]
queue.appendleft("老人")
print(queue)
print(queue.pop())
queue

# 比一比速度：十万个人的队伍，从前面出来一万个。列表要两秒左右，deque 不到千分之一秒。
# %% [3]
import timeit

a = "q = list(range(100_000))"
b = "from collections import deque; q = deque(range(100_000))"
print(timeit.timeit("q.pop(0)", a, number=10_000))
print(timeit.timeit("q.popleft()", b, number=10_000))

# 它还有一个很实用的参数：maxlen。设成 3，就最多只留 3 个，再往里放，最旧的自动出去。
# 很适合保存“最近几条记录”。
# %% [4]
recent = deque(maxlen=3)
for i in range(1, 6):
    recent.append(i)
    print(list(recent))

# 数次数：Counter
# 第 23 集，我们用字典自己写过计数。Counter 把这件事做成了一步：给它一串东西，
# 它就数好了。
# %% [5]
from collections import Counter

dice = [3, 6, 2, 6, 1, 6, 3]
c = Counter(dice)
c

# 最有用的是 most_common：出现最多的前几名，得到一个列表，每个元素是一对：东西和次数。
# %% [6]
print(c.most_common(2))
print(c[6], c[5])

# 文字也能数，因为字符串也能一个个取出来。一段话里每个词出现几次，先用 split 拆开就行。
# %% [7]
text = "the cat and the dog and the bird"
Counter(text.split()).most_common(2)

# 它既然是字典，字典的本领都有：用 items 遍历，用键取值；total 把所有次数加起来；
# 已经数过的，还能用 update 接着数。
# %% [8]
c.update([6, 6])
print(c[6], c.total())
for point, times in sorted(c.items()):
    print(point, "点：", "*" * times)

# 两个计数器，还能相加、相减：加，把次数加起来；减，次数减掉，不够减的就没有了。3.15
# 还新增了尖角，表示对称差：每样东西，两边次数差多少。
# %% [9]
x, y = Counter("aab"), Counter("abc")
print(x + y)
print(x - y)
print(x ^ y)

# 分组：defaultdict
# 分组的时候，总要先判断：这个组有没有？没有，就先放一个空列表。第 23 集用
# setdefault 解决过，defaultdict 更干净。
# %% [10]
from collections import defaultdict

students = [("小明", "一班"), ("小红", "二班"), ("小刚", "一班")]
groups = defaultdict(list)
for name, cls in students:
    groups[cls].append(name)
groups

# 给它 int，默认就是 0，因为 int() 交出 0。可以用来累加：比如每个班的总分。
# %% [11]
total = defaultdict(int)
for cls, score in [("一班", 85), ("二班", 92), ("一班", 78)]:
    total[cls] += score
print(dict(total))

# 带名字的元组：namedtuple
# 第 20 集讲过，元组很适合表示一条记录，可是用的时候，要记住 0 是城市，1 是气温。
# namedtuple 可以给每个位置起名字。
# %% [12]
from collections import namedtuple

Weather = namedtuple("Weather", ["city", "temp"])
r = Weather("上海", 8.5)
print(r)
print(r.city, r.temp)

# 它仍然是元组：能按位置取，能解包，能比较大小，也一样不能改。
# %% [13]
city, temp = r
print(city, r[0], isinstance(r, tuple))

# %% [14]
# r.temp = 9

# 想“改”一条记录，用 _replace，它造一条新的，换掉指定的那个，原来的不变。
# %% [15]
print(r._replace(temp=9.0))
print(r)

# 三个常见坑
# 坑一：defaultdict 只是“看一眼”，也会把键加进去。本来只有一个组，
# 取了一次不存在的“三班”，字典里就多了一个空的三班！只想看看有没有，要用 in，或者 get。
# %% [16]
g = defaultdict(list)
g["一班"].append("小明")
g["三班"]
print(dict(g))
print("四班" in g, g.get("五班"), len(g))

# 坑二：defaultdict 的括号里，写成了 list()。多了一对括号，
# 交给它的就是一个空列表，不是函数，马上报错：第一个参数，必须能调用，或者是 None。
# %% [17]
# defaultdict(list())

# 坑三：Counter 减过头。用减号，次数到 0 以下的，直接去掉；可是用 subtract
# 方法，会留下负数。要哪种，想清楚再用。
# %% [18]
a = Counter("a")
print(a - Counter("aab"))
a.subtract("aab")
print(a)

# 练一练
# 第一个，数次数，用 Counter；第二个，分组，而且不重复，用
# defaultdict(set)，每个人对应一个集合，用 add 往里放。
# %% [19]
visits = [("小明", "首页"), ("小红", "首页"), ("小明", "课程"),
          ("小明", "首页"), ("小红", "关于")]
pages = defaultdict(set)
count = Counter()
for who, page in visits:
    count[page] += 1
    pages[who].add(page)
print(count)
print(sorted(pages["小明"]))
