# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 18 集：线性代数（上）：矩阵乘法与 einsum

本集讲线性代数的上半部分：逐元素乘法 * 与矩阵乘法 @（np.matmul）的区别；
矩阵乘法的公式和形状规则；成绩矩阵 @ 学分向量求加权总分；一维数组做 @；
np.dot、np.vdot、np.vecdot、np.matvec、np.vecmat（2.2 新增）、np.outer；
三维数组上的批量矩阵乘法与 .mT；用 np.einsum 写矩阵乘法、迹、转置和批量点积。
所有矩阵都是直接敲出来的小数组。

运行：在本文件夹里 ``uv run --with numpy python ep18_matmul_einsum.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 敲出两个 2 × 2 矩阵
import numpy as np

A = np.array([[1, 2], [3, 4]])
B = np.array([[5, 6], [7, 8]])
print(A.shape, B.shape)

# %% [2] * 是逐元素乘法
print(A * B)

# %% [3] @ 是矩阵乘法
print(A @ B)
print(np.matmul(A, B))

# %% [4] 按公式手算 (AB) 的第 0 行第 1 列
print(A[0, :], B[:, 1])
print(A[0, 0] * B[0, 1] + A[0, 1] * B[1, 1])
print(np.sum(A[0, :] * B[:, 1]))

# %% [5] 形状规则：(n, k) @ (k, m) → (n, m)
C = np.array([[1, 0, 2], [0, 1, 3]])
print(C.shape)
print((A @ C).shape)
print(A @ C)

# %% [6] 形状对不上会报错
try:
    bad = C @ A
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [7] 成绩矩阵 @ 学分向量 = 加权总分
scores = np.array([[80, 90, 70], [60, 75, 95], [88, 82, 79]])
credits = np.array([4, 3, 2])
total = scores @ credits
print(total)
print(total / credits.sum())

# %% [8] 和第 13 集的写法对照
print((scores * credits).sum(axis=1))

# %% [9] 一维数组做 @：不分行向量和列向量
v = np.array([1, 2])
print(A @ v)
print(v @ A)
print(v @ v)

# %% [10] np.dot 与 np.vdot
print(np.dot(A, B))
print(np.dot(v, v))
print(np.vdot(A, B))

# %% [11] np.vecdot：按最后一维两两做点积
P = np.array([[1, 2], [3, 4], [5, 6]])
Q = np.array([[1, 0], [0, 1], [1, 1]])
print(np.vecdot(P, Q))
print((P * Q).sum(axis=-1))

# %% [12] np.matvec 与 np.vecmat（NumPy 2.2 新增）
print(np.matvec(A, v))
print(np.vecmat(v, A))

# %% [13] np.outer：外积
u = np.array([1, 2, 3])
print(np.outer(u, v))
print(u[:, None] * v[None, :])

# %% [14] 三维数组：一次算一批矩阵乘法
M = np.array([[[1, 0], [0, 1]], [[2, 0], [0, 3]]])
print(M.shape)
R = M @ A
print(R.shape)
print(R)

# %% [15] .mT：只转置最后两维
S = np.arange(12).reshape(2, 2, 3)
print(S.shape, S.mT.shape, S.T.shape)
print(S.mT[0])

# %% [16] 高维时 np.dot 和 @ 规则不同
X = np.ones((2, 2, 3))
Y = np.ones((2, 3, 4))
print((X @ Y).shape)
print(np.dot(X, Y).shape)

# %% [17] einsum：把公式直接写成字符串
print(np.einsum("ik,kj->ij", A, B))
print(np.array_equal(np.einsum("ik,kj->ij", A, B), A @ B))

# %% [18] einsum：迹、转置、点积、按行求和
print(np.einsum("ii->", A), np.trace(A))
print(np.einsum("ij->ji", A))
print(np.einsum("i,i->", v, v))
print(np.einsum("ij->i", A))

# %% [19] einsum：批量矩阵乘法和批量点积
print(np.einsum("bik,kj->bij", M, A).shape)
print(np.einsum("ij,ij->i", P, Q))

# %% [20] 练一练：先想结果，再运行
E = np.array([[1, 1], [0, 1]])
print(E * E)
print(E @ E)
print(np.einsum("ij->j", E))
