# SPDX-License-Identifier: GPL-3.0-or-later
"""打包入口：PyInstaller / flet pack 从这个脚本开始分析依赖。"""

from pyscience.apps.sem_figure.app import run

if __name__ == "__main__":
    run()
