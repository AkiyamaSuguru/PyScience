# PyScience · Python 系列 配套代码

Python 系列是 PyScience 的子系列视频教程：从零开始讲清 Python 这门语言——对象和引用、
基本类型和内置数据结构、函数、迭代、面向对象、常用标准库，再打开解释器看它怎样执行代码、
怎样管理内存，最后带着实战经验回到设计哲学。这里放每一集视频里演示的全部代码。

- 每一集都是自包含的：视频里当场敲出的代码原样放在这里，不依赖任何额外的文件或函数；
- 每集提供一个 Jupyter 笔记本（`.ipynb`，带运行结果）和一个同内容的脚本（`.py`，用 `# %%` 分成单元格）；
- 代码在 **Python 3.15.3**（Linux）上实际运行过，视频里的输出都是真实结果。
  内存地址、版本构建信息这类数字和电脑有关，会和视频里不同。

## 运行

第 1 集讲了用 uv 准备环境的完整步骤。准备好之后，在项目文件夹里：

```bash
uv run jupyter lab
```

然后在 JupyterLab 里打开对应的笔记本，按 Shift+Enter 逐格运行。

## 各集

| 集 | 标题 | 文件 |
|---|---|---|
| 1 | Python 是什么：从一行代码到运行结果 | `ep01_what_is_python.ipynb` / `.py` |
| 2 | 设计哲学初见：Python 背后的四个基本想法 | `ep02_design_ideas.ipynb` / `.py` |
| 3 | 每个值都是一个“对象”：身份、类型与值 | `ep03_objects.ipynb` / `.py` |
| 4 | 名字与赋值：变量不是盒子，是贴在对象上的标签 | `ep04_names_assignment.ipynb` / `.py` |
| 5 | 能改与不能改：改了 b，a 为什么也变了（可变与不可变） | `ep05_mutable_immutable.ipynb` / `.py` |

许可证：GPL-3.0-or-later。版权归 AkiyamaSuguru（PyScience）。
