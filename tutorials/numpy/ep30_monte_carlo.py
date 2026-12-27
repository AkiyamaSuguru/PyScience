# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 30 集：实战三：蒙特卡洛模拟

实战三：蒙特卡洛模拟。在单位正方形里随机撒点，用落在四分之一圆内的比例估算 π（π ≈ 4M/N）；
重复多次看误差，在双对数图上验证误差按 1/√N 下降，并用伯努利分布的标准差解释 1.64/√N；
一次模拟 1000 条一维随机游走，验证平均位移平方与步数成正比；
样本太多时分块计算，避免内存不够；用同样的思路做蒙特卡洛积分。画图用 matplotlib（需另外安装）。

运行：在本文件夹里 ``uv run --with numpy --with matplotlib python ep30_monte_carlo.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 先撒 10 个点
import matplotlib.pyplot as plt
import numpy as np

rng = np.random.default_rng(0)
x = rng.random(10)
y = rng.random(10)
print(x.round(2))
print(y.round(2))

# %% [2] 哪些点落在圆里
r2 = x**2 + y**2
inside = r2 < 1
print(inside)
M = inside.sum()
print(M, 4 * M / 10)

# %% [3] 点越多越准
for N in [100, 10_000, 1_000_000]:
    x = rng.random(N)
    y = rng.random(N)
    pi_hat = 4 * np.mean(x**2 + y**2 < 1)
    print(N, pi_hat, abs(pi_hat - np.pi).round(4))

# %% [4] 画出来看看
x = rng.random(2000)
y = rng.random(2000)
inside = x**2 + y**2 < 1
fig, ax = plt.subplots(figsize=(4, 4))
ax.scatter(x[inside], y[inside], s=2, c="tab:orange")
ax.scatter(x[~inside], y[~inside], s=2, c="tab:blue")
ax.set_aspect("equal")
plt.savefig("pi.png", dpi=80)
print(inside.sum(), 4 * inside.mean())


# %% [5] 写成函数
def estimate_pi(N, rng):
    x = rng.random(N)
    y = rng.random(N)
    return 4 * np.mean(x**2 + y**2 < 1)


rng = np.random.default_rng(1)
print(estimate_pi(10_000, rng), estimate_pi(10_000, rng))

# %% [6] 同一个 N 重复 20 次
Ns = 10 ** np.arange(2, 7)
print(Ns)
err = []
for N in Ns:
    e = [abs(estimate_pi(N, rng) - np.pi) for _ in range(20)]
    err.append(np.mean(e))
err = np.array(err)
print(err.round(5))

# %% [7] 双对数图：斜率是 −1/2
fig, ax = plt.subplots(figsize=(5, 3.5))
ax.loglog(Ns, err, "o-", label="mean error")
ax.loglog(Ns, 1.3 / np.sqrt(Ns), "--", label="1.3 / sqrt(N)")
ax.set_xlabel("N")
ax.legend()
fig.tight_layout()
plt.savefig("err.png", dpi=80)
slope, b = np.polyfit(np.log10(Ns), np.log10(err), 1)
print(round(slope, 2))

# %% [8] 为什么是 1/√N
p = np.pi / 4
coef = 4 * np.sqrt(p * (1 - p))
print(round(p, 4), round(coef, 3))
est = [estimate_pi(10_000, rng) for _ in range(200)]
print(np.std(est).round(4))
print(round(1.642 / np.sqrt(10_000), 4))

# %% [9] 固定种子：结果可以重复
a = estimate_pi(1000, np.random.default_rng(42))
b = estimate_pi(1000, np.random.default_rng(42))
c = estimate_pi(1000, np.random.default_rng(7))
print(a, b, c)

# %% [10] 1000 条随机游走
rng = np.random.default_rng(0)
steps = rng.choice([-1, 1], size=(1000, 100))
pos = steps.cumsum(axis=1)
print(steps.shape, pos.shape)
print(steps[0, :8])
print(pos[0, :8])

# %% [11] 平均位移平方 ≈ 步数
print(pos[:, -1].mean().round(2))
msd = (pos**2).mean(axis=0)
n = np.arange(1, 101)
print(msd[[0, 9, 49, 99]].round(1))
print(np.polyfit(n, msd, 1).round(2))

# %% [12] 画出游走和平均位移平方
fig, axes = plt.subplots(1, 2, figsize=(8, 3))
for k in range(5):
    axes[0].plot(n, pos[k])
axes[0].set_title("5 walks")
axes[1].plot(n, msd, label="mean of pos**2")
axes[1].plot(n, n, "--", label="n")
axes[1].legend()
plt.savefig("walk.png", dpi=80)

# %% [13] 样本太多：先算内存
N = 100_000_000
print(N * 8 * 2 / 1e9, "GB")
chunk = 1_000_000
print(chunk * 8 * 2 / 1e6, "MB")


# %% [14] 分块计算
def pi_chunked(N, chunk, rng):
    hits = 0
    done = 0
    while done < N:
        n = min(chunk, N - done)
        x = rng.random(n)
        y = rng.random(n)
        hits += np.count_nonzero(x**2 + y**2 < 1)
        done += n
    return 4 * hits / N


r = np.random.default_rng(3)
print(pi_chunked(10_000_000, 1_000_000, r))
r = np.random.default_rng(3)
print(pi_chunked(2_500, 1_000, r))

# %% [15] 蒙特卡洛积分
rng = np.random.default_rng(5)
u = rng.random(100_000)
mc = np.mean(np.exp(-(u**2)))
xs = np.linspace(0, 1, 1001)
tr = np.trapezoid(np.exp(-(xs**2)), xs)
print(mc.round(4), tr.round(4), abs(mc - tr).round(4))

# %% [16] 练一练：先想结果，再运行
r1 = np.random.default_rng(1).random(3)
r2 = np.random.default_rng(1).random(3)
print(np.array_equal(r1, r2))
s = np.array([1, 1, -1, 1, -1, -1])
print(s.cumsum())
x = np.array([0.1, 0.9, 0.6])
y = np.array([0.2, 0.8, 0.9])
print(round(4 * np.mean(x**2 + y**2 < 1), 2))
