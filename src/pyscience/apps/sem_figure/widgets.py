# SPDX-License-Identifier: GPL-3.0-or-later
"""
SEM 标尺与组图程序里复用的界面小部件

- ColorPicker：一排色块 + 自定义颜色输入框；
- LabeledSlider：带名称和当前数值的滑块；
- section()：带图标标题的卡片，用来给设置分组；
- overlay_shapes()：在预览图上画“跟随鼠标”的标注草图（两点工具的交互提示）。

这些部件只依赖 flet 和 matplotlib，不涉及具体的 SEM 处理逻辑。
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import Any

import flet as ft
import flet.canvas as cv
from matplotlib import colors as mcolors

__all__ = [
    "ANNOTATION_SWATCHES",
    "BAR_SWATCHES",
    "ColorPicker",
    "LabeledSlider",
    "overlay_shapes",
    "section",
    "to_hex",
]

#: 标注的预设颜色：(颜色值, 名称)。
ANNOTATION_SWATCHES = [
    ("#FFEB3B", "黄色"), ("#FFFFFF", "白色"), ("#000000", "黑色"), ("#FF3B30", "红色"),
    ("#00E5FF", "青色"), ("#76FF03", "绿色"), ("#FF40FF", "品红"), ("#FF9100", "橙色"),
]
#: 标尺的预设颜色。
BAR_SWATCHES = [("#FFFFFF", "白色"), ("#000000", "黑色"), ("#FFEB3B", "黄色")]


def is_mounted(control: ft.Control) -> bool:
    """
    控件是否已经显示在页面上（只有显示后才能调用 update()）。

    Parameters
    ----------
    control : flet.Control
        要检查的控件。

    Returns
    -------
    bool
        已加到页面上时为 True。
    """
    try:
        return control.page is not None
    except RuntimeError:          # Flet 在控件还没加到页面时会报错
        return False


def to_hex(color: str) -> str:
    """
    把 matplotlib 认识的任意颜色写法转成 "#RRGGBB"。

    Parameters
    ----------
    color : str
        颜色，如 "yellow"、"#ff0"、"#FFEB3B"、"tab:red"。

    Returns
    -------
    str
        大写的 "#RRGGBB"。

    Raises
    ------
    ValueError
        matplotlib 不认识这个颜色时。
    """
    text = color.strip()
    if not mcolors.is_color_like(text):
        raise ValueError(f"不认识的颜色 {color!r}，请写成 #RRGGBB 或英文颜色名")
    return mcolors.to_hex(text).upper()


def section(title: str, icon: ft.IconData, controls: list[ft.Control],
            trailing: ft.Control | None = None) -> ft.Container:
    """
    带图标标题的设置卡片。

    Parameters
    ----------
    title : str
        标题文字。
    icon : flet.IconData
        标题前的图标。
    controls : list of flet.Control
        卡片里的控件，从上到下排列。
    trailing : flet.Control or None, optional
        标题行右侧的控件（如按钮），默认 None。

    Returns
    -------
    flet.Container
        卡片控件。
    """
    header = ft.Row(
        [ft.Icon(icon, size=18, color=ft.Colors.PRIMARY),
         ft.Text(title, weight=ft.FontWeight.W_600, size=14, expand=True)]
        + ([trailing] if trailing is not None else []),
        spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )
    return ft.Container(
        ft.Column([header, *controls], spacing=10),
        padding=ft.Padding.all(14), border_radius=12,
        bgcolor=ft.Colors.SURFACE,
        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
    )


class LabeledSlider:
    """
    带名称和当前数值显示的滑块。

    拖动时只更新数字；松开鼠标后才调用 on_change_end，避免拖动过程中反复重画预览。

    Parameters
    ----------
    label : str
        名称，如 "线宽"。
    value : float
        初始值。
    min : float
        最小值。
    max : float
        最大值。
    step : float
        步长。
    fmt : str, optional
        数值的显示格式，默认 "{:g}"。
    unit : str, optional
        数值后面的单位，如 " pt"，默认 ""。
    on_change_end : callable or None, optional
        松开滑块后的回调，参数为 flet 事件，默认 None。
    """

    def __init__(self, label: str, value: float, min: float, max: float, step: float,
                 fmt: str = "{:g}", unit: str = "",
                 on_change_end: Callable[[ft.Event], Any] | None = None) -> None:
        """
        创建滑块和两侧的文字。

        Parameters
        ----------
        label : str
            名称。
        value : float
            初始值。
        min : float
            最小值。
        max : float
            最大值。
        step : float
            步长。
        fmt : str, optional
            数值显示格式，默认 "{:g}"。
        unit : str, optional
            数值单位，默认 ""。
        on_change_end : callable or None, optional
            松开滑块后的回调，默认 None。
        """
        self.fmt, self.unit = fmt, unit
        self.slider = ft.Slider(
            value=value, min=min, max=max, divisions=round((max - min) / step),
            expand=True, on_change=self._on_change, on_change_end=on_change_end,
            padding=ft.Padding.symmetric(horizontal=8),
        )
        self.value_text = ft.Text(self._format(value), size=12, width=58,
                                  text_align=ft.TextAlign.RIGHT)
        self.control = ft.Row(
            [ft.Text(label, size=13, width=64), self.slider, self.value_text],
            spacing=0, vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def _format(self, value: float) -> str:
        """
        数值显示文字。

        Parameters
        ----------
        value : float
            数值。

        Returns
        -------
        str
            按 fmt 和 unit 格式化后的文字。
        """
        return self.fmt.format(value) + self.unit

    def _on_change(self, e: ft.Event) -> None:
        """
        拖动时更新右侧数字。

        Parameters
        ----------
        e : flet.Event
            滑块事件。
        """
        self.value_text.value = self._format(self.value)
        self.value_text.update()

    @property
    def value(self) -> float:
        """
        当前值。

        Returns
        -------
        float
            滑块的值。
        """
        return float(self.slider.value)

    @value.setter
    def value(self, v: float) -> None:
        """
        设置当前值（不触发回调）。

        Parameters
        ----------
        v : float
            新的值。
        """
        self.slider.value = v
        self.value_text.value = self._format(v)


class ChoiceGrid:
    """
    带图标和文字的单选按钮网格（用于选择标注工具）。

    Parameters
    ----------
    options : list of tuple
        选项 (值, 文字, 图标)。
    value : str
        初始选中的值。
    columns : int, optional
        每行几个按钮，默认 3。
    width : float, optional
        整个网格的宽度，px，默认 360。
    on_change : callable or None, optional
        选中项改变后的回调，参数为新的值，默认 None。
    """

    def __init__(self, options: list[tuple[str, str, ft.IconData]], value: str,
                 columns: int = 3, width: float = 360,
                 on_change: Callable[[str], Any] | None = None) -> None:
        """
        创建按钮网格。

        Parameters
        ----------
        options : list of tuple
            选项 (值, 文字, 图标)。
        value : str
            初始选中的值。
        columns : int, optional
            每行几个按钮，默认 3。
        width : float, optional
            整个网格的宽度，px，默认 360。
        on_change : callable or None, optional
            选中项改变后的回调，默认 None。
        """
        self._value = value
        self.on_change = on_change
        gap = 6
        item_w = (width - gap * (columns - 1)) / columns
        self.buttons = [self._button(v, text, icon, item_w) for v, text, icon in options]
        self.control = ft.Row(self.buttons, spacing=gap, run_spacing=gap, wrap=True,
                              width=width)
        self._mark()

    def _button(self, value: str, text: str, icon: ft.IconData,
                width: float) -> ft.Container:
        """
        一个选项按钮。

        Parameters
        ----------
        value : str
            选项的值。
        text : str
            显示的文字。
        icon : flet.IconData
            图标。
        width : float
            按钮宽度，px。

        Returns
        -------
        flet.Container
            按钮控件。
        """
        return ft.Container(
            ft.Row([ft.Icon(icon, size=18), ft.Text(text, size=13)], spacing=6,
                   alignment=ft.MainAxisAlignment.CENTER, tight=True),
            width=width, height=36, border_radius=8, data=value,
            alignment=ft.Alignment.CENTER, ink=True,
            on_click=lambda e, v=value: self._set(v),
        )

    def _mark(self) -> None:
        """高亮当前选中的按钮。"""
        for b in self.buttons:
            selected = b.data == self._value
            b.bgcolor = ft.Colors.PRIMARY if selected else ft.Colors.SURFACE_CONTAINER_HIGH
            color = ft.Colors.ON_PRIMARY if selected else ft.Colors.ON_SURFACE
            icon, text = b.content.controls
            icon.color = color
            text.color = color
            text.weight = ft.FontWeight.W_600 if selected else ft.FontWeight.NORMAL

    def _set(self, value: str) -> None:
        """
        选中一个选项并通知回调。

        Parameters
        ----------
        value : str
            选项的值。
        """
        changed = value != self._value
        self._value = value
        self._mark()
        if is_mounted(self.control):
            self.control.update()
        if changed and self.on_change is not None:
            self.on_change(value)

    @property
    def value(self) -> str:
        """
        当前选中的值。

        Returns
        -------
        str
            选项的值。
        """
        return self._value

    @value.setter
    def value(self, value: str) -> None:
        """
        选中一个选项（会触发 on_change）。

        Parameters
        ----------
        value : str
            选项的值。
        """
        self._set(value)


class ColorPicker:
    """
    一排预设色块，加一个可以输入任意颜色的输入框。

    Parameters
    ----------
    swatches : list of tuple of str
        预设颜色 (颜色值, 名称)。
    value : str
        初始颜色。
    on_change : callable or None, optional
        颜色改变后的回调，参数为新颜色 "#RRGGBB"，默认 None。
    """

    def __init__(self, swatches: list[tuple[str, str]], value: str,
                 on_change: Callable[[str], Any] | None = None) -> None:
        """
        创建色块和输入框。

        Parameters
        ----------
        swatches : list of tuple of str
            预设颜色 (颜色值, 名称)。
        value : str
            初始颜色。
        on_change : callable or None, optional
            颜色改变后的回调，默认 None。
        """
        self.swatches = [(to_hex(c), name) for c, name in swatches]
        self._value = to_hex(value)
        self.on_change = on_change
        self.chips = [self._chip(c, name) for c, name in self.swatches]
        self.custom = ft.TextField(
            value=self._value, width=96, dense=True, text_size=12,
            content_padding=ft.Padding.symmetric(horizontal=8, vertical=6),
            tooltip="自定义颜色：#RRGGBB 或英文颜色名，回车确认",
            on_submit=self._on_custom, on_blur=self._on_custom,
        )
        self.control = ft.Row([*self.chips, self.custom], spacing=6, run_spacing=6,
                              wrap=True, expand=True,
                              vertical_alignment=ft.CrossAxisAlignment.CENTER)
        self._mark()

    def _chip(self, color: str, name: str) -> ft.Container:
        """
        一个可点击的圆形色块。

        Parameters
        ----------
        color : str
            颜色 "#RRGGBB"。
        name : str
            颜色名称（鼠标悬停提示）。

        Returns
        -------
        flet.Container
            色块控件。
        """
        return ft.Container(
            width=24, height=24, border_radius=12, bgcolor=color, tooltip=name,
            data=color, on_click=lambda e, c=color: self._set(c),
        )

    def _mark(self) -> None:
        """给当前颜色的色块加粗边框。"""
        for chip in self.chips:
            selected = chip.data == self._value
            chip.border = ft.Border.all(3 if selected else 1,
                                        ft.Colors.PRIMARY if selected else ft.Colors.OUTLINE)

    def _set(self, color: str) -> None:
        """
        选中一种颜色并通知回调。

        Parameters
        ----------
        color : str
            颜色 "#RRGGBB"。
        """
        changed = color != self._value
        self._value = color
        self.custom.value = color
        self.custom.error = None
        self._mark()
        if is_mounted(self.control):
            self.control.update()
        if changed and self.on_change is not None:
            self.on_change(color)

    def _on_custom(self, e: ft.Event) -> None:
        """
        输入框回车或失去焦点：检查并采用输入的颜色。

        Parameters
        ----------
        e : flet.Event
            输入框事件。
        """
        try:
            color = to_hex(self.custom.value or "")
        except ValueError as exc:
            self.custom.error = "颜色无效"
            self.custom.tooltip = str(exc)
            if is_mounted(self.custom):
                self.custom.update()
            return
        self._set(color)

    @property
    def value(self) -> str:
        """
        当前颜色。

        Returns
        -------
        str
            "#RRGGBB"。
        """
        return self._value

    @value.setter
    def value(self, color: str) -> None:
        """
        设置当前颜色（会触发 on_change）。

        Parameters
        ----------
        color : str
            任意 matplotlib 能识别的颜色，如 "red"、"#FF0000"。

        Raises
        ------
        ValueError
            颜色无效时。
        """
        self._set(to_hex(color))


def _arrow_head(x1: float, y1: float, x2: float, y2: float, size: float) -> list:
    """
    箭头三角形的路径（尖端在 (x2, y2)）。

    Parameters
    ----------
    x1, y1 : float
        箭尾，显示坐标。
    x2, y2 : float
        箭头尖端，显示坐标。
    size : float
        三角形长度，显示像素。

    Returns
    -------
    list of flet.canvas.Path.PathElement
        三角形路径。
    """
    ang = math.atan2(y2 - y1, x2 - x1)
    half = math.radians(22)
    pts = [(x2 - size * math.cos(ang - half), y2 - size * math.sin(ang - half)),
           (x2 - size * math.cos(ang + half), y2 - size * math.sin(ang + half))]
    return [cv.Path.MoveTo(x2, y2), cv.Path.LineTo(*pts[0]), cv.Path.LineTo(*pts[1]),
            cv.Path.Close()]


def overlay_shapes(tool: str, p1: tuple[float, float] | None,
                   p2: tuple[float, float] | None, color: str = "#FFEB3B",
                   width: float = 2.0, text: str = "",
                   label: str = "") -> list[cv.Shape]:
    """
    预览图上的标注草图：已点的第一个点、跟随鼠标的线/框/圆，以及十字光标。

    坐标都是预览图上的显示坐标（像素）。草图用虚线画，表示“还没确定”。

    Parameters
    ----------
    tool : str
        "arrow"、"text"、"circle"、"rectangle"、"measure" 或 "none"。
    p1 : tuple of float or None
        已点的第一个点；None 表示还没点。
    p2 : tuple of float or None
        鼠标当前位置；None 表示鼠标不在图上。
    color : str, optional
        草图颜色，默认 "#FFEB3B"。
    width : float, optional
        草图线宽（显示像素），默认 2。
    text : str, optional
        文字工具跟随鼠标显示的文字，默认 ""。
    label : str, optional
        显示在线段旁的说明，如测量线的实时长度，默认 ""。

    Returns
    -------
    list of flet.canvas.Shape
        要画到 Canvas 上的图形。
    """
    if tool == "none":
        return []
    dashed = ft.Paint(color=color, stroke_width=max(width, 1.5), style=ft.PaintingStyle.STROKE,
                      stroke_dash_pattern=[8, 5], anti_alias=True)
    solid = ft.Paint(color=color, style=ft.PaintingStyle.FILL, anti_alias=True)
    halo = ft.Paint(color="#99000000", stroke_width=max(width, 1.5) + 2.5,
                    style=ft.PaintingStyle.STROKE, anti_alias=True)
    label_style = ft.TextStyle(size=13, color=color, weight=ft.FontWeight.BOLD,
                               bgcolor="#99000000")   # 半透明黑底，亮暗背景上都看得清
    shapes: list[cv.Shape] = []

    if p2 is not None and (p1 is None or tool == "text"):
        x, y = p2
        cross = ft.Paint(color=color, stroke_width=1, style=ft.PaintingStyle.STROKE)
        shapes += [cv.Line(x - 9, y, x - 3, y, cross), cv.Line(x + 3, y, x + 9, y, cross),
                   cv.Line(x, y - 9, x, y - 3, cross), cv.Line(x, y + 3, x, y + 9, cross)]
        if tool == "text" and text:
            shapes.append(cv.Text(x, y, text, style=ft.TextStyle(size=14, color=color),
                                  alignment=ft.Alignment.CENTER))
    if p1 is None or tool == "text":
        return shapes

    x1, y1 = p1
    shapes += [cv.Circle(x1, y1, 5, halo), cv.Circle(x1, y1, 4, solid)]
    if p2 is None:
        return shapes
    x2, y2 = p2
    if tool in ("arrow", "measure"):
        shapes += [cv.Line(x1, y1, x2, y2, halo), cv.Line(x1, y1, x2, y2, dashed)]
        if tool == "arrow" and math.dist(p1, p2) > 3:
            shapes.append(cv.Path(_arrow_head(x1, y1, x2, y2, 10 + 2 * width), solid))
        if tool == "measure" and math.dist(p1, p2) > 3:
            ang = math.atan2(y2 - y1, x2 - x1) + math.pi / 2
            dx, dy = 7 * math.cos(ang), 7 * math.sin(ang)
            for x, y in (p1, p2):
                shapes.append(cv.Line(x - dx, y - dy, x + dx, y + dy, dashed))
    elif tool == "rectangle":
        left, top = min(x1, x2), min(y1, y2)
        w, h = abs(x2 - x1), abs(y2 - y1)
        shapes += [cv.Rect(left, top, w, h, paint=halo), cv.Rect(left, top, w, h, paint=dashed)]
    elif tool == "circle":
        r = math.dist(p1, p2)
        shapes += [cv.Circle(x1, y1, r, halo), cv.Circle(x1, y1, r, dashed),
                   cv.Line(x1, y1, x2, y2, dashed)]
    shapes.append(cv.Circle(x2, y2, 3.5, solid))
    if label:
        shapes.append(cv.Text(x2 + 12, y2 - 12, label, style=label_style))
    return shapes
