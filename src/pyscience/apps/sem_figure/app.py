# SPDX-License-Identifier: GPL-3.0-or-later
"""
SEM 标尺与组图 —— Flet 图形界面。

两个标签页：
- SEM 标尺：批量读取 SEM 图，自动裁掉信息栏，加标尺，预览并 1:1 导出；
- 组图：把多张图拼成带 (a)(b)(c) 编号的组图，预览并保存。

启动方式::

    uv run pyscience-sem                       # 安装后
    uv run python -m pyscience.apps.sem_figure  # 源码目录里
"""

from __future__ import annotations

import asyncio
import math
from collections.abc import Callable
from pathlib import Path
from typing import Any

import flet as ft

from pyscience import __version__, fonts
from pyscience.apps.sem_figure import services
from pyscience.sem import annotate

__all__ = ["SemFigureApp", "main", "run"]

APP_TITLE = "PyScience · SEM 标尺与组图"

UNIT_OPTIONS = [("nm", "nm"), ("um", "µm"), ("mm", "mm")]
LOCATION_OPTIONS = [
    ("lower right", "右下"), ("lower left", "左下"), ("lower center", "下中"),
    ("upper right", "右上"), ("upper left", "左上"), ("upper center", "上中"),
]
COLOR_OPTIONS = [("white", "白色"), ("black", "黑色"), ("yellow", "黄色")]
FORMAT_OPTIONS = [("png", "PNG"), ("tif", "TIFF"), ("jpg", "JPEG")]
SCALE_LOC_OPTIONS = [("top", "上方"), ("bottom", "下方")]
ANNOTATION_TOOLS = [
    ("none", "不标注"), ("arrow", "箭头"), ("text", "文字"),
    ("circle", "圆圈"), ("rectangle", "方框"), ("measure", "测量线"),
]
ANNOTATION_COLORS = [("yellow", "黄色"), ("white", "白色"), ("black", "黑色"),
                     ("red", "红色"), ("cyan", "青色")]
TOOL_HINTS = {
    "none": "选一个标注工具，然后在右边预览图上点击。",
    "arrow": "箭头：先点箭尾（文字写在这里），再点箭头指向的位置。",
    "text": "文字：先在“标注文字”里输入，再在图上点一下放置。",
    "circle": "圆圈：先点圆心，再点圆边上的一点。",
    "rectangle": "方框：依次点方框的两个对角。",
    "measure": "测量线：点起点和终点，自动标出实际长度（单位同标尺）。",
}
TOOL_NAMES = dict(ANNOTATION_TOOLS)
#: 排在字体列表最前面的常用字体（没安装的也保留 Times New Roman，会自动回退）。
COMMON_FONTS = ["Times New Roman", "Arial", "Helvetica", "Calibri",
                "Liberation Serif", "Liberation Sans", "DejaVu Serif", "DejaVu Sans"]


def font_choices() -> list[str]:
    """
    生成字体下拉框的选项：常用字体在前，其余已安装字体按字母排序。

    Returns
    -------
    list of str
        字体族名称列表；Times New Roman 总在第一位，即使电脑上没有安装。
    """
    installed = fonts.available_fonts()
    installed_cf = {f.casefold() for f in installed}
    common = [f for f in COMMON_FONTS
              if f == fonts.DEFAULT_FONT or f.casefold() in installed_cf]
    common_cf = {f.casefold() for f in common}
    return common + [f for f in installed if f.casefold() not in common_cf]


def font_note(name: str | None) -> str:
    """
    说明某个字体实际会用哪个字体显示。

    Parameters
    ----------
    name : str or None
        下拉框里选中的字体名。

    Returns
    -------
    str
        字体已安装时返回空字符串；否则返回“未安装 X，实际使用 Y”之类的提示。
    """
    if not name or fonts.font_exists(name):
        return ""
    used = fonts.resolve_font(name, warn=False)
    return f"未安装此字体，改用 {used}"


def _dropdown(label: str, options: list[tuple[str, str]], value: str,
              width: float = 150,
              on_select: Callable[[ft.Event], Any] | None = None) -> ft.Dropdown:
    """
    创建一个下拉框。

    Parameters
    ----------
    label : str
        标签文字。
    options : list of tuple of str
        (值, 显示文字) 列表。
    value : str
        初始值。
    width : float, optional
        宽度，默认 150。
    on_select : callable or None, optional
        选中后的回调，默认 None。

    Returns
    -------
    flet.Dropdown
        下拉框控件。
    """
    return ft.Dropdown(
        label=label, value=value, width=width, dense=True, on_select=on_select,
        options=[ft.DropdownOption(key=k, text=t) for k, t in options],
    )


def _font_dropdown(label: str, choices: list[str], width: float = 230,
                   on_select: Callable[[ft.Event], Any] | None = None) -> ft.Dropdown:
    """
    创建可输入搜索的字体下拉框，默认选中 Times New Roman。

    Parameters
    ----------
    label : str
        标签文字。
    choices : list of str
        字体名称列表，见 font_choices()。
    width : float, optional
        宽度，默认 230。
    on_select : callable or None, optional
        选中后的回调，默认 None。

    Returns
    -------
    flet.Dropdown
        下拉框控件。
    """
    return ft.Dropdown(
        label=label, value=fonts.DEFAULT_FONT, width=width, dense=True,
        editable=True, enable_filter=True, menu_height=360, on_select=on_select,
        options=[ft.DropdownOption(key=f, text=f) for f in choices],
        helper_text=font_note(fonts.DEFAULT_FONT) or None,
    )


def _number_field(label: str, value: str, width: float = 110,
                  hint: str | None = None) -> ft.TextField:
    """
    创建一个数字输入框。

    Parameters
    ----------
    label : str
        标签文字。
    value : str
        初始值（字符串）。
    width : float, optional
        宽度，默认 110。
    hint : str or None, optional
        输入框为空时的提示文字，默认 None。

    Returns
    -------
    flet.TextField
        输入框控件。
    """
    return ft.TextField(label=label, value=value, width=width, dense=True,
                        hint_text=hint, keyboard_type=ft.KeyboardType.NUMBER)


def _parse_float(field: ft.TextField, name: str, allow_empty: bool = False
                 ) -> float | None:
    """
    读取输入框里的数字。

    Parameters
    ----------
    field : flet.TextField
        输入框。
    name : str
        参数名，用于错误提示。
    allow_empty : bool, optional
        是否允许留空（留空返回 None），默认 False。

    Returns
    -------
    float or None
        输入的数字；allow_empty 为 True 且留空时为 None。

    Raises
    ------
    ValueError
        输入不是数字，或不允许留空却留空时。
    """
    text = (field.value or "").strip()
    if not text:
        if allow_empty:
            return None
        raise ValueError(f"“{name}”不能为空")
    try:
        return float(text)
    except ValueError:
        raise ValueError(f"“{name}”应为数字，现在是 {text!r}") from None


class SemFigureApp:
    """
    SEM 标尺与组图程序的界面和状态。

    Parameters
    ----------
    page : flet.Page
        Flet 页面对象。
    """

    def __init__(self, page: ft.Page) -> None:
        """
        初始化界面状态并创建全部控件。

        Parameters
        ----------
        page : flet.Page
            Flet 页面对象。
        """
        self.page = page
        self._lock = asyncio.Lock()           # matplotlib 不是线程安全的：一次只算一张
        self.picker = ft.FilePicker()         # 在 page 上下文里创建时自动注册

        # ---- SEM 标尺页状态 ----
        self.sem_files: list[Path] = []
        self.sem_index: int | None = None
        self.annotations: dict[Path, list[annotate.Annotation]] = {}
        self._pending_point: tuple[float, float] | None = None   # 两点式标注的第一个点
        self._preview_png: bytes | None = None
        self._image_shape: tuple[int, int] | None = None         # 当前图 (高, 宽)，px
        self._pixel_size: float | None = None                    # 当前图像素尺寸，m/px
        self._preview_box: tuple[float, float] = (900.0, 640.0)  # 预览区可用大小
        self._display_scale: float = 0.0                         # 显示像素 / 图像像素

        # ---- 组图页状态 ----
        self.panel_files: list[Path] = []

        # 字体列表：扫描一次系统字体，两个页面共用
        self.font_choices = font_choices()

        self._build_scalebar_controls()
        self._build_combine_controls()

    # ==================================================================
    # 通用
    # ==================================================================
    def notify(self, message: str, error: bool = False) -> None:
        """
        在窗口底部弹出提示。

        Parameters
        ----------
        message : str
            提示文字。
        error : bool, optional
            是否为错误提示（红色背景），默认 False。
        """
        self.page.show_dialog(ft.SnackBar(
            ft.Text(message),
            bgcolor=ft.Colors.ERROR_CONTAINER if error else None,
            duration=ft.Duration(seconds=5 if error else 3),
        ))

    async def _run(self, func: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
        """
        在后台线程里运行耗时的计算，避免界面卡住。

        Parameters
        ----------
        func : callable
            要运行的函数。
        *args
            位置参数。
        **kwargs
            关键字参数。

        Returns
        -------
        Any
            func 的返回值。
        """
        async with self._lock:
            return await asyncio.to_thread(func, *args, **kwargs)

    @staticmethod
    def _placeholder(text: str) -> ft.Control:
        """
        预览区域的占位文字。

        Parameters
        ----------
        text : str
            显示的文字。

        Returns
        -------
        flet.Control
            占位控件。
        """
        return ft.Text(text, color=ft.Colors.ON_SURFACE_VARIANT, text_align=ft.TextAlign.CENTER)

    # ==================================================================
    # SEM 标尺页
    # ==================================================================
    def _build_scalebar_controls(self) -> None:
        """创建 SEM 标尺页的控件。"""
        auto = self._on_sem_option_change
        self.sem_list = ft.ListView(expand=True, spacing=2)
        self.length = _number_field("标尺长度", "10", hint="留空=自动")
        self.units = _dropdown("单位", UNIT_OPTIONS, "um", 100, auto)
        self.fontsize = _number_field("字号 (pt)", "14", 100)
        self.bar_font = _font_dropdown("字体", self.font_choices,
                                       on_select=self._on_sem_font_change)
        self.bar_color = _dropdown("颜色", COLOR_OPTIONS, "white", 110, auto)
        self.location = _dropdown("位置", LOCATION_OPTIONS, "lower right", 110, auto)
        self.text_loc = _dropdown("文字位置", SCALE_LOC_OPTIONS, "top", 120, auto)
        self.box = ft.Switch(label="半透明黑底", value=False, on_change=auto)
        self.crop = ft.Switch(label="自动裁掉信息栏", value=True, on_change=auto)
        self.stretch = ft.Switch(label="拉伸对比度", value=False, on_change=auto)
        self.manual_px = _number_field("手动像素尺寸", "", 140, hint="无元数据时填写")
        self.manual_unit = _dropdown("单位", UNIT_OPTIONS, "nm", 100)
        self.out_format = _dropdown("导出格式", FORMAT_OPTIONS, "png", 120)
        self.out_dir = ft.TextField(label="输出文件夹", dense=True, expand=True,
                                    hint_text="留空=原图所在文件夹/scalebar")
        self.send_to_panel = ft.Checkbox(label="导出后加入组图列表", value=True)
        # ---- 标注 ----
        self.ann_tool = _dropdown("标注工具", ANNOTATION_TOOLS, "none", 140,
                                  self._on_tool_change)
        self.ann_color = _dropdown("颜色", ANNOTATION_COLORS, "yellow", 110)
        self.ann_width = _number_field("线宽 (pt)", "2", 100)
        self.ann_text = ft.TextField(label="标注文字", dense=True,
                                     hint_text="箭头、圆圈、方框旁的文字，可留空")
        self.ann_hint = ft.Text(TOOL_HINTS["none"], size=12,
                                color=ft.Colors.ON_SURFACE_VARIANT)
        self.ann_list = ft.ListView(spacing=0)
        self.sem_info = ft.Text("", selectable=True, size=12)
        self.sem_busy = ft.ProgressRing(width=18, height=18, visible=False)
        self.sem_preview = ft.Container(
            content=self._placeholder("点击“添加 SEM 图片”开始"),
            expand=True, alignment=ft.Alignment.CENTER,
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST, border_radius=8, padding=8,
            on_size_change=self._on_preview_resize,
        )

    def scalebar_view(self) -> ft.Control:
        """
        组装 SEM 标尺页。

        Returns
        -------
        flet.Control
            标尺页的根控件。
        """
        left = ft.Column(
            width=380, scroll=ft.ScrollMode.AUTO, spacing=10,
            controls=[
                ft.Row([
                    ft.FilledButton(content="添加 SEM 图片", icon=ft.Icons.ADD_PHOTO_ALTERNATE,
                                    on_click=self._on_add_sem),
                    ft.TextButton(content="清空", icon=ft.Icons.CLEAR_ALL,
                                  on_click=self._on_clear_sem),
                ]),
                ft.Container(self.sem_list, height=180, border_radius=8,
                             border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT)),
                ft.Text("标尺", weight=ft.FontWeight.BOLD),
                ft.Row([self.length, self.units, self.fontsize], wrap=True),
                self.bar_font,
                ft.Row([self.bar_color, self.location, self.text_loc], wrap=True),
                ft.Row([self.box, self.stretch], wrap=True),
                self.crop,
                ft.Text("标注", weight=ft.FontWeight.BOLD),
                ft.Row([self.ann_tool, self.ann_color, self.ann_width], wrap=True),
                self.ann_text,
                self.ann_hint,
                ft.Container(self.ann_list, height=110, border_radius=8,
                             border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT)),
                ft.Row([
                    ft.TextButton(content="撤销", icon=ft.Icons.UNDO,
                                  on_click=self._on_undo_annotation),
                    ft.TextButton(content="清空本图标注", icon=ft.Icons.DELETE_SWEEP,
                                  on_click=self._on_clear_annotations),
                ]),
                ft.Text("像素尺寸（只在文件没有 SEM 元数据时使用）",
                        weight=ft.FontWeight.BOLD),
                ft.Row([self.manual_px, self.manual_unit]),
                ft.Text("导出", weight=ft.FontWeight.BOLD),
                ft.Row([self.out_format]),
                ft.Row([self.out_dir,
                        ft.IconButton(ft.Icons.FOLDER_OPEN, tooltip="选择文件夹",
                                      on_click=self._on_pick_out_dir)]),
                self.send_to_panel,
            ],
        )
        actions = ft.Row([
            ft.Button(content="更新预览", icon=ft.Icons.REFRESH,
                      on_click=self._on_sem_option_change),
            ft.Button(content="导出当前", icon=ft.Icons.SAVE,
                      on_click=self._on_export_current),
            ft.FilledButton(content="全部导出", icon=ft.Icons.SAVE_ALT,
                            on_click=self._on_export_all),
            self.sem_busy,
        ], wrap=True)
        right = ft.Column(
            expand=True,
            controls=[actions, self.sem_info, self.sem_preview],
        )
        return ft.Container(ft.Row([left, ft.VerticalDivider(width=1), right],
                                   expand=True, vertical_alignment=ft.CrossAxisAlignment.START),
                            padding=12, expand=True)

    def _refresh_sem_list(self) -> None:
        """根据 self.sem_files 重画文件列表。"""
        self.sem_list.controls = [
            ft.ListTile(
                title=ft.Text(p.name, size=13), dense=True,
                selected=(i == self.sem_index),
                on_click=lambda e, i=i: self.page.run_task(self._select_sem, i),
            )
            for i, p in enumerate(self.sem_files)
        ]
        self.sem_list.update()

    def _bar_options(self) -> dict[str, Any]:
        """
        从界面读取标尺参数。

        Returns
        -------
        dict
            可直接传给 SEMImage.plot()/save() 的参数
            （length、units、fontsize、font、color、location、scale_loc、box、
            stretch）。标注不在这里，由 _annotations_for() 按图片给出。

        Raises
        ------
        ValueError
            输入框里不是数字时。
        """
        length = _parse_float(self.length, "标尺长度", allow_empty=True)
        if length is not None and length.is_integer():
            length = int(length)              # 标尺上显示 "10 µm" 而不是 "10.0 µm"
        return dict(
            length=length,
            units=self.units.value,
            fontsize=_parse_float(self.fontsize, "字号"),
            font=(self.bar_font.value or "").strip() or None,
            color=self.bar_color.value,
            location=self.location.value,
            scale_loc=self.text_loc.value,
            box=bool(self.box.value),
            stretch=bool(self.stretch.value),
        )

    def _load_current(self) -> Any:
        """
        读取当前选中的 SEM 图（在后台线程里调用）。

        Returns
        -------
        SEMImage
            读取后的图。
        """
        path = self.sem_files[self.sem_index]
        return self._load(path)

    def _load(self, path: Path) -> Any:
        """
        按界面上的设置读取一张 SEM 图。

        Parameters
        ----------
        path : pathlib.Path
            图片路径。

        Returns
        -------
        SEMImage
            读取后的图。
        """
        pixel = _parse_float(self.manual_px, "手动像素尺寸", allow_empty=True)
        return services.load_sem(path, pixel_size=pixel, unit=self.manual_unit.value,
                                 crop=bool(self.crop.value))

    async def _on_add_sem(self, e: ft.Event) -> None:
        """
        “添加 SEM 图片”按钮：选择文件并加入列表。

        Parameters
        ----------
        e : flet.Event
            点击事件。
        """
        files = await self.picker.pick_files(
            dialog_title="选择 SEM 图片", allow_multiple=True,
            allowed_extensions=services.SUPPORTED_IMAGE_EXTENSIONS,
        )
        new = [Path(f.path) for f in files or [] if f.path]
        if not new:
            return
        first_new = len(self.sem_files)
        self.sem_files.extend(p for p in new if p not in self.sem_files)
        self.sem_index = min(first_new, len(self.sem_files) - 1)
        self._refresh_sem_list()
        await self._update_sem_preview()

    async def _on_clear_sem(self, e: ft.Event) -> None:
        """
        “清空”按钮：清空 SEM 文件列表。

        Parameters
        ----------
        e : flet.Event
            点击事件。
        """
        self.sem_files.clear()
        self.sem_index = None
        self.annotations.clear()
        self._pending_point = None
        self._preview_png = None
        self._refresh_sem_list()
        self._refresh_annotation_list()
        self.sem_info.value = ""
        self.sem_preview.content = self._placeholder("点击“添加 SEM 图片”开始")
        self.page.update()

    async def _select_sem(self, index: int) -> None:
        """
        选中列表里的一张图并预览。

        Parameters
        ----------
        index : int
            在 self.sem_files 里的序号。
        """
        self.sem_index = index
        self._pending_point = None
        self._refresh_sem_list()
        self._refresh_annotation_list()
        await self._update_sem_preview()

    async def _on_sem_option_change(self, e: ft.Event | None = None) -> None:
        """
        参数改变或点击“更新预览”时重画预览。

        Parameters
        ----------
        e : flet.Event or None, optional
            触发事件，默认 None。
        """
        await self._update_sem_preview()

    async def _on_sem_font_change(self, e: ft.Event) -> None:
        """
        选择字体后更新提示并重画预览。

        Parameters
        ----------
        e : flet.Event
            选择事件。
        """
        self.bar_font.helper_text = font_note(self.bar_font.value) or None
        self.bar_font.update()
        await self._update_sem_preview()

    # ------------------------------------------------------------------
    # 标注
    # ------------------------------------------------------------------
    @property
    def current_path(self) -> Path | None:
        """
        当前选中的 SEM 图路径。

        Returns
        -------
        pathlib.Path or None
            没有选中图时为 None。
        """
        return None if self.sem_index is None else self.sem_files[self.sem_index]

    def _annotations_for(self, path: Path | None) -> list[annotate.Annotation] | None:
        """
        某张图的标注列表。

        Parameters
        ----------
        path : pathlib.Path or None
            图片路径。

        Returns
        -------
        list of Annotation or None
            没有标注时为 None。
        """
        return self.annotations.get(path) or None if path is not None else None

    def _preview_control(self) -> ft.Control:
        """
        按预览区大小生成可点击的预览图。

        Returns
        -------
        flet.Control
            包着预览图的 GestureDetector；图按原比例缩放到预览区内。
        """
        h, w = self._image_shape
        box_w, box_h = self._preview_box
        self._display_scale = max(min(box_w / w, box_h / h), 1e-6)
        image = ft.Image(src=self._preview_png, width=w * self._display_scale,
                         height=h * self._display_scale, fit=ft.BoxFit.FILL,
                         gapless_playback=True)
        tool = self.ann_tool.value
        return ft.GestureDetector(
            content=image, on_tap_down=self._on_preview_tap,
            mouse_cursor=ft.MouseCursor.PRECISE if tool != "none" else ft.MouseCursor.BASIC,
        )

    def _on_preview_resize(self, e: ft.LayoutSizeChangeEvent) -> None:
        """
        预览区大小变化时，重新按比例缩放预览图。

        Parameters
        ----------
        e : flet.LayoutSizeChangeEvent
            尺寸变化事件，含 width、height。
        """
        self._preview_box = (max(e.width - 16, 50), max(e.height - 16, 50))
        if self._preview_png is not None and self._image_shape is not None:
            self.sem_preview.content = self._preview_control()
            self.sem_preview.update()

    def _annotation_style(self) -> dict[str, Any]:
        """
        从界面读取标注的样式。

        Returns
        -------
        dict
            color、linewidth、fontsize（与标尺字号相同）、font（与标尺字体相同）。

        Raises
        ------
        ValueError
            线宽或字号不是数字时。
        """
        return dict(
            color=self.ann_color.value,
            linewidth=_parse_float(self.ann_width, "线宽"),
            fontsize=_parse_float(self.fontsize, "字号"),
            font=(self.bar_font.value or "").strip() or None,
        )

    def make_annotation(self, tool: str, p1: tuple[float, float],
                        p2: tuple[float, float] | None = None) -> annotate.Annotation:
        """
        按当前界面设置创建一个标注。

        测量线只标实际长度，不使用“标注文字”；其余工具把“标注文字”写在图上。

        Parameters
        ----------
        tool : str
            "arrow"、"text"、"circle"、"rectangle" 或 "measure"。
        p1 : tuple of float
            第一个点 (x, y)，单位 px（图像像素坐标）。
        p2 : tuple of float or None, optional
            第二个点；"text" 不需要，默认 None。

        Returns
        -------
        Annotation
            新建的标注对象。

        Raises
        ------
        ValueError
            工具名不对、缺少第二个点、文字标注没有文字，或样式输入不是数字时。
        """
        style = self._annotation_style()
        text = (self.ann_text.value or "").strip()
        if tool == "text":
            if not text:
                raise ValueError("请先在“标注文字”里输入要写的文字")
            return annotate.Text(p1, text, **style)
        if p2 is None:
            raise ValueError(f"{TOOL_NAMES.get(tool, tool)}需要两个点")
        if tool == "arrow":
            return annotate.Arrow(p1, p2, text, **style)
        if tool == "circle":
            return annotate.Circle(p1, math.dist(p1, p2), text, **style)
        if tool == "rectangle":
            return annotate.Rectangle(p1, p2, text, **style)
        if tool == "measure":   # 测量线只标长度，不用“标注文字”
            return annotate.Measure(p1, p2, self.units.value, **style)
        raise ValueError(f"未知的标注工具：{tool}")

    def _describe(self, ann: annotate.Annotation) -> str:
        """
        标注列表里显示的一行说明。

        Parameters
        ----------
        ann : Annotation
            标注对象。

        Returns
        -------
        str
            如 “测量线 26.0 µm”、“箭头：裂纹”。
        """
        name = TOOL_NAMES.get(ann.kind, ann.kind)
        if isinstance(ann, annotate.Measure):
            return f"{name} {ann.label(self._pixel_size)}"
        text = getattr(ann, "text", "")
        return f"{name}：{text}" if text else name

    def _refresh_annotation_list(self) -> None:
        """根据当前图的标注重画标注列表。"""
        items = self.annotations.get(self.current_path, []) if self.current_path else []
        self.ann_list.controls = [
            ft.ListTile(
                dense=True, title=ft.Text(self._describe(a), size=13),
                trailing=ft.IconButton(ft.Icons.CLOSE, icon_size=16, tooltip="删除",
                                       on_click=lambda e, i=i: self.page.run_task(
                                           self._remove_annotation, i)),
            )
            for i, a in enumerate(items)
        ]
        if self.ann_list.page is not None:
            self.ann_list.update()

    async def _remove_annotation(self, index: int) -> None:
        """
        删除当前图的第 index 个标注并刷新预览。

        Parameters
        ----------
        index : int
            标注序号。
        """
        items = self.annotations.get(self.current_path, [])
        if 0 <= index < len(items):
            items.pop(index)
        self._refresh_annotation_list()
        await self._update_sem_preview()

    async def _on_undo_annotation(self, e: ft.Event) -> None:
        """
        “撤销”按钮：取消正在点的第一个点，或删除最后一个标注。

        Parameters
        ----------
        e : flet.Event
            点击事件。
        """
        if self._pending_point is not None:
            self._pending_point = None
            self.ann_hint.value = TOOL_HINTS[self.ann_tool.value]
            self.page.update()
            return
        items = self.annotations.get(self.current_path, [])
        if items:
            await self._remove_annotation(len(items) - 1)

    async def _on_clear_annotations(self, e: ft.Event) -> None:
        """
        “清空本图标注”按钮。

        Parameters
        ----------
        e : flet.Event
            点击事件。
        """
        self._pending_point = None
        self.annotations.pop(self.current_path, None)
        self._refresh_annotation_list()
        await self._update_sem_preview()

    def _on_tool_change(self, e: ft.Event) -> None:
        """
        切换标注工具：更新提示和鼠标样式。

        Parameters
        ----------
        e : flet.Event
            选择事件。
        """
        self._pending_point = None
        self.ann_hint.value = TOOL_HINTS[self.ann_tool.value]
        if self._preview_png is not None and self._image_shape is not None:
            self.sem_preview.content = self._preview_control()
        self.page.update()

    async def _on_preview_tap(self, e: ft.TapEvent) -> None:
        """
        在预览图上点击：按当前工具放置标注。

        Parameters
        ----------
        e : flet.TapEvent
            点击事件，local_position 是相对预览图左上角的显示坐标。
        """
        tool = self.ann_tool.value
        if tool == "none" or self.current_path is None or e.local_position is None:
            return
        point = self.display_to_image(e.local_position.x, e.local_position.y)
        try:
            if tool != "text" and self._pending_point is None:
                self.make_annotation(tool, point, point)        # 先检查输入是否有效
                self._pending_point = point
                self.ann_hint.value = (f"已选第一个点 ({point[0]:.0f}, {point[1]:.0f})，"
                                       "再点第二个点。")
                self.page.update()
                return
            first, self._pending_point = self._pending_point, None
            ann = (self.make_annotation(tool, point) if tool == "text"
                   else self.make_annotation(tool, first, point))
        except ValueError as exc:
            self.notify(str(exc), error=True)
            return
        self.annotations.setdefault(self.current_path, []).append(ann)
        self.ann_hint.value = TOOL_HINTS[tool]
        self._refresh_annotation_list()
        await self._update_sem_preview()

    def display_to_image(self, x: float, y: float) -> tuple[float, float]:
        """
        预览图上的显示坐标 → 图像像素坐标（并限制在图像范围内）。

        Parameters
        ----------
        x : float
            相对预览图左边的显示坐标。
        y : float
            相对预览图上边的显示坐标。

        Returns
        -------
        tuple of float
            图像像素坐标 (x, y)。
        """
        h, w = self._image_shape
        return (min(max(x / self._display_scale, 0.0), w - 1.0),
                min(max(y / self._display_scale, 0.0), h - 1.0))

    async def _update_sem_preview(self) -> None:
        """在后台读取当前图并生成预览，完成后显示。"""
        if self.sem_index is None:
            return
        self.sem_busy.visible = True
        self.page.update()
        try:
            opts = self._bar_options()
            sem = await self._run(self._load_current)
            png = await self._run(services.preview_scalebar, sem, 1400, **opts,
                                  annotations=self._annotations_for(self.current_path))
        except Exception as exc:  # noqa: BLE001 —— 任何错误都显示给用户
            name = self.sem_files[self.sem_index].name
            msg = str(exc)
            self.sem_info.value = msg if msg.startswith(name) else f"{name}：{msg}"
            self._preview_png = None
            self.sem_preview.content = self._placeholder(
                "无法预览。\n如果文件没有 SEM 元数据（读不到像素尺寸），"
                "请在左边填写“手动像素尺寸”后点“更新预览”。")
        else:
            fov_w, fov_h = sem.field_of_view
            self.sem_info.value = (f"{sem!r}    视场 {fov_w * 1e6:.4g} × {fov_h * 1e6:.4g} µm")
            self._preview_png = png
            self._image_shape = sem.shape
            self._pixel_size = sem.pixel_size
            self.sem_preview.content = self._preview_control()
            self._refresh_annotation_list()
        finally:
            self.sem_busy.visible = False
            self.page.update()

    def _output_dir_for(self, path: Path) -> Path:
        """
        确定某张图的输出文件夹。

        Parameters
        ----------
        path : pathlib.Path
            原图路径。

        Returns
        -------
        pathlib.Path
            输入框里的文件夹；留空时为原图所在文件夹下的 scalebar 子文件夹。
        """
        text = (self.out_dir.value or "").strip()
        return Path(text) if text else path.parent / "scalebar"

    async def _on_pick_out_dir(self, e: ft.Event) -> None:
        """
        文件夹按钮：选择输出文件夹。

        Parameters
        ----------
        e : flet.Event
            点击事件。
        """
        folder = await self.picker.get_directory_path(dialog_title="选择输出文件夹")
        if folder:
            self.out_dir.value = folder
            self.out_dir.update()

    async def _export(self, paths: list[Path]) -> None:
        """
        导出若干张图，并按设置加入组图列表。

        Parameters
        ----------
        paths : list of pathlib.Path
            要导出的原图路径。
        """
        try:
            opts = self._bar_options()
        except ValueError as exc:
            self.notify(str(exc), error=True)
            return
        self.sem_busy.visible = True
        self.page.update()
        done: list[Path] = []
        failed: list[str] = []
        for path in paths:
            try:
                sem = await self._run(self._load, path)
                out = await self._run(services.export_scalebar, sem,
                                      self._output_dir_for(path),
                                      fmt=self.out_format.value, **opts,
                                      annotations=self._annotations_for(path))
                done.append(out)
            except Exception as exc:  # noqa: BLE001
                failed.append(f"{path.name}（{exc}）")
        self.sem_busy.visible = False
        if done and self.send_to_panel.value:
            self.panel_files.extend(p for p in done if p not in self.panel_files)
            self._refresh_panel_list()
        if failed:
            self.notify(f"导出 {len(done)} 张，失败 {len(failed)} 张：" + "；".join(failed),
                        error=True)
        elif done:
            self.notify(f"已导出 {len(done)} 张到 {done[-1].parent}")
        self.page.update()

    async def _on_export_current(self, e: ft.Event) -> None:
        """
        “导出当前”按钮。

        Parameters
        ----------
        e : flet.Event
            点击事件。
        """
        if self.sem_index is None:
            self.notify("还没有选中图片", error=True)
            return
        await self._export([self.sem_files[self.sem_index]])

    async def _on_export_all(self, e: ft.Event) -> None:
        """
        “全部导出”按钮。

        Parameters
        ----------
        e : flet.Event
            点击事件。
        """
        if not self.sem_files:
            self.notify("列表里还没有图片", error=True)
            return
        await self._export(list(self.sem_files))

    # ==================================================================
    # 组图页
    # ==================================================================
    def _build_combine_controls(self) -> None:
        """创建组图页的控件。"""
        self.panel_list = ft.ListView(expand=True, spacing=2)
        self.ncols = _number_field("每行几张", "2", 100)
        self.width_mm = _number_field("总宽度 (mm)", "180", 120)
        self.gap_mm = _number_field("间距 (mm)", "2", 100)
        self.label_size = _number_field("编号字号 (pt)", "10", 120)
        self.label_color = _dropdown("编号颜色", COLOR_OPTIONS, "white", 120)
        self.label_font = _font_dropdown("编号字体", self.font_choices,
                                         on_select=self._on_label_font_change)
        self.labels = ft.TextField(label="自定义编号", dense=True,
                                   hint_text="留空=(a),(b),(c)…；用逗号分隔")
        self.panel_dpi = _number_field("dpi", "600", 100)
        self.panel_busy = ft.ProgressRing(width=18, height=18, visible=False)
        self.panel_info = ft.Text("", size=12)
        self.panel_preview = ft.Container(
            content=self._placeholder("添加图片（或在“SEM 标尺”页导出）后点“预览”"),
            expand=True, alignment=ft.Alignment.CENTER,
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST, border_radius=8, padding=8,
        )

    def combine_view(self) -> ft.Control:
        """
        组装组图页。

        Returns
        -------
        flet.Control
            组图页的根控件。
        """
        left = ft.Column(
            width=380, scroll=ft.ScrollMode.AUTO, spacing=10,
            controls=[
                ft.Row([
                    ft.FilledButton(content="添加图片", icon=ft.Icons.ADD_PHOTO_ALTERNATE,
                                    on_click=self._on_add_panel),
                    ft.TextButton(content="清空", icon=ft.Icons.CLEAR_ALL,
                                  on_click=self._on_clear_panel),
                ]),
                ft.Text("顺序：从左到右、从上到下", size=12,
                        color=ft.Colors.ON_SURFACE_VARIANT),
                ft.Container(self.panel_list, height=240, border_radius=8,
                             border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT)),
                ft.Text("版式", weight=ft.FontWeight.BOLD),
                ft.Row([self.ncols, self.width_mm, self.gap_mm], wrap=True),
                ft.Row([self.label_size, self.label_color], wrap=True),
                self.label_font,
                self.labels,
                ft.Row([self.panel_dpi]),
            ],
        )
        actions = ft.Row([
            ft.Button(content="预览", icon=ft.Icons.PREVIEW,
                      on_click=self._on_preview_panel),
            ft.FilledButton(content="保存组图…", icon=ft.Icons.SAVE,
                            on_click=self._on_save_panel),
            self.panel_busy,
        ], wrap=True)
        right = ft.Column(
            expand=True,
            controls=[actions, self.panel_info, self.panel_preview],
        )
        return ft.Container(ft.Row([left, ft.VerticalDivider(width=1), right],
                                   expand=True, vertical_alignment=ft.CrossAxisAlignment.START),
                            padding=12, expand=True)

    def _refresh_panel_list(self) -> None:
        """根据 self.panel_files 重画组图文件列表（带上移、下移、删除按钮）。"""
        n = len(self.panel_files)
        self.panel_list.controls = [
            ft.ListTile(
                dense=True,
                leading=ft.Text(f"({chr(97 + i)})" if i < 26 else str(i + 1)),
                title=ft.Text(p.name, size=13),
                trailing=ft.Row(
                    tight=True, spacing=0,
                    controls=[
                        ft.IconButton(ft.Icons.ARROW_UPWARD, icon_size=16, disabled=i == 0,
                                      on_click=lambda e, i=i: self._move_panel(i, -1)),
                        ft.IconButton(ft.Icons.ARROW_DOWNWARD, icon_size=16,
                                      disabled=i == n - 1,
                                      on_click=lambda e, i=i: self._move_panel(i, 1)),
                        ft.IconButton(ft.Icons.CLOSE, icon_size=16,
                                      on_click=lambda e, i=i: self._remove_panel(i)),
                    ],
                ),
            )
            for i, p in enumerate(self.panel_files)
        ]
        self.panel_list.update()

    def _move_panel(self, index: int, step: int) -> None:
        """
        把组图列表里的一张图上移或下移。

        Parameters
        ----------
        index : int
            图在列表里的序号。
        step : int
            -1 上移，1 下移。
        """
        j = index + step
        if 0 <= j < len(self.panel_files):
            self.panel_files[index], self.panel_files[j] = (
                self.panel_files[j], self.panel_files[index])
            self._refresh_panel_list()

    def _remove_panel(self, index: int) -> None:
        """
        从组图列表里移除一张图。

        Parameters
        ----------
        index : int
            图在列表里的序号。
        """
        del self.panel_files[index]
        self._refresh_panel_list()

    async def _on_add_panel(self, e: ft.Event) -> None:
        """
        “添加图片”按钮：选择图片加入组图列表。

        Parameters
        ----------
        e : flet.Event
            点击事件。
        """
        files = await self.picker.pick_files(
            dialog_title="选择要拼图的图片", allow_multiple=True,
            allowed_extensions=services.SUPPORTED_IMAGE_EXTENSIONS,
        )
        new = [Path(f.path) for f in files or [] if f.path]
        self.panel_files.extend(p for p in new if p not in self.panel_files)
        self._refresh_panel_list()

    async def _on_clear_panel(self, e: ft.Event) -> None:
        """
        “清空”按钮：清空组图列表。

        Parameters
        ----------
        e : flet.Event
            点击事件。
        """
        self.panel_files.clear()
        self._refresh_panel_list()
        self.panel_info.value = ""
        self.panel_preview.content = self._placeholder("添加图片后点“预览”")
        self.page.update()

    def _combine_options(self) -> dict[str, Any]:
        """
        从界面读取组图参数。

        Returns
        -------
        dict
            可直接传给 combine_images() 的参数
            （ncols、width_mm、gap_mm、labels、label_size、label_color、
            label_font、dpi）。

        Raises
        ------
        ValueError
            输入不是数字，或编号数量不足时。
        """
        ncols = int(_parse_float(self.ncols, "每行几张"))
        if ncols < 1:
            raise ValueError("“每行几张”至少为 1")
        return dict(
            ncols=ncols,
            width_mm=_parse_float(self.width_mm, "总宽度"),
            gap_mm=_parse_float(self.gap_mm, "间距"),
            labels=services.parse_labels(self.labels.value or "", len(self.panel_files)),
            label_size=_parse_float(self.label_size, "编号字号"),
            label_color=self.label_color.value,
            label_font=(self.label_font.value or "").strip() or None,
            dpi=int(_parse_float(self.panel_dpi, "dpi")),
        )

    def _on_label_font_change(self, e: ft.Event) -> None:
        """
        选择编号字体后更新提示。

        Parameters
        ----------
        e : flet.Event
            选择事件。
        """
        self.label_font.helper_text = font_note(self.label_font.value) or None
        self.label_font.update()

    async def _on_preview_panel(self, e: ft.Event) -> None:
        """
        “预览”按钮：生成组图预览。

        Parameters
        ----------
        e : flet.Event
            点击事件。
        """
        if not self.panel_files:
            self.notify("组图列表里还没有图片", error=True)
            return
        self.panel_busy.visible = True
        self.page.update()
        try:
            opts = self._combine_options()
            png = await self._run(services.preview_combined, list(self.panel_files), 1400,
                                  **opts)
        except Exception as exc:  # noqa: BLE001
            self.notify(f"无法预览：{exc}", error=True)
        else:
            self.panel_info.value = (f"{len(self.panel_files)} 张图，每行 {opts['ncols']} 张，"
                                     f"总宽 {opts['width_mm']:g} mm")
            self.panel_preview.content = ft.Image(src=png, fit=ft.BoxFit.CONTAIN,
                                                  gapless_playback=True)
        finally:
            self.panel_busy.visible = False
            self.page.update()

    async def _on_save_panel(self, e: ft.Event) -> None:
        """
        “保存组图…”按钮：选择保存位置并保存。

        Parameters
        ----------
        e : flet.Event
            点击事件。
        """
        if not self.panel_files:
            self.notify("组图列表里还没有图片", error=True)
            return
        try:
            opts = self._combine_options()
        except ValueError as exc:
            self.notify(str(exc), error=True)
            return
        path = await self.picker.save_file(
            dialog_title="保存组图", file_name="combined.tif",
            allowed_extensions=["tif", "tiff", "png", "pdf", "jpg"],
        )
        if not path:
            return
        out = Path(path)
        if not out.suffix:
            out = out.with_suffix(".tif")
        self.panel_busy.visible = True
        self.page.update()
        try:
            await self._run(services.save_combined, list(self.panel_files), out, **opts)
        except Exception as exc:  # noqa: BLE001
            self.notify(f"保存失败：{exc}", error=True)
        else:
            self.notify(f"已保存：{out}")
        finally:
            self.panel_busy.visible = False
            self.page.update()

    # ==================================================================
    # 整体
    # ==================================================================
    def view(self) -> ft.Control:
        """
        组装整个窗口：两个标签页。

        Returns
        -------
        flet.Control
            窗口的根控件。
        """
        return ft.Tabs(
            length=2, expand=True,
            content=ft.Column(
                expand=True,
                controls=[
                    ft.TabBar(tabs=[
                        ft.Tab(label="SEM 标尺", icon=ft.Icons.STRAIGHTEN),
                        ft.Tab(label="组图", icon=ft.Icons.GRID_VIEW),
                    ]),
                    ft.TabBarView(expand=True,
                                  controls=[self.scalebar_view(), self.combine_view()]),
                ],
            ),
        )


def main(page: ft.Page) -> None:
    """
    Flet 入口：设置窗口并显示界面。

    Parameters
    ----------
    page : flet.Page
        Flet 页面对象。
    """
    page.title = f"{APP_TITLE}  v{__version__}"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.window.width = 1280
    page.window.height = 820
    page.window.min_width = 900
    page.window.min_height = 600
    app = SemFigureApp(page)
    page.data = app                       # 保持引用，避免 FilePicker 被回收
    page.add(app.view())


def run() -> None:
    """启动桌面程序（命令行入口 pyscience-sem 调用的就是它）。"""
    ft.run(main)


if __name__ == "__main__":
    run()
