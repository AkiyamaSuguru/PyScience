# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 44 集：把自己的代码做成能安装的包：pyproject.toml、构建与发布

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 44 集：把自己的代码做成能安装的包：
# pyproject.toml、构建与发布
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 建项目，读懂说明书
# 打开终端，先用 cd ..，回到上一层文件夹，因为新的包，要放在
# pyscience-python 的旁边，不是里面。然后敲 uv init --lib，
# 加上名字。lib 是 library，库。
# 终端：
# ```text
# $ uv init --lib pyscience-grades
# Initialized project `pyscience-grades` at `/home/me/pyscience-grades`
# ```
# 它建好了这些文件：src 文件夹里，是真正的代码；外面，是说明书 pyproject.toml，
# 还有给人看的 README.md。
# 终端：
# ```text
# $ find . -type f
# ./.gitignore
# ./.python-version
# ./README.md
# ./pyproject.toml
# ./src/pyscience_grades/__init__.py
# ./src/pyscience_grades/py.typed
# ```
# 现在看说明书。它的格式叫 TOML，专门用来写配置：方括号，是一个小标题；下面每一行，是“名字，
# 等号，值”，和 Python 很像。
# 文件 `pyproject.toml`：
# ```text
# [project]
# name = "pyscience-grades"
# version = "0.1.0"
# description = "Add your description here"
# readme = "README.md"
# authors = [
#     { name = "AkiyamaSuguru" }
# ]
# requires-python = ">=3.15"
# dependencies = []
# [build-system]
# requires = ["uv_build>=0.14.0,<0.15.0"]
# build-backend = "uv_build"
# ```
# 把代码放进去
# 把上一集的代码，放进 src 下面的 __init__.py。平均分和等级，和上一集一样；
# 多了一个 main 函数，用来在命令行里使用。
# 文件 `src/pyscience_grades/__init__.py`：
# ```python
# import sys
# pass_line = 60
# def average(scores):
#     return sum(scores) / len(scores)
# def level(score):
#     if not 0 <= score <= 100:
#         raise ValueError(f"分数 {score} 不对")
#     return "及格" if score >= pass_line else "不及格"
# def main():
#     scores = [float(x) for x in sys.argv[1:]]
#     m = average(scores)
#     print(f"平均分 {m:.1f}，{level(m)}")
# ```
# 说明书里，改三个地方：写上自己的介绍；加上许可证，PyScience 用的是 GPL 第 3
# 版；再加一个小标题 project.scripts：命令 grades，就是运行这个包里的
# main。
# 文件 `pyproject.toml`：
# ```text
# [project]
# name = "pyscience-grades"
# version = "0.1.0"
# description = "把成绩变成平均分和等级"
# readme = "README.md"
# license = "GPL-3.0-or-later"
# authors = [
#     { name = "AkiyamaSuguru" }
# ]
# requires-python = ">=3.15"
# dependencies = []
# [project.scripts]
# grades = "pyscience_grades:main"
# [build-system]
# requires = ["uv_build>=0.14.0,<0.15.0"]
# build-backend = "uv_build"
# ```
# 用 uv run 试一下：uv 先把这个项目，装进它自己的虚拟环境，然后就可以直接敲
# grades 了，后面跟上几个分数。
# 终端：
# ```text
# $ uv run grades 85 92 78
# 平均分 85.0，及格
# ```
# 再把测试放进来。项目大了，测试习惯放在单独的 tests 文件夹里。导入的时候，用包的名字。
# 文件 `tests/test_grades.py`：
# ```python
# import pytest
# from pyscience_grades import average, level
# def test_average():
#     assert average([80, 90]) == 85
# def test_pass_line():
#     assert level(60) == "及格"
# def test_bad_score():
#     with pytest.raises(ValueError):
#         level(120)
# ```
# 装上 pytest，运行：三个都通过。发给别人之前，先跑一遍测试，是个好习惯。
# 终端：
# ```text
# $ uv add -q --dev pytest
# $ uv run pytest -q
# ...                                                              [100%]
# 3 passed in 0.01s
# ```
# 构建
# 敲 uv build。它做出两个文件，放在 dist 文件夹里。
# 终端：
# ```text
# $ uv build
# Building source distribution...
# Building wheel from source distribution...
# Successfully built dist/pyscience_grades-0.1.0.tar.gz
# Successfully built dist/pyscience_grades-0.1.0-py3-none-any.whl
# ```
# 深入一层：wheel 里面有什么
# 深入一层：wheel，其实就是一个 zip 压缩包，用标准库的 zipfile，就能看到里面。
# 日期都固定写成 1980 年，和什么时候打包没有关系，不用管它。
# 终端：
# ```text
# $ python -m zipfile -l dist/pyscience_grades-0.1.0-py3-none-any.whl
# File Name                                             Modified             Size
# pyscience_grades/                              1980-01-01 00:00:00            0
# pyscience_grades/__init__.py                   1980-01-01 00:00:00          376
# pyscience_grades/py.typed                      1980-01-01 00:00:00            0
# pyscience_grades-0.1.0.dist-info/              1980-01-01 00:00:00            0
# pyscience_grades-0.1.0.dist-info/WHEEL         1980-01-01 00:00:00           80
# pyscience_grades-0.1.0.dist-info/entry_points.txt 1980-01-01 00:00:00           50
# pyscience_grades-0.1.0.dist-info/METADATA      1980-01-01 00:00:00          227
# pyscience_grades-0.1.0.dist-info/RECORD        1980-01-01 00:00:00          499
# ```
# 我们在一个全新的环境里试一试。回到上一层，用 uv venv 建一个新的虚拟环境，叫
# test-env；再把这个 wheel 装进去。--python 说的是，装进哪个环境。
# 终端：
# ```text
# $ uv venv -q test-env
# $ uv pip install --python test-env pyscience-grades/dist/pyscience_grades-0.1.0-py3-none-any.whl
# Using Python 3.15.3 environment at: test-env
# Resolved 1 package in 2ms
# Prepared 1 package in 15ms
# Installed 1 package in 43ms
#  + pyscience-grades==0.1.0 (from
#      file:///home/me/pyscience-grades/dist/pyscience_grades-0.1.0-py3-none-any.whl)
# ```
# 用这个环境里的 Python 导入它：-c，是直接运行后面的一小段代码。看，它在
# site-packages 里，不是我们写代码的那个文件夹。命令 grades，也能用了。
# 终端：
# ```text
# $ test-env/bin/python -c "import pyscience_grades as g; print(g.__file__)"
# /home/me/test-env/lib/python3.15/site-packages/pyscience_grades/__init__.py
# $ test-env/bin/grades 60 70
# 平均分 65.0，及格
# ```
# 装好的包，也可以问它是第几版：标准库的 importlib.metadata，读的就是刚才那份
# METADATA。在笔记本里，也看看第 1 集装的 JupyterLab，是第几版。
# 终端：
# ```text
# $ test-env/bin/python -c "from importlib.metadata import version;
#     print(version('pyscience-grades'))"
# 0.1.0
# ```
# %% [1]
from importlib.metadata import version

print(version("jupyterlab"))

# 发布之前
# 这一集不上传。加上 --dry-run，意思是“演习”：把文件检查一遍，不发出去。
# 终端：
# ```text
# $ uv publish --dry-run
# Checking 2 files against https://upload.pypi.org/legacy/
# Checking pyscience_grades-0.1.0-py3-none-any.whl (2.0KiB)
# Checking pyscience_grades-0.1.0.tar.gz (1.2KiB)
# ```
# 改版本号，也有命令：uv version --bump patch，patch 是补丁，
# 就是最后一段加一。
# 终端：
# ```text
# $ uv version --bump patch
# pyscience-grades 0.1.0 => 0.1.1
# ```
# 四个常见坑
# 坑二：在项目文件夹里，直接用别的 Python 导入，找不到！因为代码在 src 里面，
# 要先安装。
# 终端：
# ```text
# $ python -c "import pyscience_grades"
# Traceback (most recent call last):
#   File "<string>", line 1, in <module>
#     import pyscience_grades
# ModuleNotFoundError: No module named 'pyscience_grades'
# ```
# 练一练
# minor，是中间那一段加一，因为加了新功能。做完以后，dist 文件夹里，会多出两个
# 0.2.0 的文件。
# 终端：
# ```text
# $ uv version --bump minor
# pyscience-grades 0.1.1 => 0.2.0
# $ uv build
# Successfully built dist/pyscience_grades-0.2.0.tar.gz
# Successfully built dist/pyscience_grades-0.2.0-py3-none-any.whl
# ```
