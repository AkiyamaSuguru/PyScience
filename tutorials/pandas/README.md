# PyScience · pandas 系列 配套代码

pandas 系列是 PyScience 的子系列视频教程：从零开始讲清 pandas——带标签的数据、取数据和改数据、
读写文件、清理数据、统计、分组、合并与变形、时间数据，再看它内部怎样存数据，
最后用三个完整的实战回到设计理念。这里放每一集视频里演示的全部代码。

- 每一集都是自包含的：视频里当场敲出的代码原样放在这里，不依赖任何额外的文件或函数；
- 每集提供一个 Jupyter 笔记本（`.ipynb`，带运行结果）和一个同内容的脚本（`.py`，用 `# %%` 分成单元格）；
- 代码在 **pandas 3.1.2、Python 3.14**（Linux）上实际运行过，视频里的输出都是真实结果。

## 运行

第 1 集讲了用 uv 准备环境的完整步骤。准备好之后，在项目文件夹里：

```bash
uv run jupyter lab
```

然后在 JupyterLab 里打开对应的笔记本，按 Shift+Enter 逐格运行。

## 各集

| 集 | 标题 | 文件 |
|---|---|---|
| 1 | pandas 是什么：给数据加上名字 | `ep01_what_is_pandas.ipynb` / `.py` |
| 2 | 设计哲学初见：pandas 的四个基本想法 | `ep02_design_ideas.ipynb` / `.py` |
| 3 | Series：带标签的一列数据 | `ep03_series.ipynb` / `.py` |
| 4 | DataFrame：由很多列组成的表 | `ep04_dataframe.ipynb` / `.py` |
| 5 | Index：标签是怎样工作的 | `ep05_index.ipynb` / `.py` |
| 6 | 数据类型：每一列里装的是什么 | `ep06_dtypes.ipynb` / `.py` |
| 7 | 取列与取行：loc 与 iloc | `ep07_loc_iloc.ipynb` / `.py` |
| 8 | 按条件筛选行 | `ep08_filter.ipynb` / `.py` |
| 9 | 新增和修改列 | `ep09_modify.ipynb` / `.py` |
| 10 | 为什么改了不生效：写时复制 | `ep10_copy_on_write.ipynb` / `.py` |
| 11 | 读写 CSV 文件 | `ep11_csv.ipynb` / `.py` |
| 12 | Excel、JSON、Parquet 与数据库 | `ep12_formats.ipynb` / `.py` |
| 13 | 缺失值：空着的格子怎么办 | `ep13_missing.ipynb` / `.py` |
| 14 | 重复行与写错的值 | `ep14_duplicates.ipynb` / `.py` |
| 15 | 整列处理文字：str | `ep15_str.ipynb` / `.py` |
| 18 | 统计与汇总 | `ep18_statistics.ipynb` / `.py` |
| 19 | 排序、排名与分箱 | `ep19_sort_rank_cut.ipynb` / `.py` |
| 20 | 用自己的函数：map、apply 与 pipe | `ep20_apply.ipynb` / `.py` |
| 21 | 分组（上）：拆分、计算、合并 | `ep21_groupby.ipynb` / `.py` |
| 22 | 分组（下）：写回每一行与多列分组 | `ep22_transform.ipynb` / `.py` |
| 23 | 数据透视表与交叉表 | `ep23_pivot_table.ipynb` / `.py` |
| 16 | 分类数据：category | `ep16_category.ipynb` / `.py` |
| 17 | 运算与对齐：两张表怎样相加 | `ep17_align.ipynb` / `.py` |
| 24 | 拼接：把表接起来 | `ep24_concat.ipynb` / `.py` |
| 25 | 合并（上）：按共同的列连起来 | `ep25_merge.ipynb` / `.py` |
| 26 | 合并（下）：一对多、核对与按最近时间合并 | `ep26_merge_more.ipynb` / `.py` |
| 27 | 长表与宽表：melt 与 pivot | `ep27_reshape.ipynb` / `.py` |
| 29 | 日期与时间：从文字到时间 | `ep29_datetime.ipynb` / `.py` |
| 31 | 重采样：按天变按月 | `ep31_resample.ipynb` / `.py` |
| 33 | 画图：一行代码看数据 | `ep33_plot.ipynb` / `.py` |
| 28 | 多级索引：两层标签 | `ep28_multiindex.ipynb` / `.py` |
| 30 | 时间作标签：取一段、补齐、看变化 | `ep30_timeindex.ipynb` / `.py` |
| 32 | 滑动窗口、时区与时段 | `ep32_rolling.ipynb` / `.py` |
| 34 | 让代码更快、更省内存 | `ep34_speed.ipynb` / `.py` |
| 35 | 打开表格看里面：内存怎么存 | `ep35_memory.ipynb` / `.py` |
| 36 | 实战一：清理一份乱七八糟的成绩单 | `ep36_cleaning.ipynb` / `.py` |
| 37 | 实战二：小店三个月的销售分析 | `ep37_shop.ipynb` / `.py` |
| 39 | 回望设计哲学（上）：四个想法的好处和代价 | `ep39_tradeoffs.ipynb` / `.py` |
| 40 | 回望设计哲学（下）：pandas 的位置与下一步 | `ep40_finale.ipynb` / `.py` |
| 38 | 实战三：真实数据，三十年的月度股价 | `ep38_stocks.ipynb` / `.py` |

许可证：GPL-3.0-or-later。版权归 AkiyamaSuguru（PyScience）。
