# SPDX-License-Identifier: GPL-3.0-or-later
"""Flet 界面能否正常搭起来（不打开窗口）。没装 flet 时跳过。"""

from __future__ import annotations

import pytest

ft = pytest.importorskip("flet")

from pyscience.apps.sem_figure import app as appmod  # noqa: E402


class _DummyPage:
    """只用来满足 SemFigureApp.__init__ 的假页面。"""


def test_view_builds():
    ui = appmod.SemFigureApp(_DummyPage())
    root = ui.view()
    assert isinstance(root, ft.Tabs)
    assert root.length == 2


def test_bar_options_from_defaults():
    ui = appmod.SemFigureApp(_DummyPage())
    opts = ui._bar_options()
    assert opts == dict(length=10, units="um", fontsize=14.0, font="Times New Roman",
                        color="#FFFFFF", location="lower right", scale_loc="top",
                        box=False, stretch=False, width_fraction=0.01)
    assert isinstance(opts["length"], int)
    ui.length.value = "2.5"
    assert ui._bar_options()["length"] == 2.5
    ui.length.value = ""
    assert ui._bar_options()["length"] is None
    ui.bar_font.value = "  "
    assert ui._bar_options()["font"] is None


def test_font_choices_start_with_times_new_roman():
    choices = appmod.font_choices()
    assert choices[0] == "Times New Roman"
    assert len(choices) == len({c.casefold() for c in choices})
    assert "DejaVu Sans" in choices
    assert appmod.font_note("DejaVu Sans") == ""
    assert appmod.font_note("No Such Font 12345").endswith("DejaVu Sans")


def test_combine_options_validation():
    ui = appmod.SemFigureApp(_DummyPage())
    ui.panel_files = []
    opts = ui._combine_options()
    assert opts["ncols"] == 2 and opts["dpi"] == 600 and opts["labels"] is None
    assert opts["label_font"] == "Times New Roman"
    ui.ncols.value = "0"
    with pytest.raises(ValueError):
        ui._combine_options()
    ui.ncols.value = "two"
    with pytest.raises(ValueError):
        ui._combine_options()


def test_text_position_option():
    ui = appmod.SemFigureApp(_DummyPage())
    ui.text_loc.selected = ["bottom"]
    assert ui._bar_options()["scale_loc"] == "bottom"


def test_bar_style_controls():
    ui = appmod.SemFigureApp(_DummyPage())
    ui.bar_width.value = 2.5
    ui.fontsize_slider.value = 20
    ui.bar_color_picker.value = "yellow"
    opts = ui._bar_options()
    assert opts["width_fraction"] == 0.025
    assert opts["fontsize"] == 20.0
    assert opts["color"] == "#FFFF00"


def _ui_with_image():
    from pathlib import Path

    ui = appmod.SemFigureApp(_DummyPage())
    ui.sem_files = [Path("a.tif")]
    ui.sem_index = 0
    ui._image_shape = (600, 800)
    ui._pixel_size = 50e-9
    ui._display_scale = 0.5
    return ui


def test_display_to_image_maps_and_clamps():
    ui = _ui_with_image()
    assert ui.display_to_image(100, 50) == (200, 100)
    assert ui.display_to_image(-5, 1000) == (0, 599)


@pytest.mark.parametrize("tool", ["arrow", "circle", "rectangle", "measure"])
def test_make_annotation_two_point_tools(tool):
    ui = _ui_with_image()
    ann = ui.make_annotation(tool, (10, 10), (110, 10))
    assert ann.kind == tool
    assert ann.color == "#FFEB3B" and ann.linewidth == 2.0
    assert ann.linestyle == "solid" and ann.text_box is False
    assert ann.font == "Times New Roman"
    with pytest.raises(ValueError):
        ui.make_annotation(tool, (10, 10))


def test_make_annotation_text_and_measure_label():
    ui = _ui_with_image()
    with pytest.raises(ValueError):
        ui.make_annotation("text", (5, 5))
    ui.ann_text.value = "裂纹"
    assert ui.make_annotation("text", (5, 5)).text == "裂纹"
    m = ui.make_annotation("measure", (0, 0), (100, 0))
    assert ui._describe(m) == "测量线 5.00 µm"
    ui.ann_digits.value = "2"
    assert ui._describe(ui.make_annotation("measure", (0, 0), (100, 0))) == "测量线 5.0 µm"
    with pytest.raises(ValueError):
        ui.make_annotation("spiral", (0, 0), (1, 1))


def test_annotation_style_controls():
    ui = _ui_with_image()
    ui.ann_width_slider.value = 6
    ui.ann_fontsize.value = 30
    ui.ann_head.value = 2.0
    ui.ann_color_picker.value = "#ff3b30"
    ui.ann_linestyle.selected = ["dashed"]
    ui.ann_text_box.value = True
    arrow = ui.make_annotation("arrow", (0, 0), (50, 50))
    assert (arrow.linewidth, arrow.fontsize, arrow.head_scale) == (6.0, 30.0, 2.0)
    assert arrow.color == "#FF3B30" and arrow.linestyle == "dashed" and arrow.text_box


def test_tool_steps_and_overlay():
    ui = _ui_with_image()
    assert ui.tool == "none" and ui._overlay_shapes() == []
    ui.ann_tool_buttons._value = "measure"
    ui._update_step_banner()
    assert "第 1 步" in ui.ann_hint.value and not ui.cancel_hint.visible
    ui._hover_point = (100, 0)
    first = ui._overlay_shapes()          # 还没点第一个点：只有十字光标
    ui._pending_point = (0, 0)
    ui._update_step_banner()
    assert "第 2 步" in ui.ann_hint.value and ui.cancel_hint.visible
    second = ui._overlay_shapes()         # 已点第一个点：多了虚线、端点和实时长度
    assert len(second) > len(first)
    labels = [s.value for s in second if isinstance(s, ft.canvas.Text)]
    assert "5.00 µm" in labels
    ui._cancel_pending = lambda: setattr(ui, "_pending_point", None)
    ui._on_cancel_point(None)
    assert ui._pending_point is None


def test_annotations_for_current_image():
    ui = _ui_with_image()
    assert ui._annotations_for(ui.current_path) is None
    ui.annotations[ui.current_path] = [ui.make_annotation("arrow", (0, 0), (5, 5))]
    assert len(ui._annotations_for(ui.current_path)) == 1
    assert ui._annotations_for(None) is None


def test_widget_helpers():
    from pyscience.apps.sem_figure import widgets

    assert widgets.to_hex("white") == "#FFFFFF"
    with pytest.raises(ValueError):
        widgets.to_hex("not-a-color")
    picker = widgets.ColorPicker(widgets.ANNOTATION_SWATCHES, "#FFEB3B")
    seen = []
    picker.on_change = seen.append
    picker.value = "red"
    assert picker.value == "#FF0000" and seen == ["#FF0000"]
    slider = widgets.LabeledSlider("线宽", 2, 0.5, 10, 0.5, unit=" pt")
    slider.value = 3.5
    assert slider.value == 3.5 and slider.value_text.value == "3.5 pt"
    assert not widgets.is_mounted(slider.control)


@pytest.mark.parametrize("tool", ["arrow", "text", "circle", "rectangle", "measure"])
def test_overlay_shapes_each_tool(tool):
    from pyscience.apps.sem_figure import widgets

    hover = widgets.overlay_shapes(tool, None, (50, 50), "#FFEB3B", 2, "abc", "")
    drag = widgets.overlay_shapes(tool, (10, 10), (60, 80), "#FFEB3B", 2, "abc", "1 µm")
    assert hover
    if tool != "text":
        assert len(drag) > len(hover)
    assert widgets.overlay_shapes(tool, None, None, "#FFEB3B", 2, "", "") == []


class _DialogPage:
    """记录弹出和关闭对话框的假页面。"""

    def __init__(self) -> None:
        self.dialogs: list = []
        self.popped = 0

    def show_dialog(self, dialog) -> None:
        self.dialogs.append(dialog)

    def pop_dialog(self) -> None:
        self.popped += 1


def test_disclaimer_dialog_remembers_choice(tmp_path, monkeypatch):
    monkeypatch.setenv("PYSCIENCE_CONFIG_DIR", str(tmp_path / "cfg"))
    page = _DialogPage()
    ui = appmod.SemFigureApp(page)
    dialog = ui.show_disclaimer(startup=True)
    assert page.dialogs == [dialog]
    assert dialog.modal is True
    *paragraphs, checkbox = dialog.content.content.controls
    text = " ".join(c.value for c in paragraphs)
    assert "GPL-3.0" in text and "不附带任何" in text and "自行检查" in text
    assert isinstance(checkbox, ft.Checkbox)
    (button,) = dialog.actions
    assert checkbox.value is False
    assert button.content == "我已了解，开始使用"

    checkbox.value = True
    button.on_click(None)
    assert page.popped == 1
    assert appmod.settings.disclaimer_hidden() is True

    again = ui.show_disclaimer()                    # 从“使用须知”按钮手动打开
    assert again.content.content.controls[-1].value is True
    assert again.actions[0].content == "我已了解"


def test_header_has_disclaimer_button():
    ui = appmod.SemFigureApp(_DummyPage())
    header = ui.view().content.controls[0]
    buttons = [c for c in header.content.controls if isinstance(c, ft.TextButton)]
    assert [b.content for b in buttons] == ["使用须知"]
