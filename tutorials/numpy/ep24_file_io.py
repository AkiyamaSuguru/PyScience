# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 24 集：文件读写：npy、npz、文本与内存映射

本集讲 NumPy 的文件读写：np.save / np.load 存取 .npy，并打开文件头看看里面记录了什么；
np.savez / savez_compressed 一次存多个数组；allow_pickle 默认 False 的原因；
先用 Python 的 open 写出一个 CSV 文件并显示内容，再用 np.loadtxt 读进来
（delimiter、skiprows、usecols、dtype）；有缺失值时 loadtxt 报错，用 np.genfromtxt 得到 nan；
np.savetxt 的默认格式与 fmt、header；最后用 mmap_mode、np.memmap 和
np.lib.format.open_memmap 只读写大文件的一部分。运行后会在当前文件夹生成几个小文件。

运行：在本文件夹里 ``uv run --with numpy python ep24_file_io.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] np.save 与 np.load
import numpy as np

temps = np.array([[3.1, 4.0, 2.2], [5.5, 6.0, 1.8]])
np.save("temps.npy", temps)
back = np.load("temps.npy")
print(back)
print(np.array_equal(back, temps))

# %% [2] 打开 .npy 的文件头看一看
with open("temps.npy", "rb") as f:
    head = f.read(128)
print(head[:6])
print(head[10:].decode().strip())

# %% [3] 文件大小 = 文件头 + 数据
import os

print(os.path.getsize("temps.npy"))
print(temps.nbytes)

# %% [4] dtype 原样保留
a32 = np.arange(3, dtype=np.int32)
np.save("a32.npy", a32)
print(np.load("a32.npy").dtype)

# %% [5] 列优先的数组：fortran_order 为 True
f = np.asfortranarray(np.arange(6).reshape(2, 3))
np.save("f.npy", f)
with open("f.npy", "rb") as fh:
    print(fh.read(128)[10:].decode().strip())

# %% [6] np.savez：一次存多个数组
days = np.arange(3)
np.savez("data.npz", temps=temps, days=days)
d = np.load("data.npz")
print(d.files)
print(d["days"])
print(d["temps"].shape)

# %% [7] savez_compressed：压缩
z = np.zeros(100_000)
np.savez("z.npz", z=z)
np.savez_compressed("zc.npz", z=z)
print(os.path.getsize("z.npz"))
print(os.path.getsize("zc.npz"))

# %% [8] allow_pickle 默认是 False
try:
    obj = np.array([1, "a", [2, 3]], dtype=object)
    np.save("obj.npy", obj)
    np.load("obj.npy")
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [9] 先写出一个 CSV 文件，看看内容
text = "name,math,physics\nAnn,85,90\nBob,72,68\nCat,91,95\n"
with open("scores.csv", "w") as f:
    f.write(text)
with open("scores.csv") as f:
    print(f.read())

# %% [10] np.loadtxt：读数字列
s = np.loadtxt("scores.csv", delimiter=",", skiprows=1, usecols=(1, 2))
print(s)
print(s.dtype, s.shape)

# %% [11] 读文字列：dtype=str
names = np.loadtxt("scores.csv", delimiter=",", skiprows=1, usecols=0, dtype=str)
print(names)
print(names[s[:, 0].argmax()])

# %% [12] unpack=True：每列一个变量
math, phys = np.loadtxt(
    "scores.csv",
    delimiter=",",
    skiprows=1,
    usecols=(1, 2),
    unpack=True,
)
print(math)
print(phys)

# %% [13] 有人缺考：留空的格子
try:
    with open("gap.csv", "w") as f:
        f.write("name,math,physics\nAnn,85,90\nDan,,88\n")
    np.loadtxt("gap.csv", delimiter=",", skiprows=1, usecols=(1, 2))
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [14] np.genfromtxt：缺失值变成 nan
g = np.genfromtxt("gap.csv", delimiter=",", skip_header=1, usecols=(1, 2))
print(g)
print(np.nanmean(g, axis=0))

# %% [15] filling_values：用指定的值填空
g0 = np.genfromtxt(
    "gap.csv",
    delimiter=",",
    skip_header=1,
    usecols=(1, 2),
    filling_values=0,
)
print(g0)

# %% [16] np.savetxt：默认是科学计数法
np.savetxt("out.csv", s)
with open("out.csv") as f:
    print(f.read())

# %% [17] fmt、delimiter 与 header
np.savetxt(
    "out.csv",
    s,
    fmt="%.1f",
    delimiter=",",
    header="math,physics",
    comments="",
)
with open("out.csv") as f:
    print(f.read())

# %% [18] mmap_mode：不把整个文件读进内存
np.save("big.npy", np.arange(1_000_000.0))
m = np.load("big.npy", mmap_mode="r")
print(type(m).__name__, m.shape)
print(m[500_000:500_003])

# %% [19] np.memmap：直接读写原始二进制文件
w = np.memmap("raw.dat", dtype="float64", mode="w+", shape=(1000,))
w[:] = 2.0
w.flush()
r = np.memmap("raw.dat", dtype="float64", mode="r", shape=(1000,))
print(r.sum())
print(os.path.getsize("raw.dat"))

# %% [20] open_memmap：新建一个可以逐步写入的 .npy
o = np.lib.format.open_memmap("om.npy", mode="w+", dtype="float32", shape=(3, 4))
o[0] = 1
o.flush()
print(np.load("om.npy"))

# %% [21] 练一练：先想结果，再运行
a = np.arange(6).reshape(2, 3)
np.save("a.npy", a)
print(np.load("a.npy").shape)
print(os.path.getsize("a.npy") - a.nbytes)
