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

许可证：GPL-3.0-or-later。版权归 AkiyamaSuguru（PyScience）。
