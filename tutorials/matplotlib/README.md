# PyScience · Matplotlib 系列 配套代码

Matplotlib 系列是 PyScience 的子系列视频教程：从零开始讲清 Matplotlib——图的结构、中文字体、
基本图形、坐标轴、文字与颜色、二维数据、多图布局与保存，再看它内部的对象、坐标变换、后端和动画，
最后用三个完整的实战回到设计理念。这里放每一集视频里演示的全部代码。

- 每一集都是自包含的：视频里当场敲出的代码原样放在这里，不依赖任何额外的文件或函数；
- 每集提供一个 Jupyter 笔记本（`.ipynb`，带运行结果）和一个同内容的脚本（`.py`，用 `# %%` 分成单元格）；
- 代码在 **Matplotlib 3.11.2、NumPy 2.6.0、Python 3.14**（Linux）上实际运行过，视频里的输出都是真实结果；
- 第 5 集起，图里有中文：字体名要换成自己电脑上有的，第 5 集讲了怎样查。

## 运行

第 1 集讲了用 uv 准备环境的完整步骤。准备好之后，在项目文件夹里：

```bash
uv run jupyter lab
```

然后在 JupyterLab 里打开对应的笔记本，按 Shift+Enter 逐格运行。

## 各集

| 集 | 标题 | 文件 |
|---|---|---|
| 1 | Matplotlib 是什么：把数据变成图 | `ep01_what_is_matplotlib.ipynb` / `.py` |
| 2 | 设计哲学初见：四个基本想法 | `ep02_four_ideas.ipynb` / `.py` |
| 3 | 拆开一张图：Figure、Axes 和里面的零件 | `ep03_figure_axes.ipynb` / `.py` |
| 4 | 两套写法：plt 和 ax 怎样对应 | `ep04_plt_vs_ax.ipynb` / `.py` |
| 5 | 让图显示中文：字体是怎么回事 | `ep05_chinese_font.ipynb` / `.py` |
| 6 | 数据从哪里来：列表、NumPy 数组和 CSV 文件 | `ep06_data_numpy_csv.ipynb` / `.py` |
| 7 | 折线图：看变化 | `ep07_line_plot.ipynb` / `.py` |
| 8 | 散点图：看两个量的关系 | `ep08_scatter.ipynb` / `.py` |
| 9 | 柱状图：比大小 | `ep09_bar.ipynb` / `.py` |
| 10 | 直方图：看一组数怎样分布 | `ep10_histogram.ipynb` / `.py` |
| 11 | 箱线图与小提琴图：比较几组数 | `ep11_box_violin.ipynb` / `.py` |
| 12 | 误差棒与填充区域：把不确定画出来 | `ep12_errorbar_fill.ipynb` / `.py` |
| 13 | 饼图、堆叠图、阶梯图和针状图 | `ep13_pie_stack_step_stem.ipynb` / `.py` |
| 14 | 坐标轴的范围和比例 | `ep14_limits_aspect.ipynb` / `.py` |
| 15 | 刻度：画在哪里、写成什么 | `ep15_ticks.ipynb` / `.py` |
| 16 | 对数坐标：跨度很大的数怎么画 | `ep16_log_scale.ipynb` / `.py` |
| 17 | 日期坐标轴：时间怎么画 | `ep17_dates.ipynb` / `.py` |
| 18 | 两个坐标轴：双纵轴与换算轴 | `ep18_twin_secondary.ipynb` / `.py` |
| 19 | 标题、标签与图例 | `ep19_title_legend.ipynb` / `.py` |
| 20 | 文字、公式与标注：把重点指给人看 | `ep20_text_annotate.ipynb` / `.py` |
| 21 | 颜色：怎样指定，怎样选 | `ep21_color.ipynb` / `.py` |
| 22 | 色图与颜色条：用颜色表示数值 | `ep22_colormap.ipynb` / `.py` |
| 23 | 样式与默认设置：一次设好，处处生效 | `ep23_style.ipynb` / `.py` |
| 24 | 图像：把数组画成一格一格的颜色 | `ep24_imshow.ipynb` / `.py` |
| 25 | 网格数据：热图与等高线 | `ep25_contour.ipynb` / `.py` |
| 26 | 箭头图与流线图：有方向的数据 | `ep26_quiver_stream.ipynb` / `.py` |
| 27 | 极坐标与三维：换一种坐标区 | `ep27_polar_3d.ipynb` / `.py` |
| 28 | 多个坐标区：网格排列 | `ep28_subplots.ipynb` / `.py` |
| 29 | 复杂布局：拼图、网格与图中图 | `ep29_mosaic.ipynb` / `.py` |
| 30 | 保存图片：大小、清晰度与格式 | `ep30_savefig.ipynb` / `.py` |
| 31 | Artist：图上的每样东西都是对象 | `ep31_artist.ipynb` / `.py` |
| 32 | 坐标变换：数据怎样变成屏幕上的位置 | `ep32_transform.ipynb` / `.py` |
| 33 | 图怎样显示出来：后端与交互 | `ep33_backend.ipynb` / `.py` |
| 34 | 动画：让图动起来 | `ep34_animation.ipynb` / `.py` |
| 35 | 点太多怎么办：密度图与提速 | `ep35_density.ipynb` / `.py` |
| 36 | 实战一：把一张默认的图改成能发表的图 | `ep36_publish.ipynb` / `.py` |
| 37 | 实战二：真实数据——画一块地形 | `ep37_terrain.ipynb` / `.py` |
| 38 | 实战三：写自己的画图函数 | `ep38_functions.ipynb` / `.py` |
| 39 | 回望设计哲学（上）：四个想法的好处和代价 | `ep39_ideas1.ipynb` / `.py` |
| 40 | 回望设计哲学（下）：Matplotlib 的位置与下一步 | `ep40_next.ipynb` / `.py` |

## 许可

GPL-3.0-or-later，Copyright (C) 2027 AkiyamaSuguru (PyScience)。
