# 新增一个工具的约定

PyScience 按“一类数据 / 一个领域 = 一个子包”组织，加新工具时不需要改动已有的代码。

## 1. 工具库：`src/pyscience/<领域>/`

例如以后加拉曼光谱工具：

```text
src/pyscience/raman/
├── __init__.py      # 只导出对外的函数和类，写清 __all__
├── io.py            # 读取
└── baseline.py      # 处理
```

约定：

- 每个文件开头写 `# SPDX-License-Identifier: GPL-3.0-or-later`；
- 每个函数、方法都写 numpy 风格的中文文档字符串，`Parameters`、`Returns`（以及 `Raises`）都写全；
- 计算函数不依赖界面库，也不在导入时做 I/O，方便在 marimo、脚本和界面里复用；
- 新的第三方依赖：所有工具都要用的放进 `[project].dependencies`，
  只有某个工具要用的放进 `[project.optional-dependencies]`（例如 `raman = [...]`）。

## 2. 测试：`tests/test_<领域>_*.py`

- 用合成数据（参考 `tests/conftest.py` 里合成 SEM TIFF 的写法），不把真实实验数据放进仓库；
- `uv run pytest` 全部通过再提交。

## 3. 图形界面（可选）：`src/pyscience/apps/<程序名>/`

```text
src/pyscience/apps/<程序名>/
├── __init__.py
├── __main__.py      # 支持 python -m 启动
├── services.py      # 计算层：只调用 pyscience 里的工具函数，不依赖 Flet
└── app.py           # Flet 界面，提供 main(page) 和 run()
```

然后在 `pyproject.toml` 的 `[project.gui-scripts]` 里加一行入口，
需要打包 exe 时在 `packaging/` 里加一个入口脚本，并在 `.github/workflows/build-apps.yml` 里加一步。

## 4. 文档和示例

- `docs/<领域>.md`：用法说明；
- `examples/<领域>_*.py`：marimo 笔记本示例；
- README 的“现有工具”表格里加一行。
