# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · NumPy 系列 第 32 集：回望设计哲学（下）：NumPy 在科学 Python 生态中的位置

回望设计哲学（下）：NumPy 在科学 Python 生态中的位置。
NumPy 是大家共用的数组层：pandas、matplotlib 等库都用 ndarray 交换数据；
自己写的类可以通过 __array__ 变成数组，通过 __array_ufunc__ 和 __array_function__ 接管 NumPy 函数；
np.from_dlpack 和别的库零复制地交换内存；按数组 API 标准写的函数，
可以不改代码地用在其他遵循标准的数组库上。最后回顾整个系列，给出后续学习路线。
pandas 需另外安装。

运行：在本文件夹里 ``uv run --with numpy --with pandas python ep32_numpy_ecosystem.py``
（NumPy 2.5.5，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 版本和数组 API 标准
import numpy as np

print(np.__version__)
print(np.__array_api_version__)

# %% [2] pandas 的底层也是数组
import pandas as pd

s = pd.Series([1.5, 2.5, 3.5], name="temp")
arr = s.to_numpy()
print(type(arr), arr.dtype)
print(np.sqrt(s).round(2).tolist())
print(type(np.sqrt(s)).__name__)


# %% [3] __array__：自己的类变成数组
class Celsius:
    def __init__(self, values):
        self.values = list(values)

    def __array__(self, dtype=None, copy=None):
        return np.array(self.values, dtype=dtype)


c = Celsius([20.5, 22.0, 19.5])
arr = np.asarray(c)
print(type(arr).__name__, arr.dtype)
print(arr.mean().round(2), np.max(c))


# %% [4] __array_ufunc__：接管 ufunc
class Logged:
    def __init__(self, data):
        self.data = np.asarray(data)

    def __array_ufunc__(self, ufunc, method, *inputs, **kwargs):
        print("调用了", ufunc.__name__)
        args = [x.data if isinstance(x, Logged) else x for x in inputs]
        return Logged(getattr(ufunc, method)(*args, **kwargs))


x = Logged([1.0, 4.0, 9.0])
print(np.sqrt(x).data)
print(np.add(x, 1).data)


# %% [5] __array_function__：接管其他函数
class Lazy:
    def __array_function__(self, func, types, args, kwargs):
        return f"{func.__name__} 交给 Lazy 处理"


print(np.mean(Lazy()))
print(np.concatenate([Lazy(), Lazy()]))

# %% [6] from_dlpack：零复制交换内存
a = np.arange(5.0)
b = np.from_dlpack(a)
print(b, np.shares_memory(a, b))
b[0] = 100
print(a[0])


# %% [7] 按数组 API 标准写函数
def standardize(x):
    xp = x.__array_namespace__()
    return (x - xp.mean(x)) / xp.std(x)


data = np.array([1.0, 2.0, 3.0, 4.0])
print(standardize(data).round(3))
print(data.__array_namespace__().__name__)

# %% [8] 练一练：先想结果，再运行
print(np.asarray(Celsius([1, 2, 3])).sum())
y = np.sqrt(Logged([16.0, 25.0]))
print(y.data)
print(np.sum(Lazy()))
