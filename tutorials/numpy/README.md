# PyScience · NumPy 系列 配套代码

NumPy 系列是 PyScience 的子系列视频教程：从 ndarray 在内存里怎么存讲起，经过创建与索引、广播、
ufunc、归约、线性代数、随机数、FFT、文件读写和性能，最后带着实战经验回头再看 NumPy 的设计哲学。
它也是 [xarray 系列](../xarray/) 的“前传”。这里放每一集视频里演示的全部代码。

- 所有示例只用简单的模拟数据（城市气温、成绩、简单函数这类不需要专业背景的数据），由 `pyscience_np_data.py`
  按固定随机种子生成，每次运行结果完全相同；气温和成绩与 xarray 系列的数据数值完全一致；
- 代码在 **NumPy 2.5.5**（Python 3.13）上实际运行过，视频里的数字都是真实输出（计时结果和电脑有关）；
- NumPy 2.5 需要 Python 3.12 及以上。

## 运行

在本文件夹里运行（每一集都是一个独立的脚本）：

```bash
cd tutorials/numpy
uv run --with numpy python ep01_why_numpy.py
uv run --with numpy python ep02_design_philosophy.py
uv run --with numpy python ep03_ndarray_anatomy.py
uv run --with numpy python ep04_dtype.py
uv run --with numpy python ep05_strides.py
uv run --with numpy python ep06_views_copies.py
uv run --with numpy python ep07_creating_arrays.py
uv run --with numpy python ep08_indexing_slicing.py
uv run --with numpy python ep09_boolean_masks.py
uv run --with numpy python ep10_fancy_indexing.py
uv run --with numpy python ep11_shape_axis.py
```

或者在已经装好 NumPy 的环境里直接 `python ep01_why_numpy.py`。
脚本里的 `# %%` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。

## 分集

| 集 | 标题 | 代码 |
| --- | --- | --- |
| 第 1 集 | 列表不够用：为什么需要 NumPy | [`ep01_why_numpy.py`](ep01_why_numpy.py) |
| 第 2 集 | 设计哲学初见：内存、类型、整体运算与广播 | [`ep02_design_philosophy.py`](ep02_design_philosophy.py) |
| 第 3 集 | ndarray 解剖：shape、ndim、size、dtype 与 nbytes | [`ep03_ndarray_anatomy.py`](ep03_ndarray_anatomy.py) |
| 第 4 集 | dtype：数字在内存里长什么样 | [`ep04_dtype.py`](ep04_dtype.py) |
| 第 5 集 | 内存布局与 strides：多维数组怎么摆进一维内存 | [`ep05_strides.py`](ep05_strides.py) |
| 第 6 集 | 视图与副本：改了 b，a 为什么也变了 | [`ep06_views_copies.py`](ep06_views_copies.py) |
| 第 7 集 | 创建数组：从零、从规律、从已有数据 | [`ep07_creating_arrays.py`](ep07_creating_arrays.py) |
| 第 8 集 | 基本索引与切片 | [`ep08_indexing_slicing.py`](ep08_indexing_slicing.py) |
| 第 9 集 | 布尔索引与条件：用掩码挑数据 | [`ep09_boolean_masks.py`](ep09_boolean_masks.py) |
| 第 10 集 | 花式索引：用数组当下标 | [`ep10_fancy_indexing.py`](ep10_fancy_indexing.py) |
| 第 11 集 | 形状变换与 axis 的真正含义 | [`ep11_shape_axis.py`](ep11_shape_axis.py) |

## 示例数据

| 函数 | 内容 |
| --- | --- |
| `make_tiny()` | 0 到 23 的迷你整数数组，形状 (2, 3, 4)，与 xarray 系列第 1 集的迷你例子相同 |
| `make_temps()` | 4 个城市 1 月份逐小时气温 (4, 31, 24)，单位 °C，以及 city、day、hour 三个数组 |
| `make_scores()` | A 班 5 名学生第 1 次考试 3 门课的成绩，(5, 3) 整数数组 |
| `make_scores_all()` | 两个班 10 名学生 × 3 门课 × 3 次考试的成绩 (10, 3, 3)，缺考为 NaN |

后续各集用到的其他数据会陆续加入 `pyscience_np_data.py`。
