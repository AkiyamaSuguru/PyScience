# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 23 集：日期时间与字符串

本集讲 NumPy 里的日期时间与字符串：np.datetime64 与 np.timedelta64（单位、加减、
单位换算、用 arange 生成日期、busday_count、is_busday、busday_offset、NaT）；
NumPy 2.5 起不写单位的 timedelta 已弃用、日期运算溢出会报 OverflowError；
定长字符串 '<U' 会截断，NumPy 2 的 StringDType 存变长字符串；
np.strings 模块的 upper、str_len、find、replace、startswith、slice。
所有数据都在代码里直接写出。

运行：在本文件夹里 ``uv run --with numpy python ep23_datetime_strings.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] np.datetime64：一个日期
import numpy as np

d = np.datetime64("2026-01-01")
print(d)
print(d.dtype)

# %% [2] 单位：从年到纳秒
m = np.datetime64("2026-01")
tm = np.datetime64("2026-01-01T08:30")
print(m, m.dtype)
print(tm, tm.dtype)
print(tm.astype("datetime64[D]"))

# %% [3] 日期在内部是整数
print(d.astype("int64"))
print(np.datetime64(0, "D"))

# %% [4] np.timedelta64：一段时间
print(d + np.timedelta64(30, "D"))
mar = np.datetime64("2026-03-01")
print(mar - d)
print(d + np.timedelta64(1, "W"))

# %% [5] 单位换算：天、小时、秒
t = np.timedelta64(90, "m")
print(t)
print(t / np.timedelta64(1, "h"))
print(np.timedelta64(1, "D") / np.timedelta64(1, "s"))
print(t.astype("timedelta64[h]"))

# %% [6] 不写单位：NumPy 2.5 起弃用
print(d + 30)

# %% [7] 月份和天不能直接相加
try:
    jan31 = np.datetime64("2026-01-31")
    print(jan31 + np.timedelta64(1, "M"))
except TypeError as e:
    print(f"{type(e).__name__}: {e}")

# %% [8] 按月计算要用月单位
print(m + np.timedelta64(1, "M"))

# %% [9] 把字符串数组转成日期
s = np.array(["2026-01-05", "2026-01-02"])
print(s.dtype)
ds = s.astype("datetime64[D]")
print(ds)
print(np.sort(ds))

# %% [10] 用 arange 生成一串日期
days = np.arange("2026-01-01", "2026-01-08", dtype="datetime64[D]")
print(days)
print(days.shape)

# %% [11] 配合气温：哪天最暖和
temps = np.array([3.1, 4.0, 2.2, 5.5, 6.0, 1.8, 2.5])
print(days[temps.argmax()])
print(days[temps < 3])

# %% [12] diff：两次测量隔了多久
when = np.array(
    ["2026-01-01T08:00", "2026-01-01T09:30", "2026-01-01T12:00"],
    dtype="datetime64[m]",
)
gap = np.diff(when)
print(gap)
print(gap / np.timedelta64(1, "h"))

# %% [13] 工作日：is_busday 与 busday_count
print(np.is_busday(days))
print(np.busday_count("2026-01-01", "2026-02-01"))
hol = ["2026-01-01"]
print(np.busday_count("2026-01-01", "2026-02-01", holidays=hol))

# %% [14] busday_offset：往后数 5 个工作日
print(np.busday_offset("2026-01-01", 5))

# %% [15] NaT：缺失的日期
x = np.array(["2026-01-01", "NaT", "2026-01-03"], dtype="datetime64[D]")
print(x)
print(np.isnat(x))

# %% [16] 溢出：NumPy 2.5 起会报错
try:
    big = np.timedelta64(2**62, "D")
    print(big * 4)
except OverflowError as e:
    print(f"{type(e).__name__}: {e}")

# %% [17] 定长字符串 '<U'：会截断
cities = np.array(["Shanghai", "Beijing", "Wuhan"])
print(cities.dtype)
cities[0] = "Guangzhou"
print(cities)

# %% [18] 指定 U5：更短
print(np.array(["Shanghai", "Beijing", "Wuhan"], dtype="U5"))

# %% [19] StringDType：变长字符串
S = np.dtypes.StringDType()
c = np.array(["Shanghai", "Beijing", "Wuhan"], dtype=S)
c[0] = "Guangzhou"
print(c)
print(c.dtype)

# %% [20] 代价：每个元素占多少字节
print(cities.dtype, cities.itemsize)
print(c.dtype, c.itemsize)

# %% [21] np.strings：对整个数组处理字符串
print(np.strings.upper(c))
print(np.strings.str_len(c))
print(np.strings.find(c, "h"))
print(np.strings.replace(c, "a", "A"))

# %% [22] strip：去掉两端的空格
raw = np.array(["  Wuhan ", "Beijing  "], dtype=S)
print(raw)
print(np.strings.strip(raw))

# %% [23] startswith 与 slice（2.3 新增）
print(np.strings.startswith(c, "Wu"))
print(np.strings.slice(c, 0, 3))
print(c + "!")

# %% [24] 排序与比较也能用
print(np.sort(c))
print(c == "Wuhan")

# %% [25] 练一练：先想结果，再运行
start = np.datetime64("2026-02-01")
print(start + np.timedelta64(28, "D"))
print(np.timedelta64(2, "h") / np.timedelta64(1, "m"))
ab = np.array(["ab", "cde"], dtype=S)
print(np.strings.str_len(ab))
