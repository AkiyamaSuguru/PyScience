# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 46 集：对象什么时候被回收：引用计数与垃圾回收

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 46 集：对象什么时候被回收：引用计数与垃圾回收
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 引用计数
# sys.getrefcount，看这个数字。要注意：它的绝对大小，会随版本变化，
# 还会把查看的这一次也算进去，所以我们只看它怎么增、怎么减。
# %% [1]
import sys

a = [1, 2]
print(sys.getrefcount(a))
b = a
print(sys.getrefcount(a))
box = [a, a]
print(sys.getrefcount(a))

# 反过来，del b，撕掉一个名字，减一；清空那个列表，再减二。
# %% [2]
del b
print(sys.getrefcount(a))
box.clear()
print(sys.getrefcount(a))

# 减到零，当场收走
# 怎么亲眼看到，它离开的那一刻？类里面，有一个特殊方法 __del__，对象要被收走的时候，
# 会调用它。我们让它打印一句话。
# %% [3]
class Node:
    def __init__(self, name):
        self.name = name

    def __del__(self):
        print("收走", self.name)

# 造一个对象，贴两个名字。撕掉第一个，什么也没有发生，撕掉第二个，马上就收走了，一点都不等。
# %% [4]
n = Node("甲")
m = n
del n
print("还有 m")
del m
print("完")

# 函数里的局部名字，也是这样。函数一结束，局部名字都没有了，里面的对象，也就跟着走了。
# %% [5]
def work():
    t = Node("局部的")
    print("函数里")

work()
print("函数外")

# 把名字贴到别的对象上，也一样：原来的那个，少了一个引用，到了零，就收走。这是理念二：名字和引用，
# 决定了对象能活多久。
# %% [6]
x = Node("旧的")
x = None

# 互相指着，怎么办
# 用代码试一试。两个名字都撕掉以后，没有打印“收走”，说明它们还在；gc.collect()，
# 让垃圾回收器马上打扫一次，这才收走了。
# %% [7]
import gc

a = Node("甲")
b = Node("乙")
a.friend = b
b.friend = a
del a, b
print("名字都撕掉了")
found = gc.collect()
print(found > 0)

# 弱引用：看得见，不留住
# 标准库的 weakref 模块，ref 造一个弱引用。想用的时候，写一对括号，拿到那个对象；
# 对象走了以后，再写括号，得到的就是 None。
# %% [8]
import weakref

x = Node("丙")
r = weakref.ref(x)
print(r().name)
del x
print(r())

# 最常见的用处，是做缓存。WeakValueDictionary，是一个字典，但是它的值，
# 都是弱引用：别的地方还在用，就能查到；没有人用了，这一项，就自己消失。
# %% [9]
cache = weakref.WeakValueDictionary()
pic = Node("图片")
cache["pic"] = pic
print(len(cache))
del pic
print(len(cache))

# 深入一层：三代，和永生对象
# isenabled，问它是不是开着；get_threshold，看它多久检查一次：第一个数，
# 是说新造的，比收走的，多出两千个，就检查第 0 代。这些数字，也会随版本变化。
# %% [10]
print(gc.isenabled())
print(gc.get_threshold())

# 再看一个奇怪的数字。None 的引用计数，是 32 亿多！当然没有这么多人在用它。
# 这是一个固定的记号，意思是：我永远不走，不用数了。
# %% [11]
print(sys.getrefcount(None))
print(sys.getrefcount(5))

# 三个常见坑
# 坑三：无意中，把东西一直留着。比如一个全局的列表，不停地往里加，从来不清，有名字指着它，
# 里面的每一个，都走不了。程序越跑越占内存，多半是这样。
# %% [12]
log = []
for i in range(3):
    log.append(Node(f"第 {i} 条"))
print("都还在")

# 清空这个列表，它们就一起走了。
# %% [13]
log.clear()

# 练一练
# 撕掉 p 的时候，列表还指着 A，所以先打印 1；从列表里拿掉 A，又没有人接住它，计数到零，
# 收走 A；然后打印 2。B 还在列表里，没有走。
# %% [14]
p = Node("A")
q = [p]
del p
print("1")
q.append(Node("B"))
q.pop(0)
print("2")
