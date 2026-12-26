# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 21 集：FFT：从时间到频率

本集讲 FFT：复数入门；用 np.sin、np.pi 生成正弦信号（采样率 1000 Hz，时长 1 秒）；
离散傅里叶变换的公式；np.fft.fft、ifft、rfft、irfft；用 rfftfreq 生成频率轴；
找出 50 Hz 与 120 Hz 两个峰，幅值为什么要除以 N 再乘以 2；fftfreq 与 fftshift；
加噪声后仍能找到峰，去掉高频后用 irfft 还原；采样率不够时的混叠；norm 参数。
所有信号都在代码里直接生成。

运行：在本文件夹里 ``uv run --with numpy python ep21_fft.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 复数入门
import numpy as np

z = 3 + 4j
print(z.real, z.imag)
print(abs(z))
w = np.array([3 + 4j, 1j, 2.0])
print(np.abs(w))

# %% [2] np.sin 与 np.pi：一个 50 Hz 的正弦波
fs = 1000
N = 1000
t = np.arange(N) / fs
print(t[:4], t[-1])
x50 = np.sin(2 * np.pi * 50 * t)
print(x50[:5].round(3))

# %% [3] 两个正弦波叠加
x120 = 0.5 * np.sin(2 * np.pi * 120 * t)
x = x50 + x120
print(x.shape)
print(x[:5].round(3))

# %% [4] 4 个点的 FFT
s = np.array([1.0, 2.0, 0.0, -1.0])
S = np.fft.fft(s)
print(S)
print(np.fft.ifft(S).real)

# %% [5] 按公式算 X₁
n = np.arange(4)
X1 = np.sum(s * np.exp(-2j * np.pi * 1 * n / 4))
print(np.round(X1, 10))
print(S[1])

# %% [6] rfft：实数信号只算一半
X = np.fft.rfft(x)
print(X.shape)
f = np.fft.rfftfreq(N, d=1 / fs)
print(f[:5], f[-1])

# %% [7] 找出两个峰
amp = np.abs(X) / N * 2
top2 = np.argsort(amp)[-2:]
print(f[top2])
print(amp[top2].round(3))

# %% [8] 为什么除以 N 再乘以 2
print(np.abs(X).max().round(1))
print((np.abs(X).max() / N).round(3))
print((np.abs(X).max() / N * 2).round(3))

# %% [9] fft 与 fftfreq：正负频率
Xf = np.fft.fft(x)
print(Xf.shape)
ff = np.fft.fftfreq(N, d=1 / fs)
print(ff[:3], ff[499:502])
print(np.abs(Xf[50]).round(1), np.abs(Xf[-50]).round(1))

# %% [10] fftshift：只是重新排顺序
print(np.fft.fftfreq(8, d=1 / 8))
print(np.fft.fftshift(np.fft.fftfreq(8, d=1 / 8)))

# %% [11] 加噪声后还能找到峰吗
rng = np.random.default_rng(0)
xn = x + rng.normal(0, 0.5, size=N)
An = np.abs(np.fft.rfft(xn)) / N * 2
top2 = np.argsort(An)[-2:]
print(f[top2])
print(An[top2].round(2))
print(An.mean().round(3))

# %% [12] 去掉 150 Hz 以上，再用 irfft 还原
Y = np.fft.rfft(xn)
Y[f > 150] = 0
y = np.fft.irfft(Y, n=N)
print(y.shape)
print(np.sqrt(np.mean((xn - x) ** 2)).round(3))
print(np.sqrt(np.mean((y - x) ** 2)).round(3))

# %% [13] irfft(rfft(x)) 还原原信号
print(np.allclose(np.fft.irfft(np.fft.rfft(x), n=N), x))

# %% [14] 采样率不够：混叠
fs2 = 200
t2 = np.arange(fs2) / fs2
x2 = np.sin(2 * np.pi * 120 * t2)
A2 = np.abs(np.fft.rfft(x2)) / fs2 * 2
f2 = np.fft.rfftfreq(fs2, d=1 / fs2)
print(f2[-1])
print(f2[np.argmax(A2)], A2.max().round(3))

# %% [15] norm 参数
print(np.fft.fft(s))
print(np.fft.fft(s, norm="forward"))
print(np.fft.fft(s, norm="ortho"))

# %% [16] 练一练：先想结果，再运行
fs3 = 100
t3 = np.arange(100) / fs3
x3 = 2 * np.sin(2 * np.pi * 10 * t3)
A3 = np.abs(np.fft.rfft(x3)) / 100 * 2
f3 = np.fft.rfftfreq(100, d=1 / fs3)
print(f3[np.argmax(A3)], A3.max().round(3))
print(f3[1] - f3[0])
