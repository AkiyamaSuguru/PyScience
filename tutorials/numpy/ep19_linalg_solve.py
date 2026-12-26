# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 19 集：线性代数（下）：解方程、特征值与最小二乘

本集讲线性代数的下半部分（np.linalg）：用 solve 解线性方程组，为什么不用 inv；
det、matrix_rank 与奇异矩阵；为什么 det 接近 0 不能说明矩阵奇异；norm 与 cond，
条件数很大时解对数据非常敏感；用 lstsq 做最小二乘直线拟合（弹簧拉力与伸长量）；
用 eigh 求对称矩阵的特征值与特征向量，NumPy 2.5 起 eig 总返回复数；svd 与条件数。
所有数据都是直接敲出来的小数组。

运行：在本文件夹里 ``uv run --with numpy python ep19_linalg_solve.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 买苹果和香蕉：写成矩阵
import numpy as np

A = np.array([[3.0, 2.0], [1.0, 2.0]])
b = np.array([19.0, 9.0])
print(A)
print(b)

# %% [2] np.linalg.solve：解方程组
x = np.linalg.solve(A, b)
print(x)
print(A @ x)
print(np.allclose(A @ x, b))

# %% [3] np.linalg.inv：逆矩阵
Ainv = np.linalg.inv(A)
print(Ainv)
print(Ainv @ A)
print(Ainv @ b)

# %% [4] np.linalg.det：行列式
print(np.linalg.det(A))
print(3.0 * 2.0 - 2.0 * 1.0)

# %% [5] 奇异矩阵：方程没有唯一解
try:
    Z = np.array([[1.0, 2.0], [2.0, 4.0]])
    print(np.linalg.det(Z))
    print(np.linalg.matrix_rank(Z))
    x2 = np.linalg.solve(Z, np.array([1.0, 2.0]))
except np.linalg.LinAlgError as e:
    print(f"{type(e).__name__}: {e}")

# %% [6] det 很小，不等于矩阵奇异
D = 1e-10 * np.eye(2)
print(D)
print(np.linalg.det(D))
print(np.linalg.matrix_rank(D))
print(np.linalg.solve(D, np.array([1e-10, 2e-10])))

# %% [7] np.linalg.norm：向量的长度
print(np.linalg.norm(np.array([3.0, 4.0])))
print(np.sqrt(3.0**2 + 4.0**2))

# %% [8] np.linalg.cond：条件数
print(np.linalg.cond(A))
print(np.linalg.cond(D))
H = np.array([[1.0, 1.0], [1.0, 1.0001]])
print(np.linalg.cond(H))

# %% [9] 条件数大：数据差一点，解差很多
print(np.linalg.solve(H, np.array([2.0, 2.0001])))
print(np.linalg.solve(H, np.array([2.0, 2.0002])))

# %% [10] 弹簧实验：拉力和伸长量
F = np.array([0.0, 1.0, 2.0, 3.0, 4.0, 5.0])
dl = np.array([0.1, 2.0, 4.1, 5.9, 8.2, 9.9])
M = np.column_stack([F, np.ones(6)])
print(M)

# %% [11] np.linalg.lstsq：最小二乘拟合
p, res, rank, sv = np.linalg.lstsq(M, dl)
k, b0 = p
print(p)
print(res)
print(rank)

# %% [12] 拟合结果和残差
dl_fit = M @ p
print(dl_fit.round(2))
print((dl - dl_fit).round(2))
print(np.sum((dl - dl_fit) ** 2))

# %% [13] np.linalg.eigh：对称矩阵的特征值
S = np.array([[2.0, 1.0], [1.0, 2.0]])
w, V = np.linalg.eigh(S)
print(w)
print(V)

# %% [14] 特征向量：只被拉伸，不被转动
v1 = V[:, 1]
print(S @ v1)
print(w[1] * v1)
e = np.array([1.0, 0.0])
print(S @ e)

# %% [15] NumPy 2.5 起 eig 总返回复数
r = np.linalg.eig(S)
print(r.eigenvalues)
print(r.eigenvalues.dtype)
print(np.linalg.eigvalsh(S))

# %% [16] np.linalg.svd：奇异值与条件数
U, s, Vt = np.linalg.svd(A)
print(s)
print(s.max() / s.min())
print(np.linalg.cond(A))

# %% [17] 练一练：先想结果，再运行
P = np.array([[2.0, 0.0], [0.0, 5.0]])
print(np.linalg.solve(P, np.array([4.0, 10.0])))
print(np.linalg.eigh(P).eigenvalues)
print(np.linalg.matrix_rank(np.array([[1.0, 1.0], [1.0, 1.0]])))
