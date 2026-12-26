# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 22 集：插值、数值微积分与多项式

本集讲 NumPy 里的数值计算小工具：np.interp 一维线性插值；np.diff 相邻差与
np.gradient 中心差分求导，并与解析导数 cos x 比较误差；np.trapezoid 梯形公式求积分，
步长减半误差约变为四分之一；np.convolve 滑动平均；np.polynomial.Polynomial
的创建、求值、求导、积分、求根，以及用 Polynomial.fit 拟合二次曲线并用 convert()
换回常见形式。所有数据都在代码里直接写出或生成。

运行：在本文件夹里 ``uv run --with numpy python ep22_calculus_poly.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] np.interp：线性插值
import numpy as np

xp = np.array([1.0, 2.0, 3.0])
fp = np.array([10.0, 20.0, 40.0])
print(np.interp(2.5, xp, fp))
print(np.interp([1.5, 2.25], xp, fp))

# %% [2] 超出范围时取端点值
print(np.interp([0.0, 4.0], xp, fp))
print(np.interp([0.0, 4.0], xp, fp, left=np.nan, right=np.nan))

# %% [3] 应用：补上缺失的测量值
hour = np.arange(6.0)
temp = np.array([12.0, 13.5, np.nan, 17.0, np.nan, 18.0])
ok = ~np.isnan(temp)
filled = temp.copy()
filled[~ok] = np.interp(hour[~ok], hour[ok], temp[ok])
print(filled)

# %% [4] np.diff：相邻两个数的差
a = np.array([1, 4, 9, 16])
print(np.diff(a))
print(a.shape, np.diff(a).shape)

# %% [5] 准备数据：0 到 π 之间 9 个点
x = np.linspace(0, np.pi, 9)
h = x[1] - x[0]
y = np.sin(x)
print(x.round(3))
print(round(h, 4))

# %% [6] 用 diff 求导：向前差分
d = np.diff(y) / np.diff(x)
print(d.shape)
print(np.abs(d - np.cos(x[:-1])).max().round(3))

# %% [7] np.gradient：中心差分
g = np.gradient(y, x)
print(g.shape)
err = np.abs(g - np.cos(x))
print(err[1:-1].max().round(4))
print(err[[0, -1]].round(4))

# %% [8] 步长减半：误差变为约四分之一
x2 = np.linspace(0, np.pi, 17)
g2 = np.gradient(np.sin(x2), x2)
err2 = np.abs(g2 - np.cos(x2))[1:-1].max()
print(round(x2[1] - x2[0], 4))
print(err2.round(5))
print((err[1:-1].max() / err2).round(2))

# %% [9] 间隔不均匀时也能用
xu = np.array([0.0, 1.0, 3.0, 4.0])
print(np.gradient(xu**2, xu))
print(2 * xu)

# %% [10] np.trapezoid：梯形公式求积分
I = np.trapezoid(y, x)
print(I)
print(2 - I)

# %% [11] 步长减半：积分误差也约变为四分之一
I2 = np.trapezoid(np.sin(x2), x2)
print(2 - I2)
print(((2 - I) / (2 - I2)).round(2))

# %% [12] np.trapz 已经移除
try:
    np.trapz(y, x)
except AttributeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [13] np.convolve：滑动平均
s = np.array([2.0, 4.0, 9.0, 3.0, 5.0, 7.0])
k = np.ones(3) / 3
print(k.round(3))
print(np.convolve(s, k, mode="valid").round(2))

# %% [14] Polynomial：多项式对象
from numpy.polynomial import Polynomial

q = Polynomial([1, -3, 2])
print(q)
print(q(2))
print(q.roots())

# %% [15] 求导与积分
print(q.deriv())
print(q.integ())

# %% [16] 多项式的加法、乘法与 fromroots
X = Polynomial([0, 1])
print(q + X)
print(q * X)
print(Polynomial.fromroots([1, 2]))

# %% [17] Polynomial.fit：拟合二次曲线
xs = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
ys = np.array([1.1, -0.1, -0.9, 0.1, 3.0])
p = Polynomial.fit(xs, ys, deg=2)
print(p)

# %% [18] convert()：换回常见形式
pc = p.convert()
print(pc)
print(pc.coef.round(3))
print(p.roots().round(3))

# %% [19] 检查拟合：残差与预测
print((ys - p(xs)).round(3))
print(p(5).round(3))

# %% [20] 旧的 np.polyfit：系数顺序相反
print(np.polyfit(xs, ys, 2).round(3))

# %% [21] 练一练：先想结果，再运行
t = np.linspace(0, 1, 11)
v = 2 * t
print(np.trapezoid(v, t).round(3))
print(np.gradient(t**2, t)[5].round(3))
print(Polynomial([0, 0, 1]).deriv()(3))
