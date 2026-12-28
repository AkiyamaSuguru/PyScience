# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 10 集：花式索引：用数组当下标

本集讲花式索引：用整数数组当下标。结果的形状等于索引数组的形状；两个索引数组是“逐点配对”，
要取子矩阵用 np.ix_；花式索引取值得到副本、赋值会写回原数组；用 argsort 给成绩表排序，
用 argmax 和 take_along_axis 取出每人最高分，用 put_along_axis 按同样的下标写回；
重复下标赋值的坑和 np.add.at；切片和花式索引混用时的维度顺序。示例是 5 名学生 3 门课的成绩 scores。

运行：在本文件夹里 ``uv run --with numpy python ep10_fancy_indexing.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 导入 NumPy，敲出成绩表
import numpy as np

scores = np.array(
    [
        [86, 70, 64],
        [72, 64, 82],
        [81, 78, 82],
        [80, 62, 73],
        [72, 67, 69],
    ]
)
print(scores)

# %% [2] 一维：用列表当下标
x = np.arange(10, 20)
print(x[[1, 5, 7]])
print(x[[7, 1, 1]])
print(x[[-1, 0]])

# %% [3] 结果的形状 = 索引数组的形状
idx = np.array([[0, 1], [8, 9]])
print(x[idx])
print(x[idx].shape)

# %% [4] 二维：挑行、挑列、重排
print(scores[[0, 2]])
print(scores[:, [2, 0]])

# %% [5] 两个索引数组：逐点配对
print(scores[[0, 2], [1, 2]])

# %% [6] np.ix_：取子矩阵
print(scores[np.ix_([0, 2], [1, 2])])

# %% [7] np.ix_ 做了什么
r, c = np.ix_([0, 2], [1, 2])
print(r.shape, c.shape)

# %% [8] 常见报错：两个索引数组长度不同
try:
    picked = scores[[0, 1, 2], [0, 1]]
except IndexError as e:
    print(f"{type(e).__name__}: {e}")

# %% [9] 取值是副本，赋值写回原数组
c = scores[[0, 2]]
c[0, 0] = 0
print(scores[0, 0])
s2 = scores.copy()
s2[[0, 2], 0] = 100
print(s2[:, 0])

# %% [10] argsort：按总分给成绩表排序
total = scores.sum(axis=1)
order = np.argsort(total)[::-1]
print(total)
print(order)
print(scores[order])

# %% [11] 名字跟着一起排
names = np.array(["A01", "A02", "A03", "A04", "A05"])
print(names[order])
print(total[order])

# %% [12] 反过来：每个学生排第几名
rank = np.empty_like(order)
rank[order] = np.arange(1, 6)
print(rank)

# %% [13] argmax：每人最高分是哪一科
best = np.argmax(scores, axis=1)
print(best)
print(scores[np.arange(5), best])

# %% [14] 查表：用下标数组取名字
subjects = np.array(["Chinese", "Math", "English"])
print(subjects[best])

# %% [15] take_along_axis：按下标数组沿某一轴取值
print(best[:, None].shape)
print(np.take_along_axis(scores, best[:, None], axis=1))

# %% [16] put_along_axis：沿一个轴按下标写回
s3 = scores.copy()
print(np.put_along_axis(s3, best[:, None], 100, axis=1))
print(s3)

# %% [17] np.take：按轴取
print(np.take(scores, [0, 2], axis=1))

# %% [18] 布尔掩码和整数下标可以互换
mask = scores < 70
print(scores[np.nonzero(mask)])
print(np.flatnonzero(mask))
print(scores.ravel()[np.flatnonzero(mask)])

# %% [19] 重复下标赋值的坑
a = np.zeros(5, dtype=int)
a[[0, 0, 1]] += 1
print(a)

# %% [20] np.add.at：重复的下标都算上
b = np.zeros(5, dtype=int)
np.add.at(b, [0, 0, 1], 1)
print(b)

# %% [21] 切片和花式索引混用：维度顺序
a3 = np.arange(24).reshape(2, 3, 4)
print(a3[:, :, [0, 1]].shape)
print(a3[0, :, [0, 1]].shape)
print(a3[0][:, [0, 1]].shape)

# %% [22] 常见报错：下标越界
try:
    picked = scores[[0, 5]]
except IndexError as e:
    print(f"{type(e).__name__}: {e}")

# %% [23] 练一练：先想结果，再运行
print(scores[[1, 3], [0, 2]])
print(scores[np.ix_([1, 3], [0, 2])])
print(scores[[4, 4, 0]].shape)
