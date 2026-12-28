# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 7 集：创建数组：从零、从规律、从已有数据

本集讲创建数组的常用方法：从 Python 列表（np.array），从零开始（zeros、ones、full、empty、*_like），
从规律生成（arange、linspace、geomspace、eye、diag、fromfunction），以及用 meshgrid 生成二维网格。
重点是 arange 用浮点步长的坑、empty 不等于 zeros、full_like 沿用原数组的 dtype、
meshgrid 默认 indexing="xy" 会交换前两维。示例只用简单数列、九九乘法表和 z = x² + y² 的网格。

运行：在本文件夹里 ``uv run --with numpy python ep07_creating_arrays.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 导入 NumPy，从列表创建：np.array
import numpy as np

a = np.array([1, 2, 3])
b = np.array([[1, 2, 3], [4, 5, 6]])
c = np.array([1, 2, 3.5])
print(a, a.dtype)
print(b.shape)
print(c, c.dtype)

# %% [2] 创建时就指定 dtype
d = np.array([1, 2, 3], dtype=np.float32)
print(d, d.dtype)

# %% [3] 从 range 创建
print(np.array(range(5)))

# %% [4] 常见的坑：把生成器交给 np.array
g = np.array(k * k for k in range(5))
print(g, g.dtype, g.shape)

# %% [5] 生成器要用 np.fromiter
print(np.fromiter((k * k for k in range(5)), dtype=int))

# %% [6] 常见报错：每行长度不一样
try:
    r = np.array([[1, 2, 3], [4, 5]])
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [7] 从零开始：zeros、ones、full
print(np.zeros(4))
print(np.ones((2, 3), dtype=int))
print(np.full((2, 3), 7.5))

# %% [8] 常见报错：形状要写成元组
try:
    z = np.zeros(2, 3)
except TypeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [9] empty：只分配内存，不填值
e = np.empty(5)
print(e)
e[:] = 0
print(e)

# %% [10] *_like：照着已有数组的形状和 dtype
t = np.array([[1, 2, 3], [4, 5, 6]])
print(np.zeros_like(t))
print(np.full_like(t, 0.5))
print(np.full_like(t, 0.5, dtype=float))

# %% [11] arange：和 range 一样，不含终点
print(np.arange(5))
print(np.arange(2, 10, 2))
print(np.arange(10, 0, -3))

# %% [12] arange 的 dtype 跟着参数走
print(np.arange(5.0))
print(np.arange(5, dtype=float))

# %% [13] 常见报错：步长写成 0
try:
    np.arange(0, 5, 0)
except ZeroDivisionError as e:
    print(f"{type(e).__name__}: {e}")

# %% [14] arange 用浮点步长的坑
x1 = np.arange(0, 1, 0.1)
print(len(x1), x1[-1])
x2 = np.arange(1, 1.3, 0.1)
print(x2)

# %% [15] 为什么多出一个点
print((1.3 - 1) / 0.1)
print(np.ceil((1.3 - 1) / 0.1))

# %% [16] linspace：给点数，默认包含终点
x = np.linspace(0, 1, 11)
print(x)
print(len(x))

# %% [17] linspace 的 endpoint 和 retstep
print(np.linspace(0, 1, 5, endpoint=False))
x, step = np.linspace(0, 1, 11, retstep=True)
print(step)

# %% [18] geomspace 和 logspace：等比数列
print(np.geomspace(1, 1000, 4))
print(np.logspace(0, 3, 4))

# %% [19] eye、identity 和 diag
print(np.eye(3, dtype=int))
print(np.eye(3, k=1, dtype=int))
print(np.diag([1, 2, 3]))

# %% [20] diag 用在二维数组上：取出对角线
m = np.arange(9).reshape(3, 3)
print(np.diag(m))
print(np.diag(m).flags.writeable)

# %% [21] fromfunction：用下标算出每个元素（九九乘法表）
table = np.fromfunction(lambda i, j: (i + 1) * (j + 1), (9, 9), dtype=int)
print(table[:3, :5])
print(table[8, 8])

# %% [22] 函数收到的是整组下标，不是一个数
_ = np.fromfunction(lambda i, j: print(i.shape, j.shape) or i, (2, 3))

# %% [23] 常见报错：在函数里写 if
try:

    def bad(i, j):
        if i > j:
            return 1
        return 0

    np.fromfunction(bad, (3, 3))
except ValueError as e:
    print(f"{type(e).__name__}: {e}")


# %% [24] 修正：用 np.where 代替 if
def good(i, j):
    return np.where(i > j, 1, 0)


print(np.fromfunction(good, (3, 3), dtype=int))

# %% [25] meshgrid：把两条坐标轴铺成网格
x = np.linspace(-2, 2, 5)
y = np.linspace(-1, 1, 3)
X, Y = np.meshgrid(x, y)
print(X.shape, Y.shape)
print(X)
print(Y)

# %% [26] 在网格上算 z = x² + y²
Z = X**2 + Y**2
print(Z)

# %% [27] indexing='ij'：第一维对应 x
Xi, Yi = np.meshgrid(x, y, indexing="ij")
print(Xi.shape)
print(type(np.meshgrid(x, y)))

# %% [28] 变体写法：np.mgrid
Xm, Ym = np.mgrid[-2:2:5j, -1:1:3j]
print(Xm.shape)
print(Xm[:, 0], Ym[0])

# %% [29] 不推荐：在循环里一个个追加
out = np.array([])
for k in range(5):
    out = np.append(out, k**2)
print(out)

# %% [30] 推荐：先定好形状和 dtype，再填值
out = np.zeros(5, dtype=int)
for k in range(5):
    out[k] = k**2
print(out)
print(np.arange(5) ** 2)
