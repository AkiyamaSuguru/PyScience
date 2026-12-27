# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 28 集：实战一：二维热扩散模拟（有限差分）

实战一：二维热扩散模拟（有限差分）。50 × 50 的金属板，
中央 10 × 10 的区域加热到 100 度，四周保持 0 度。
用切片一次取出每个格点的上下左右邻居，写出循环版和切片版的一步更新，
核对结果一致并比较速度；
原地更新的坑：循环里会用到本步已经更新过的值；整体运算先算完右边再写回，
所以切片版的 += 是对的。
模拟 1000 步并保存几个时刻的快照，
用 matplotlib 画出温度分布；r = 0.3 时数值“爆炸”，
验证 r ≤ 1/4 的稳定性条件；
由稳定性条件算出允许的最大时间步长；用 np.save 保存结果。计时结果和电脑有关。

运行：在本文件夹里 ``uv run --with numpy --with matplotlib python ep28_heat_diffusion.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 一块 50 × 50 的金属板
import numpy as np

N = 50
T = np.zeros((N, N))
T[20:30, 20:30] = 100.0
print(T.shape)
print(T.max(), T.mean())

# %% [2] 小例子：5 × 5 的网格
A = np.arange(25).reshape(5, 5)
print(A)
print(A[1:-1, 1:-1])

# %% [3] 用切片取出上下左右邻居
print(A[:-2, 1:-1])
print(A[2:, 1:-1][0, 0])
print(A[1:-1, :-2][0, 0])
print(A[1:-1, 2:][0, 0])


# %% [4] 循环版：一个格点一个格点地算
def step_loop(T, r):
    new = T.copy()
    for i in range(1, N - 1):
        for j in range(1, N - 1):
            new[i, j] = T[i, j] + r * (
                T[i + 1, j] + T[i - 1, j] + T[i, j + 1] + T[i, j - 1] - 4 * T[i, j]
            )
    return new


# %% [5] 切片版：一次算完所有内部格点
def step_slice(T, r):
    new = T.copy()
    c = T[1:-1, 1:-1]
    new[1:-1, 1:-1] = c + r * (
        T[2:, 1:-1] + T[:-2, 1:-1] + T[1:-1, 2:] + T[1:-1, :-2] - 4 * c
    )
    return new


# %% [6] 两种写法结果一致
a = step_loop(T, 0.2)
b = step_slice(T, 0.2)
print(np.allclose(a, b))
print(b[19:22, 19:22])

# %% [7] 计时：循环版与切片版
import time


def best_ms(f, n=5):
    times = []
    for _ in range(n):
        t0 = time.perf_counter()
        f()
        times.append(time.perf_counter() - t0)
    return round(min(times) * 1000, 3)


print(best_ms(lambda: step_loop(T, 0.2), 3))
print(best_ms(lambda: step_slice(T, 0.2)))


# %% [8] 原地更新的坑：用到了本步的新值
def step_loop_inplace(T, r):
    T = T.copy()
    for i in range(1, N - 1):
        for j in range(1, N - 1):
            T[i, j] = T[i, j] + r * (
                T[i + 1, j] + T[i - 1, j] + T[i, j + 1] + T[i, j - 1] - 4 * T[i, j]
            )
    return T


wrong = step_loop_inplace(T, 0.2)
print(np.allclose(wrong, b))
print(np.abs(wrong - b).max().round(2))


# %% [9] 整体运算：先算完右边再写回
def step_slice_inplace(T, r):
    T = T.copy()
    T[1:-1, 1:-1] += r * (
        T[2:, 1:-1] + T[:-2, 1:-1] + T[1:-1, 2:] + T[1:-1, :-2] - 4 * T[1:-1, 1:-1]
    )
    return T


print(np.allclose(step_slice_inplace(T, 0.2), b))

# %% [10] 模拟 1000 步，保存快照
r = 0.2
U = T.copy()
snaps = [U.copy()]
for n in range(1, 1001):
    U = step_slice(U, r)
    if n in (100, 400, 1000):
        snaps.append(U.copy())
print(len(snaps))
print(np.array([s.max() for s in snaps]).round(1))

# %% [11] 总热量在减少
print(np.array([s.sum() for s in snaps]).round(0))
print(U[25, 25].round(2), U[0, 25])

# %% [12] 用 matplotlib 画出四个时刻
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 4, figsize=(12, 3.2))
for ax, s, n in zip(axes, snaps, [0, 100, 400, 1000]):
    im = ax.imshow(s, cmap="hot", vmin=0, vmax=100)
    ax.set_title(f"step {n}")
    ax.axis("off")
fig.colorbar(im, ax=axes, shrink=0.8)
plt.savefig("heat.png", dpi=100)

# %% [13] 中间一行的温度分布
for s in snaps:
    print(s[25, 15:35:2].round(0))

# %% [14] r = 0.3：数值爆炸
V = T.copy()
for _ in range(200):
    V = step_slice(V, 0.3)
print(np.abs(V).max())
print(np.sign(V[22:28, 22:28]).astype(int))

# %% [15] r = 0.25：刚好稳定
W = T.copy()
for _ in range(200):
    W = step_slice(W, 0.25)
print(np.abs(W).max().round(2))
print(W.min() >= 0)

# %% [16] 稳定性条件：允许的最大时间步长
alpha = 1e-4
dx = 0.01
dt_max = 0.25 * dx**2 / alpha
print(dt_max)
print(0.25 * (dx / 2) ** 2 / alpha)

# %% [17] 保存结果
np.save("heat_final.npy", U)
back = np.load("heat_final.npy")
print(back.shape, np.array_equal(back, U))

# %% [18] 练一练：先想结果，再运行
x = np.array([0, 0, 100, 0, 0.0])
x[1:-1] += 0.25 * (x[2:] + x[:-2] - 2 * x[1:-1])
print(x)
