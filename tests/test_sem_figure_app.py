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
                        color="white", location="lower right", scale_loc="top",
                        box=False, stretch=False)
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
    ui.text_loc.value = "bottom"
    assert ui._bar_options()["scale_loc"] == "bottom"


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
    assert ann.color == "yellow" and ann.linewidth == 2.0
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
    ui.ann_width.value = "x"
    with pytest.raises(ValueError):
        ui.make_annotation("arrow", (0, 0), (1, 1))


def test_annotations_for_current_image():
    ui = _ui_with_image()
    assert ui._annotations_for(ui.current_path) is None
    ui.annotations[ui.current_path] = [ui.make_annotation("arrow", (0, 0), (5, 5))]
    assert len(ui._annotations_for(ui.current_path)) == 1
    assert ui._annotations_for(None) is None
