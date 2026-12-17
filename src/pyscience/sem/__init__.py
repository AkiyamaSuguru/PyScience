# SPDX-License-Identifier: GPL-3.0-or-later
"""
pyscience.sem —— 扫描电镜（SEM）图像处理工具

- SEMImage       读取 Zeiss / FEI 的 SEM TIFF，裁掉信息栏，加标尺，1:1 导出
- to_meter       长度单位换算
- combine_images 把多张图拼成带 (a)(b)(c) 编号的组图
- Arrow / Text / Circle / Rectangle / Measure  标注（配合 SEMImage.plot(annotations=...)）
"""

from pyscience.sem.annotate import (
    Annotation,
    Arrow,
    Circle,
    Measure,
    Rectangle,
    Text,
    draw_annotations,
)
from pyscience.sem.combine import combine_images
from pyscience.sem.scalebar import SEMImage, to_meter

__all__ = [
    "Annotation",
    "Arrow",
    "Circle",
    "Measure",
    "Rectangle",
    "SEMImage",
    "Text",
    "combine_images",
    "draw_annotations",
    "to_meter",
]
