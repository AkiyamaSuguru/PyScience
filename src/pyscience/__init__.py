# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience —— 用 Python 做科研数据处理的小工具合集。

每一类工具是一个子包，按需导入，例如::

    from pyscience.sem import SEMImage, combine_images

带界面的小程序放在 pyscience.apps 下（需要安装 gui 可选依赖）。
"""

__version__ = "0.3.0"

__all__ = ["__version__"]
