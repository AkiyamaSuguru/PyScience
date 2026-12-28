# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 14 集：通用函数 ufunc：逐元素运算的引擎

本集讲通用函数 ufunc：+ − × ÷ 背后就是 np.add、np.subtract、np.multiply、np.divide 这些
逐元素函数；常用的数学 ufunc（power、sqrt、exp、log、abs、maximum）；out= 把结果写进已有数组；
where= 只算选中的位置（必须配 out=，NumPy 2.4 起不配 out 会警告）；dtype= 指定计算类型；
ufunc 最常用的四个方法 reduce、accumulate、outer、at（另有 reduceat，本集不讲）；
np.vectorize 与 np.frompyfunc 只是写法方便，不会变快。
示例是直接敲出来的小数组和小气温表 temps（2 个城市 × 4 个时刻）。

运行：在本文件夹里 ``uv run --with numpy python ep14_ufunc.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 导入 NumPy；a + b 就是 np.add(a, b)
import numpy as np

a = np.array([1, 2, 3])
b = np.array([10, 20, 30])
print(a + b)
print(np.add(a, b))
print(type(np.add))

# %% [2] 四则运算和乘方
print(np.subtract(b, a))
print(np.multiply(a, b))
print(np.divide(b, a))
print(np.power(a, 2))

# %% [3] 开方、指数、对数
print(np.sqrt(np.array([1, 4, 9])))
x = np.array([0.0, 1.0, 2.0])
print(np.exp(x).round(3))
print(np.log(np.exp(x)))

# %% [4] 绝对值与逐个取较大值
d = np.array([-3, 5, -1])
print(np.abs(d))
print(np.maximum(d, 0))
print(np.maximum(a, np.array([2, 2, 2])))

# %% [5] ufunc 的输入和输出个数
print(np.add.nin, np.add.nout)
print(np.sqrt.nin, np.sqrt.nout)

# %% [6] 小气温表：摄氏度换成华氏度
temps = np.array([[-6.0, -1.5, 0.9, -3.2], [12.1, 15.8, 19.0, 14.6]])
c = np.multiply(temps, 9)
c = np.divide(c, 5)
fahr = np.add(c, 32)
print(fahr.round(1))
print(np.array_equal(fahr, temps * 9 / 5 + 32))

# %% [7] out=：把结果写进已有的数组
v = np.arange(5.0)
res = np.empty(5)
np.multiply(v, 2, out=res)
print(res)
np.multiply(v, 2, out=v)
print(v)

# %% [8] where=：只算选中的位置（不配 out 会警告）
w = np.array([1.0, 4.0, 9.0, -1.0])
r = np.sqrt(w, where=w >= 0)
print(r[:3])

# %% [9] where= 配 out=：没选中的位置是你给的值
res2 = np.full(4, np.nan)
np.sqrt(w, out=res2, where=w >= 0)
print(res2)

# %% [10] 不加 where：负数开方得到 nan 并警告
print(np.sqrt(w))

# %% [11] dtype=：指定计算用的类型
print(np.add(a, b).dtype)
print(np.add(a, b, dtype=np.float32))

# %% [12] reduce：沿一维用同一个运算“折叠”
print(np.add.reduce(a))
print(a.sum())
print(np.multiply.reduce(a))
print(np.maximum.reduce(np.array([3, 1, 4, 1, 5])))

# %% [13] reduce 也有 axis
m = np.arange(6).reshape(2, 3)
print(m)
print(np.add.reduce(m, axis=0))
print(np.add.reduce(m, axis=1))

# %% [14] accumulate：保留每一步的中间结果
print(np.add.accumulate(a))
rain = np.array([3, 0, 5, 2])
print(np.add.accumulate(rain))
print(np.maximum.accumulate(np.array([3, 1, 4, 1, 5])))

# %% [15] outer：两两组合
k = np.arange(1, 4)
print(np.multiply.outer(k, k))
print(np.add.outer(k, np.array([10, 20])))

# %% [16] 常见坑：重复下标只加一次
x = np.zeros(3, dtype=int)
x[[0, 0, 1]] += 1
print(x)

# %% [17] at：重复下标会累加
y = np.zeros(3, dtype=int)
np.add.at(y, [0, 0, 1], 1)
print(y)


# %% [18] np.vectorize：把普通函数包成逐元素函数
def grade(s):
    return "及格" if s >= 60 else "不及格"


g = np.vectorize(grade)
print(g(np.array([86, 55, 72])))

# %% [19] 它不是真正的 ufunc，也不会变快
print(type(g))
s = np.array([86, 55, 72])
print(np.where(s >= 60, "及格", "不及格"))

# %% [20] np.frompyfunc：得到 ufunc，但结果是 object 类型
h = np.frompyfunc(grade, 1, 1)
print(type(h))
print(h(s))
print(h(s).dtype)

# %% [21] 练一练：先想结果，再运行
print(np.subtract.reduce(np.array([10, 3, 2])))
print(np.multiply.accumulate(np.array([1, 2, 3, 4])))
print(np.maximum(np.array([1, 5, 3]), np.array([4, 2, 6])))
