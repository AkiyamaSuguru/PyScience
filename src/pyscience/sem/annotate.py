# SPDX-License-Identifier: GPL-3.0-or-later
"""
annotate —— 在 SEM 图上加标注：箭头、文字、圆圈、方框、测量线

所有坐标都是**图像像素坐标** (x, y)：x 向右、y 向下，原点在左上角，
和 imshow 显示的数组下标一致（x 是列，y 是行）。线宽、字号的单位是 pt，
和标尺一样随导出 dpi 换算成像素，所以预览和 1:1 导出看起来一致。

用法：
    from pyscience.sem import SEMImage, Arrow, Measure, Text

    sem = SEMImage.from_tiff("demo.tif")
    fig = sem.plot(10, "um", annotations=[
        Arrow((420, 300), (520, 380), text="裂纹"),
        Measure((100, 600), (400, 600)),            # 自动标出实际长度
        Text((80, 60), "800 °C", fontsize=18),
    ])
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import ClassVar

from matplotlib import patches
from matplotlib.axes import Axes

from pyscience.fonts import font_family_with_cjk

__all__ = [
    "Annotation",
    "Arrow",
    "Text",
    "Circle",
    "Rectangle",
    "Measure",
    "draw_annotations",
    "format_length",
]

Point = tuple[float, float]

# 显示用的单位写法
_UNIT_LABEL = {"um": "µm", "µm": "µm", "μm": "µm", "nm": "nm", "mm": "mm",
               "pm": "pm", "cm": "cm", "m": "m"}
_UNIT_TO_M = {"pm": 1e-12, "nm": 1e-9, "um": 1e-6, "µm": 1e-6, "μm": 1e-6,
              "mm": 1e-3, "cm": 1e-2, "m": 1.0}


def format_length(value: float, unit: str = "um", digits: int = 3) -> str:
    """
    把长度格式化成标注文字，例如 1.234 → "1.23 µm"。

    Parameters
    ----------
    value : float
        长度数值。
    unit : str, optional
        单位，如 "nm"、"um"、"mm"，默认 "um"。
    digits : int, optional
        有效数字位数，默认 3。

    Returns
    -------
    str
        带单位的文字，单位 "um" 显示为 "µm"，保留末尾的 0（如 "26.0 µm"）。
    """
    text = f"{value:#.{digits}g}".rstrip(".")      # 保留末尾 0：26.0 而不是 26
    if "e" in text:                                  # 很大：直接取整；很小：科学计数
        text = f"{value:.0f}" if abs(value) >= 1 else f"{value:.{digits}g}"
    return f"{text} {_UNIT_LABEL.get(unit, unit)}"


def _font_kw(font: str | Path | None) -> dict:
    """把字体名换成 matplotlib 文字参数；中文自动用已安装的中文字体。"""
    return {"fontfamily": font_family_with_cjk(font)}


@dataclass
class Annotation:
    """
    所有标注的基类。

    Parameters
    ----------
    color : str
        颜色，默认 "yellow"（在灰度 SEM 图上最醒目）。
    linewidth : float
        线宽，单位 pt，默认 2。
    fontsize : float
        文字字号，单位 pt，默认 14。
    font : str or pathlib.Path or None
        文字字体；None 时使用 draw_annotations() 传入的默认字体。
    linestyle : str
        线型："solid"（实线，默认）、"dashed"（虚线）、"dotted"（点线），
        也可以用 matplotlib 的 "-"、"--"、":" 等写法。
    text_box : bool
        True 时在文字下面垫一块半透明黑底，便于在亮背景上看清，默认 False。
    """

    kind: ClassVar[str] = "annotation"

    color: str = field(default="yellow", kw_only=True)
    linewidth: float = field(default=2.0, kw_only=True)
    fontsize: float = field(default=14.0, kw_only=True)
    font: str | Path | None = field(default=None, kw_only=True)
    linestyle: str = field(default="solid", kw_only=True)
    text_box: bool = field(default=False, kw_only=True)

    def draw(self, ax: Axes, *, pixel_size: float | None = None,
             font: str | Path | None = None) -> None:
        """
        把标注画到 ax 上。

        Parameters
        ----------
        ax : matplotlib.axes.Axes
            显示 SEM 图的坐标轴（数据坐标 = 图像像素坐标）。
        pixel_size : float or None, optional
            像素尺寸，单位 m/px；只有测量线需要，默认 None。
        font : str or pathlib.Path or None, optional
            标注自身没有指定字体时使用的字体，默认 None。
        """
        raise NotImplementedError

    def _text_kw(self, font: str | Path | None) -> dict:
        """文字的公共参数：颜色、字号、字体，以及可选的半透明黑底。"""
        kw = dict(color=self.color, fontsize=self.fontsize,
                  **_font_kw(self.font if self.font is not None else font))
        if self.text_box:
            kw["bbox"] = dict(boxstyle="round,pad=0.25", facecolor="black",
                              alpha=0.5, edgecolor="none")
        return kw

    def _line_kw(self) -> dict:
        """线条的公共参数：颜色、线宽、线型。"""
        return dict(edgecolor=self.color, linewidth=self.linewidth,
                    linestyle=self.linestyle)


@dataclass
class Arrow(Annotation):
    """
    箭头：从 tail 指向 head，可在箭尾写文字。

    Parameters
    ----------
    tail : tuple of float
        箭尾 (x, y)，单位 px。
    head : tuple of float
        箭头尖端 (x, y)，单位 px。
    text : str, optional
        写在箭尾的文字，默认 ""（不写）。
    head_scale : float, optional
        箭头（三角形）大小的倍数，1 表示按线宽自动选择的大小，默认 1。
    """

    kind: ClassVar[str] = "arrow"

    tail: Point
    head: Point
    text: str = ""
    head_scale: float = 1.0

    def draw(self, ax: Axes, *, pixel_size: float | None = None,
             font: str | Path | None = None) -> None:
        """见 Annotation.draw()。"""
        dx, dy = self.tail[0] - self.head[0], self.tail[1] - self.head[1]
        # 文字放在箭尾外侧，避免压住箭杆
        ha = "left" if dx > abs(dy) else "right" if -dx > abs(dy) else "center"
        va = "top" if dy > abs(dx) else "bottom" if -dy > abs(dx) else "center"
        head = dict(arrowstyle="-|>", color=self.color, lw=self.linewidth,
                    mutation_scale=(6 * self.linewidth + 6) * self.head_scale,
                    shrinkA=0, shrinkB=0)
        solid = self.linestyle in ("solid", "-")
        # 虚线/点线时箭杆用该线型，箭头另外用实线画，否则箭头的轮廓也会变成虚线
        # 箭杆停在箭头底部（"-|>" 箭头长 0.4 × mutation_scale 点），免得从尖端露出来
        shaft = head if solid else dict(head, arrowstyle="-", linestyle=self.linestyle,
                                        shrinkB=0.3 * head["mutation_scale"])
        ax.annotate(self.text, xy=self.head, xytext=self.tail,
                    ha=ha, va=va, **self._text_kw(font), arrowprops=shaft)
        if not solid:
            # 实线箭头只画最后一小段：长度等于箭头本身（点 → 像素 → 数据坐标）
            length = max(math.hypot(dx, dy), 1e-9)
            x0, _ = ax.transData.transform((0, 0))
            x1, _ = ax.transData.transform((1, 0))
            px_per_data = max(abs(x1 - x0), 1e-9)
            head_len = 0.4 * head["mutation_scale"] * ax.figure.dpi / 72 / px_per_data
            t = min(head_len / length, 1.0)
            near = (self.head[0] + dx * t, self.head[1] + dy * t)
            ax.annotate("", xy=self.head, xytext=near, arrowprops=head)


@dataclass
class Text(Annotation):
    """
    文字标注。

    Parameters
    ----------
    xy : tuple of float
        文字中心 (x, y)，单位 px。
    text : str
        文字内容。
    """

    kind: ClassVar[str] = "text"

    xy: Point
    text: str

    def draw(self, ax: Axes, *, pixel_size: float | None = None,
             font: str | Path | None = None) -> None:
        """见 Annotation.draw()。"""
        ax.text(self.xy[0], self.xy[1], self.text, ha="center", va="center",
                **self._text_kw(font))


@dataclass
class Circle(Annotation):
    """
    空心圆圈，用来圈出颗粒、孔洞等。

    Parameters
    ----------
    center : tuple of float
        圆心 (x, y)，单位 px。
    radius : float
        半径，单位 px。
    text : str, optional
        写在圆右上方的文字，默认 ""。
    """

    kind: ClassVar[str] = "circle"

    center: Point
    radius: float
    text: str = ""

    def draw(self, ax: Axes, *, pixel_size: float | None = None,
             font: str | Path | None = None) -> None:
        """见 Annotation.draw()。"""
        ax.add_patch(patches.Circle(self.center, self.radius, fill=False,
                                    **self._line_kw()))
        if self.text:
            d = self.radius / math.sqrt(2)
            ax.text(self.center[0] + d, self.center[1] - d, " " + self.text,
                    ha="left", va="bottom", **self._text_kw(font))


@dataclass
class Rectangle(Annotation):
    """
    空心方框，用两个对角点确定。

    Parameters
    ----------
    corner1 : tuple of float
        一个角 (x, y)，单位 px。
    corner2 : tuple of float
        对角 (x, y)，单位 px。
    text : str, optional
        写在方框左上角上方的文字，默认 ""。
    """

    kind: ClassVar[str] = "rectangle"

    corner1: Point
    corner2: Point
    text: str = ""

    def draw(self, ax: Axes, *, pixel_size: float | None = None,
             font: str | Path | None = None) -> None:
        """见 Annotation.draw()。"""
        x0, x1 = sorted((self.corner1[0], self.corner2[0]))
        y0, y1 = sorted((self.corner1[1], self.corner2[1]))
        ax.add_patch(patches.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False,
                                       **self._line_kw()))
        if self.text:
            ax.text(x0, y0, self.text, ha="left", va="bottom", **self._text_kw(font))


@dataclass
class Measure(Annotation):
    """
    测量线：两端带短竖线，中间标出实际长度（例如涂层厚度、颗粒尺寸）。

    Parameters
    ----------
    start : tuple of float
        起点 (x, y)，单位 px。
    end : tuple of float
        终点 (x, y)，单位 px。
    unit : str, optional
        显示长度的单位，如 "nm"、"um"，默认 "um"。
    text : str, optional
        自定义文字；为空时自动写成测得的长度，默认 ""。
    digits : int, optional
        自动文字的有效数字位数，默认 3。
    """

    kind: ClassVar[str] = "measure"

    start: Point
    end: Point
    unit: str = "um"
    text: str = ""
    digits: int = 3

    @property
    def length_px(self) -> float:
        """
        测量线的像素长度。

        Returns
        -------
        float
            两点间距离，单位 px。
        """
        return math.dist(self.start, self.end)

    def length(self, pixel_size: float) -> float:
        """
        测量线的实际长度。

        Parameters
        ----------
        pixel_size : float
            像素尺寸，单位 m/px。

        Returns
        -------
        float
            实际长度，单位为 self.unit。

        Raises
        ------
        ValueError
            单位无法识别时。
        """
        if self.unit not in _UNIT_TO_M:
            raise ValueError(f"不认识的单位 {self.unit!r}")
        return self.length_px * pixel_size / _UNIT_TO_M[self.unit]

    def label(self, pixel_size: float | None) -> str:
        """
        测量线上显示的文字。

        Parameters
        ----------
        pixel_size : float or None
            像素尺寸，单位 m/px；为 None 时显示像素长度。

        Returns
        -------
        str
            自定义文字，或测得的长度（如 "1.23 µm"）。
        """
        if self.text:
            return self.text
        if pixel_size is None:
            return format_length(self.length_px, "px", self.digits)
        return format_length(self.length(pixel_size), self.unit, self.digits)

    def draw(self, ax: Axes, *, pixel_size: float | None = None,
             font: str | Path | None = None) -> None:
        """见 Annotation.draw()。"""
        ax.annotate("", xy=self.end, xytext=self.start,
                    arrowprops=dict(arrowstyle="|-|", color=self.color,
                                    lw=self.linewidth, linestyle=self.linestyle,
                                    shrinkA=0, shrinkB=0,
                                    mutation_scale=3 * self.linewidth + 4))
        # 文字放在线段中点，沿垂直于线段的方向偏到"上方"一侧（竖线时在左侧）
        (x0, y0), (x1, y1) = self.start, self.end
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        angle = math.degrees(math.atan2(-(y1 - y0), x1 - x0))   # y 轴向下，取负
        if angle > 90:
            angle -= 180
        elif angle <= -90:
            angle += 180
        off = 0.4 * self.fontsize + self.linewidth
        rad = math.radians(angle)
        ax.annotate(self.label(pixel_size), xy=(mx, my),
                    xytext=(-off * math.sin(rad), off * math.cos(rad)),
                    textcoords="offset points", rotation=angle, rotation_mode="anchor",
                    ha="center", va="bottom",
                    **self._text_kw(font))


def draw_annotations(ax: Axes, annotations: Iterable[Annotation] | None, *,
                     pixel_size: float | None = None,
                     font: str | Path | None = None) -> None:
    """
    依次把多个标注画到 ax 上。

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        显示 SEM 图的坐标轴（数据坐标 = 图像像素坐标）。
    annotations : iterable of Annotation or None
        要画的标注；None 或空列表时什么也不画。
    pixel_size : float or None, optional
        像素尺寸，单位 m/px，测量线换算实际长度时使用，默认 None。
    font : str or pathlib.Path or None, optional
        标注没有单独指定字体时使用的字体，默认 None。

    Raises
    ------
    TypeError
        列表里有不是 Annotation 的对象时。
    """
    for ann in annotations or ():
        if not isinstance(ann, Annotation):
            raise TypeError(f"不是标注对象：{ann!r}")
        ann.draw(ax, pixel_size=pixel_size, font=font)
