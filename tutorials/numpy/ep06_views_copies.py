# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 6 集：视图与副本：改了 b，a 为什么也变了

本集分清视图和副本：哪些操作和原数组共用内存（视图），哪些会复制一份（副本），
怎样用 np.shares_memory 判断，.copy() 怎样避免意外修改，
以及 NumPy 2 里 np.array(copy=False) 和 np.asarray 的区别。示例是 5 名学生 3 门课的成绩 scores，
数据在代码里直接写出，fresh_scores() 每次返回一张新的成绩表。

运行：在本文件夹里 ``uv run --with numpy python ep06_views_copies.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 一个造成绩表的小函数
import numpy as np


def fresh_scores():
    return np.array(
        [
            [86, 70, 64],
            [72, 64, 82],
            [81, 78, 82],
            [80, 62, 73],
            [72, 67, 69],
        ]
    )


scores = fresh_scores()
print(scores)

# %% [2] 切出数学这一列，加 5 分
scores = fresh_scores()
print(scores[:, 1])
math = scores[:, 1]
math += 5
print(scores[:, 1])

# %% [3] 换个写法：math = math + 5
scores = fresh_scores()
math = scores[:, 1]
math = math + 5
print(scores[:, 1])
print(np.shares_memory(scores, math))

# %% [4] 想改原表：直接对切片赋值
scores = fresh_scores()
scores[:, 1] = scores[:, 1] + 5
print(scores[:, 1])

# %% [5] Python 列表的切片是副本
lst = [86, 70, 64]
part = lst[0:2]
part[0] = 100
print(lst)

# %% [6] NumPy 数组的切片是视图
arr = np.array([86, 70, 64])
part = arr[0:2]
part[0] = 100
print(arr)

# %% [7] 视图：共用同一块内存
scores = fresh_scores()
math = scores[:, 1]
print(np.shares_memory(scores, math))
print(math.strides, scores.strides)
print(scores.flags.owndata, math.flags.owndata)

# %% [8] 要独立的一份：.copy()
scores = fresh_scores()
math = scores[:, 1].copy()
math += 5
print(scores[:, 1])
print(np.shares_memory(scores, math))

# %% [9] 哪些是视图，哪些是副本
a = np.arange(12).reshape(3, 4)
print("切片", np.shares_memory(a, a[1:, ::2]))
print(".T", np.shares_memory(a, a.T))
print("ravel", np.shares_memory(a, a.ravel()))
print("flatten", np.shares_memory(a, a.flatten()))
print("花式索引", np.shares_memory(a, a[[0, 2]]))
print("布尔索引", np.shares_memory(a, a[a > 5]))
print("astype", np.shares_memory(a, a.astype(float)))

# %% [10] reshape：能视图就视图，不能就复制
r1 = a.reshape(4, 3)
r2 = a.T.reshape(12)
print(np.shares_memory(a, r1), np.shares_memory(a, r2))
print(r2)

# %% [11] .base 不一定指向你以为的那个数组
print(a.base)
print(r1.base is a, r1.base is a.base)

# %% [12] shares_memory 和 may_share_memory
c0 = a[:, 0]
c1 = a[:, 1]
print(np.may_share_memory(c0, c1))
print(np.shares_memory(c0, c1))

# %% [13] np.array 和 np.asarray
x = np.arange(3.0)
print(np.shares_memory(x, np.array(x)))
print(np.shares_memory(x, np.asarray(x)))
print(np.shares_memory(x, np.array(x, copy=False)))

# %% [14] NumPy 2：copy=False 的意思是“绝不复制”
try:
    lst = [1, 2, 3]
    y = np.array(lst, copy=False)
except ValueError as e:
    print(f"{type(e).__name__}: {e}")


# %% [15] 函数里改了切片，调用者的数据也变了
def add_bonus(s):
    s[:, 0] += 10


scores = fresh_scores()
print(scores[:, 0])
add_bonus(scores)
print(scores[:, 0])


# %% [16] 安全的写法：函数里先 copy
def add_bonus_safe(s):
    s = s.copy()
    s[:, 0] += 10
    return s


scores = fresh_scores()
new = add_bonus_safe(scores)
print(scores[:, 0])
print(new[:, 0])

# %% [17] 链式赋值：先花式索引再赋值，改的是临时副本
a = np.arange(12).reshape(3, 4)
a[[0, 2]][:, 0] = 99
print(a[:, 0])

# %% [18] 修正：把索引写在同一对中括号里
a[[0, 2], 0] = 99
print(a[:, 0])

# %% [19] 布尔索引放在等号左边是赋值，取出来再改就不算
b = np.arange(6)
b[b > 3] = 0
print(b)
part = b[b > 0]
part[:] = -1
print(b)

# %% [20] np.round 总是返回副本（NumPy 2.4 起）
z = np.arange(3)
print(np.shares_memory(z, np.round(z)))
