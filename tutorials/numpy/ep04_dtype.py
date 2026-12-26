# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 4 集：dtype：数字在内存里长什么样

本集认识 dtype：常用类型的位数和取值范围，同一串字节的两种读法，
整数溢出、浮点舍入、float64 转 float32 的误差，NumPy 2 的类型提升规则（NEP 50），
以及 astype 转换（含 NumPy 2.4 新增的 casting="same_value"）。
示例数据都在代码里直接写出（小气温表 temps：2 个城市 × 3 天 × 4 个时刻）。
运行时会看到两条 RuntimeWarning，它们是本集要演示的溢出警告。

运行：在本文件夹里 ``uv run --with numpy python ep04_dtype.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 导入 NumPy，看它自动选的类型
import numpy as np

print(np.array([1, 2, 3]).dtype)
print(np.array([1.0, 2]).dtype)
print(np.array([1 + 2j]).dtype)
print(np.array([True, False]).dtype)

# %% [2] 常用类型和它们占的字节数
names = [
    "bool",
    "int8",
    "int16",
    "int32",
    "int64",
    "uint8",
    "float32",
    "float64",
    "complex128",
]
for name in names:
    dt = np.dtype(name)
    print(f"{name:>10}  {dt.itemsize:>2} 字节  kind={dt.kind}")

# %% [3] 同样 8 个字节，两种读法
x = np.array([1.0])
print(x.view(np.uint8))
print(hex(x.view(np.uint64)[0]))
print(x.view(np.int64))

# %% [4] 整数能装多大：np.iinfo
for t in [np.int8, np.uint8, np.int64]:
    info = np.iinfo(t)
    print(t.__name__, info.min, info.max)

# %% [5] Python 的 int 没有上限
print(2**100)
big = np.array([2**100])
print(big.dtype)

# %% [6] 整数溢出：标量会警告
s = np.uint8(200) + np.uint8(100)
print(s)

# %% [7] 整数溢出：数组不出声
a = np.array([200, 250], dtype=np.uint8)
print(a + 100)
print((200 + 100) % 256, (250 + 100) % 256)

# %% [8] 浮点数：0.1 + 0.2
print(0.1 + 0.2)
print(0.1 + 0.2 == 0.3)
print(np.isclose(0.1 + 0.2, 0.3))
print(f"{0.1:.20f}")

# %% [9] float32 和 float64 的精度：np.finfo
print(np.finfo(np.float32).eps)
print(np.finfo(np.float64).eps)
print(np.float32(16777217.0))
print(np.float64(16777217.0))

# %% [10] temps 换成 float32
temps = np.array(
    [
        [[-6.2, -7.5, 0.9, -2.8], [-6.3, -8.0, 1.5, -2.1], [-4.8, -6.1, 2.7, -0.9]],
        [[12.1, 11.4, 18.6, 15.2], [12.8, 12.0, 19.3, 15.9], [11.5, 10.9, 17.8, 14.6]],
    ]
)
t32 = temps.astype(np.float32)
print(temps.nbytes, t32.nbytes)
print(t32[0, 0, 0].item())
diff = t32.astype(np.float64) - temps
err = np.abs(diff).max()
print(err)

# %% [11] NumPy 2 的类型提升（NEP 50）
print(repr(np.float32(3) + 3.0))
print(np.result_type(np.int8, np.float32))
print(np.result_type(np.int64, np.float32))

# %% [12] Python 整数装不下：直接报错
try:
    small = np.array([1], dtype=np.int8)
    print(small + 300)
except OverflowError as e:
    print(f"{type(e).__name__}: {e}")

# %% [13] astype：浮点转整数是截断
x = np.array([2.7, -2.7, 3.2])
print(x.astype(int))
print(np.round(x).astype(int))

# %% [14] casting='same_value'：数值会变就报错
try:
    ok = np.array([2.0, 3.0])
    print(ok.astype(np.int64, casting="same_value"))
    print(x.astype(np.int64, casting="same_value"))
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [15] 复数和布尔
z = np.array([3 + 4j])
print(z.itemsize, z.real, z.imag, np.abs(z))
flags = np.array([True, False, True])
print(flags.itemsize, flags.sum())
