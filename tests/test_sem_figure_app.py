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
                        color="white", location="lower right", box=False,
                        stretch=False)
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
