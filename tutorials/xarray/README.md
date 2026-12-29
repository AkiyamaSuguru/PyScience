# PyScience · xarray 系列 配套代码

xarray 系列是 PyScience 的子系列视频教程：先讲 xarray 是什么、有哪四条设计理念，再一样一样讲工具，
最后用三个实战和两集回顾收尾。这里放每一集视频里演示的全部代码。

- 每个文件都是**自包含**的：数据在代码里直接写出、写成小 CSV 再读进来，或者用一行公式造出来，不依赖别的文件，也不用下载数据；
- 每一集开头先导入要用的库，用到的函数都在这一集或更早的集里讲过；
- 代码在 **xarray 2026.12.0**（NumPy 2.5.5、pandas 3.1.2、Python 3.13，Linux）上实际运行过，视频里的数字都是真实输出；
- xarray 2026.12.0 需要 Python 3.12 及以上。

## 运行

在本文件夹里运行（每一集都是一个独立的脚本，`uv run --with` 会临时装好需要的库）：

```bash
cd tutorials/xarray
uv run --with xarray python ep01_why_xarray.py
uv run --with xarray --with matplotlib python ep02_design_philosophy.py
uv run --with xarray python ep03_dataarray_anatomy.py
uv run --with xarray python ep04_dataset.py
uv run --with xarray python ep05_numpy_pandas.py
uv run --with xarray python ep06_indexing.py
uv run --with xarray python ep07_advanced_indexing.py
uv run --with xarray python ep08_reshape.py
uv run --with xarray python ep09_combine.py
uv run --with xarray python ep10_broadcast_align.py
uv run --with xarray python ep11_reduce_weight_cumulative.py
uv run --with xarray python ep12_groupby.py
uv run --with xarray --with scipy python ep13_time_series.py
uv run --with xarray --with matplotlib --with numbagg python ep14_rolling_coarsen.py
uv run --with xarray --with scipy --with matplotlib python ep15_interp_calculus.py
uv run --with xarray --with scipy --with matplotlib python ep16_fitting.py
uv run --with xarray --with matplotlib python ep17_plotting.py
uv run --with xarray --with netcdf4 python ep18_netcdf.py
uv run --with xarray --with netcdf4 --with dask --with zarr python ep19_zarr_batch.py
uv run --with xarray --with dask --with netcdf4 python ep20_dask.py
uv run --with xarray --with dask python ep21_apply_ufunc.py
uv run --with xarray --with pint-xarray --with cf-xarray python ep22_accessor.py
uv run --with xarray --with scipy --with matplotlib python ep23_indexes.py
uv run --with xarray --with netcdf4 --with zarr python ep24_datatree.py
uv run --with xarray --with netcdf4 --with matplotlib --with bottleneck python ep25_weather_pipeline.py
uv run --with xarray --with matplotlib --with bottleneck python ep26_scores_analysis.py
uv run --with xarray --with netcdf4 --with dask --with matplotlib python ep27_projectile_sweep.py
uv run --with xarray python ep28_design_review.py
uv run --with xarray --with dask --with pint-xarray --with scipy python ep29_ecosystem.py
```

或者在已经装好这些库的环境里直接 `python ep01_why_xarray.py`。
脚本里的 `# %%` 把代码分成单元，可以在 VS Code、PyCharm 里逐段运行，也可以逐格复制进 Jupyter 笔记本。
有意演示报错的地方，在脚本里写成了 `try` / `except`，会把报错信息打印出来，然后接着往下运行。

第 5、17、18、19、20、24、25、26、27 集会在当前文件夹里写出小文件（CSV、netCDF、Zarr 或图片），看完可以删掉。

## 分集

| 集 | 标题 | 代码 |
| --- | --- | --- |
| 第 1 集 | 裸数组的烦恼：为什么需要 xarray | [`ep01_why_xarray.py`](ep01_why_xarray.py) |
| 第 2 集 | 设计哲学初见：四条设计理念 | [`ep02_design_philosophy.py`](ep02_design_philosophy.py) |
| 第 3 集 | DataArray 解剖：数据、维度、坐标与属性 | [`ep03_dataarray_anatomy.py`](ep03_dataarray_anatomy.py) |
| 第 4 集 | Dataset：共享坐标的变量容器 | [`ep04_dataset.py`](ep04_dataset.py) |
| 第 5 集 | 与 NumPy、pandas 互通 | [`ep05_numpy_pandas.py`](ep05_numpy_pandas.py) |
| 第 6 集 | 索引四件套：isel、sel、loc 与 [] | [`ep06_indexing.py`](ep06_indexing.py) |
| 第 7 集 | 高级索引与掩码：逐点取值、where 与 query | [`ep07_advanced_indexing.py`](ep07_advanced_indexing.py) |
| 第 8 集 | 形状变换：转置、增减维度、stack 与 unstack | [`ep08_reshape.py`](ep08_reshape.py) |
| 第 9 集 | 组合数据：concat、merge 与 combine | [`ep09_combine.py`](ep09_combine.py) |
| 第 10 集 | 按名字广播与自动对齐 | [`ep10_broadcast_align.py`](ep10_broadcast_align.py) |
| 第 11 集 | 归约、加权与累积 | [`ep11_reduce_weight_cumulative.py`](ep11_reduce_weight_cumulative.py) |
| 第 12 集 | groupby 与 Grouper：拆分、应用、合并 | [`ep12_groupby.py`](ep12_groupby.py) |
| 第 13 集 | 时间序列：时间坐标、.dt 与 resample | [`ep13_time_series.py`](ep13_time_series.py) |
| 第 14 集 | 滑动窗口：rolling、coarsen 与 rolling_exp | [`ep14_rolling_coarsen.py`](ep14_rolling_coarsen.py) |
| 第 15 集 | 插值、重新索引与微积分 | [`ep15_interp_calculus.py`](ep15_interp_calculus.py) |
| 第 16 集 | 拟合：polyfit 与 curvefit | [`ep16_fitting.py`](ep16_fitting.py) |
| 第 17 集 | 绘图：一行出图的 .plot | [`ep17_plotting.py`](ep17_plotting.py) |
| 第 18 集 | netCDF 与 CF 约定：把整个 Dataset 存进文件 | [`ep18_netcdf.py`](ep18_netcdf.py) |
| 第 19 集 | 批量读入：一堆文件变成一个 Dataset，再存成 Zarr | [`ep19_zarr_batch.py`](ep19_zarr_batch.py) |
| 第 20 集 | Dask 与惰性计算：一块一块地算 | [`ep20_dask.py`](ep20_dask.py) |
| 第 21 集 | apply_ufunc：把自己的函数用到整个数组上 | [`ep21_apply_ufunc.py`](ep21_apply_ufunc.py) |
| 第 22 集 | 扩展 xarray：accessor、pipe 与生态 | [`ep22_accessor.py`](ep22_accessor.py) |
| 第 23 集 | 灵活索引：MultiIndex、RangeIndex 与 NDPointIndex | [`ep23_indexes.py`](ep23_indexes.py) |
| 第 24 集 | DataTree：像文件夹一样组织多个 Dataset | [`ep24_datatree.py`](ep24_datatree.py) |
| 第 25 集 | 实战一：两个城市一年的气温 | [`ep25_weather_pipeline.py`](ep25_weather_pipeline.py) |
| 第 26 集 | 实战二：两个班级的三次考试 | [`ep26_scores_analysis.py`](ep26_scores_analysis.py) |
| 第 27 集 | 实战三：抛体运动的参数扫描 | [`ep27_projectile_sweep.py`](ep27_projectile_sweep.py) |
| 第 28 集 | 回望设计理念（上）：名字、标签与对齐 | [`ep28_design_review.py`](ep28_design_review.py) |
| 第 29 集 | 回望设计理念（下）：xarray 在生态里的位置 | [`ep29_ecosystem.py`](ep29_ecosystem.py) |

## 旧文件

`pyscience_xr_data.py` 是旧版代码用来生成数据的脚本，现在的各集都不再用它，只留作参考。
