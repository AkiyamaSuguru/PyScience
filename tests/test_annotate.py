# SPDX-License-Identifier: GPL-3.0-or-later
"""pyscience.sem.annotate 的测试。"""

from __future__ import annotations

import math

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402
from matplotlib import patches  # noqa: E402

from conftest import make_sem_array  # noqa: E402
from pyscience.sem import (  # noqa: E402
    Arrow,
    Circle,
    Measure,
    Rectangle,
    SEMImage,
    Text,
    draw_annotations,
)
from pyscience.sem.annotate import format_length  # noqa: E402


@pytest.mark.parametrize(
    ("value", "unit", "expected"),
    [(26.0, "um", "26.0 µm"), (100, "um", "100 µm"), (1234.4, "nm", "1234 nm"),
     (0.5, "mm", "0.500 mm")],
)
def test_format_length(value, unit, expected):
    assert format_length(value, unit) == expected


def test_measure_length_and_label():
    m = Measure((0, 0), (300, 400), unit="nm")
    assert m.length_px == 500
    assert math.isclose(m.length(10e-9), 5000)
    assert m.label(10e-9) == "5000 nm"
    assert Measure((0, 0), (1, 0), text="厚度").label(1e-6) == "厚度"
    assert Measure((0, 0), (10, 0)).label(None) == "10.0 px"


def test_draw_all_kinds():
    fig, ax = plt.subplots()
    ax.imshow(make_sem_array()[:200, :200])
    anns = [
        Arrow((10, 10), (50, 50), "裂纹"),
        Text((100, 20), "SiC"),
        Circle((120, 120), 30, "颗粒", color="red"),
        Rectangle((5, 150), (60, 190), "区域 A"),
        Measure((20, 100), (180, 100), unit="um"),
    ]
    draw_annotations(ax, anns, pixel_size=50e-9)
    assert any(isinstance(p, patches.Circle) for p in ax.patches)
    assert any(isinstance(p, patches.Rectangle) for p in ax.patches)
    texts = [t.get_text() for t in ax.texts]
    assert "SiC" in texts and "8.00 µm" in texts and "裂纹" in texts
    fig.canvas.draw()
    plt.close(fig)


def test_draw_annotations_rejects_other_objects():
    fig, ax = plt.subplots()
    with pytest.raises(TypeError):
        draw_annotations(ax, [("arrow", 1, 2)])
    draw_annotations(ax, None)
    plt.close(fig)


def test_semimage_measure_and_save_with_annotations(tmp_path):
    sem = SEMImage.from_array(make_sem_array(), pixel_size=50, unit="nm")
    assert math.isclose(sem.measure((0, 0), (100, 0)), 5.0)
    assert math.isclose(sem.measure((0, 0), (0, 100), unit="nm"), 5000)
    out = sem.save(tmp_path / "ann.png", length=5,
                   annotations=[Measure((10, 10), (110, 10)), Arrow((5, 5), (40, 40))])
    assert out.exists() and out.stat().st_size > 0


def test_scale_loc_default_top():
    sem = SEMImage.from_array(make_sem_array(), pixel_size=50, unit="nm")
    fig, ax = plt.subplots()
    bar = sem.add_scalebar(ax, 5)
    assert bar.scale_loc == "top"
    bar = sem.add_scalebar(ax, 5, scale_loc="bottom")
    assert bar.scale_loc == "bottom"
    plt.close(fig)


def test_style_options_draw():
    fig, ax = plt.subplots()
    ax.imshow(make_sem_array()[:200, :200])
    anns = [
        Arrow((10, 10), (50, 50), "a", linestyle="dashed", head_scale=2, text_box=True),
        Circle((120, 120), 30, linestyle="dotted"),
        Rectangle((5, 150), (60, 190), "b", linestyle="--", text_box=True),
        Measure((20, 100), (180, 100), linestyle="dashed", text_box=True),
    ]
    draw_annotations(ax, anns, pixel_size=50e-9)
    circle = next(p for p in ax.patches if isinstance(p, patches.Circle))
    assert circle.get_linestyle() in (":", "dotted")
    boxed = [t for t in ax.texts if t.get_bbox_patch() is not None]
    assert len(boxed) == 3
    fig.canvas.draw()
    plt.close(fig)


def test_dashed_arrow_has_solid_head():
    import matplotlib.pyplot as plt
    import numpy as np

    from pyscience.sem import annotate

    fig, ax = plt.subplots()
    ax.imshow(np.zeros((100, 200)))
    annotate.Arrow((10, 10), (150, 80), linestyle="dashed", linewidth=4).draw(ax)
    arrows = [t.arrow_patch for t in ax.texts if t.arrow_patch is not None]
    assert len(arrows) == 2                       # 虚线箭杆 + 实线箭头
    assert arrows[0].get_linestyle() != "-" and arrows[1].get_linestyle() in ("-", "solid")
    plt.close(fig)
