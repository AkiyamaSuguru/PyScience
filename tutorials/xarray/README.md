# PyScience · xarray 系列 配套代码

xarray 系列是 PyScience 的子系列视频教程：从 NumPy、pandas 出发，先讲设计哲学，再讲实际应用，
最后带着实战经验回头再看设计哲学。这里放每一集视频里演示的全部代码。

- 所有示例只用简单的模拟数据（城市气温、成绩这类不需要专业背景的数据），由 `pyscience_xr_data.py` 按固定随机种子生成，每次运行结果完全相同；
- 代码在 **xarray 2026.12.0**（NumPy 2.5.5、pandas 3.1.2、Python 3.13）上实际运行过，视频里的数字都是真实输出；
- 每一部分都先用一个能整个看清的小数组（2 个城市 × 3 天 × 4 个时刻，数值就是 0 到 23）演示，再换成真实大小的数据；
- xarray 2026.12.0 需要 Python 3.12 及以上。

## 运行

在本文件夹里运行（每一集都是一个独立的脚本）：

```bash
cd tutorials/xarray
uv run --with xarray python ep01_why_xarray.py
uv run --with xarray --with matplotlib python ep02_design_philosophy.py
uv run --with xarray python ep03_dataarray_anatomy.py
uv run --with xarray python ep04_dataset.py
uv run --with xarray python ep05_numpy_pandas.py
uv run --with xarray python ep06_indexing.py
uv run --with xarray python ep07_advanced_indexing.py
uv run --with xarray --with netcdf4 python ep08_reshape.py
uv run --with xarray python ep09_combine.py
uv run --with xarray python ep10_broadcast_align.py
uv run --with xarray python ep11_reduce_weight_cumulative.py
uv run --with xarray python ep12_groupby.py
uv run --with xarray python ep13_time_series.py
uv run --with xarray --with numbagg python ep14_rolling_coarsen.py
uv run --with xarray --with scipy python ep15_interp_calculus.py
uv run --with xarray --with scipy python ep16_fitting.py
uv run --with xarray --with matplotlib python ep17_plotting.py
uv run --with xarray --with netcdf4 python ep18_netcdf.py
uv run --with xarray --with netcdf4 --with "zarr>=3.1" --with dask python ep19_zarr_batch.py
uv run --with xarray --with netcdf4 --with dask python ep20_dask.py
uv run --with xarray --with dask python ep21_apply_ufunc.py
uv run --with xarray --with pint-xarray --with cf_xarray python ep22_accessor.py
uv run --with xarray --with scipy python ep23_indexes.py
uv run --with xarray --with netCDF4 --with zarr python ep24_datatree.py
uv run --with xarray --with matplotlib --with netCDF4 python ep25_weather_pipeline.py
uv run --with xarray --with bottleneck --with matplotlib python ep26_scores_analysis.py
uv run --with xarray --with matplotlib --with netCDF4 --with dask python ep27_projectile_sweep.py
uv run --with xarray python ep28_design_review.py
uv run --with xarray --with dask --with pint-xarray --with scipy python ep29_ecosystem.py
```

或者在已经装好 xarray 的环境里直接 `python ep01_why_xarray.py`。
脚本里的 `# %%` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行。

## 分集

| 集 | 标题 | 代码 |
| --- | --- | --- |
| 第 1 集 | 裸数组的烦恼：为什么需要 xarray | [`ep01_why_xarray.py`](ep01_why_xarray.py) |
| 第 2 集 | 设计哲学初见：名字、标签、元数据、按名操作 | [`ep02_design_philosophy.py`](ep02_design_philosophy.py) |
| 第 3 集 | DataArray 解剖：数据、维度、坐标与属性 | [`ep03_dataarray_anatomy.py`](ep03_dataarray_anatomy.py) |
| 第 4 集 | Dataset：共享坐标的变量容器 | [`ep04_dataset.py`](ep04_dataset.py) |
| 第 5 集 | 与 NumPy、pandas 互通 | [`ep05_numpy_pandas.py`](ep05_numpy_pandas.py) |
| 第 6 集 | 索引四件套：isel、sel、loc 与 [] | [`ep06_indexing.py`](ep06_indexing.py) |
| 第 7 集 | 高级索引与掩码：逐点取值、where、isin 与 query | [`ep07_advanced_indexing.py`](ep07_advanced_indexing.py) |
| 第 8 集 | 形状变换：转置、增减维度、stack 与 unstack | [`ep08_reshape.py`](ep08_reshape.py) |
| 第 9 集 | 组合数据：concat、merge 与 combine | [`ep09_combine.py`](ep09_combine.py) |
| 第 10 集 | 按名字广播与自动对齐 | [`ep10_broadcast_align.py`](ep10_broadcast_align.py) |
| 第 11 集 | 归约、加权与累积 | [`ep11_reduce_weight_cumulative.py`](ep11_reduce_weight_cumulative.py) |
| 第 12 集 | groupby 与 Grouper：拆分—应用—合并 | [`ep12_groupby.py`](ep12_groupby.py) |
| 第 13 集 | 时间序列：datetime 坐标、.dt 与 resample | [`ep13_time_series.py`](ep13_time_series.py) |
| 第 14 集 | 滑动窗口：rolling、coarsen 与 rolling_exp | [`ep14_rolling_coarsen.py`](ep14_rolling_coarsen.py) |
| 第 15 集 | 插值、重新索引与微积分 | [`ep15_interp_calculus.py`](ep15_interp_calculus.py) |
| 第 16 集 | 拟合：polyfit 与 curvefit | [`ep16_fitting.py`](ep16_fitting.py) |
| 第 17 集 | 绘图：一行出图的 .plot | [`ep17_plotting.py`](ep17_plotting.py) |
| 第 18 集 | netCDF 与 CF 约定 | [`ep18_netcdf.py`](ep18_netcdf.py) |
| 第 19 集 | Zarr、批量读入与从 txt 构建 Dataset | [`ep19_zarr_batch.py`](ep19_zarr_batch.py) |
| 第 20 集 | Dask 与惰性计算 | [`ep20_dask.py`](ep20_dask.py) |
| 第 21 集 | apply_ufunc：把任意函数变成 xarray 函数 | [`ep21_apply_ufunc.py`](ep21_apply_ufunc.py) |
| 第 22 集 | 扩展 xarray：自定义 accessor 与生态 | [`ep22_accessor.py`](ep22_accessor.py) |
| 第 23 集 | 灵活索引：MultiIndex、RangeIndex 与自定义 Index | [`ep23_indexes.py`](ep23_indexes.py) |
| 第 24 集 | DataTree：层级组织的数据 | [`ep24_datatree.py`](ep24_datatree.py) |
| 第 25 集 | 实战一：城市天气一年全流程 | [`ep25_weather_pipeline.py`](ep25_weather_pipeline.py) |
| 第 26 集 | 实战二：两个班级的多次考试成绩分析 | [`ep26_scores_analysis.py`](ep26_scores_analysis.py) |
| 第 27 集 | 实战三：抛体运动的参数扫描 | [`ep27_projectile_sweep.py`](ep27_projectile_sweep.py) |
| 第 28 集 | 回望设计哲学（上）：名字、标签与对齐 | [`ep28_design_review.py`](ep28_design_review.py) |
| 第 29 集 | 回望设计哲学（下）：xarray 在科学 Python 生态中的位置 | [`ep29_ecosystem.py`](ep29_ecosystem.py) |

## 示例数据

| 函数 | 内容 |
| --- | --- |
| `make_temps_numpy()` | 4 个城市 1 月份逐小时气温的裸数组版本：气温 (4, 31, 24) 和 city、day、hour 三个坐标数组 |
| `make_temps()` | 同一份数据的 `xarray.DataArray` 版本，带维度名、坐标、单位和属性 |
| `make_scores_long()` | 两个班 10 名学生 3 门课 3 次考试的成绩长表（pandas.DataFrame，86 行），有 4 条缺考记录直接不出现在表里 |
| `make_weather()` | 4 个城市 2026 年全年逐小时天气的 `xarray.Dataset`：气温、相对湿度、降水量，time(8760) × city(4)，带纬度、海拔、季节坐标；`dirty=True` 时加入少量缺失值和错误读数，用来练习清洗 |

后续各集用到的其他数据会陆续加入 `pyscience_xr_data.py`。
