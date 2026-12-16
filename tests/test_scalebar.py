# SPDX-License-Identifier: GPL-3.0-or-later
"""pyscience.sem.scalebar 的测试。"""

from __future__ import annotations

import math

import matplotlib

matplotlib.use("Agg")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PIL import Image  # noqa: E402

from conftest import BAR_ROWS, PIXEL_NM, H, W, make_sem_array  # noqa: E402
from pyscience.sem import SEMImage, to_meter  # noqa: E402


@pytest.mark.parametrize(
    ("value", "unit", "expected"),
    [(1, "nm", 1e-9), (2, "um", 2e-6), (2, "µm", 2e-6), (2, "μm", 2e-6),
     (3, " mm ", 3e-3), (5, "pm", 5e-12), (1, "m", 1.0)],
)
def test_to_meter(value, unit, expected):
    assert math.isclose(to_meter(value, unit), expected)


def test_to_meter_bad_unit():
    with pytest.raises(ValueError):
        to_meter(1, "inch")


@pytest.mark.parametrize("fixture", ["zeiss_tiff", "fei_tiff"])
def test_from_tiff_reads_pixel_size_and_crops(fixture, request):
    sem = SEMImage.from_tiff(request.getfixturevalue(fixture))
    assert math.isclose(sem.pixel_size, PIXEL_NM * 1e-9, rel_tol=1e-9)
    # 信息栏在第 H - BAR_ROWS 行开始，再往上退 margin=3 行
    assert sem.shape == (H - BAR_ROWS - 3, W)


def test_from_tiff_without_crop(zeiss_tiff):
    sem = SEMImage.from_tiff(zeiss_tiff, crop=False)
    assert sem.shape == (H, W)


def test_from_tiff_rejects_plain_tiff(plain_tiff):
    with pytest.raises(ValueError, match="from_array"):
        SEMImage.from_tiff(plain_tiff)


def test_from_array_and_geometry():
    sem = SEMImage.from_array(np.zeros((100, 200), np.uint8), 10, "nm")
    assert math.isclose(sem.pixel_size, 1e-8)
    fov_w, fov_h = sem.field_of_view
    assert math.isclose(fov_w, 2e-6) and math.isclose(fov_h, 1e-6)
    assert math.isclose(sem.length_to_px(1, "um"), 100)
    assert "200×100 px" in repr(sem)


def test_crop_returns_new_object():
    sem = SEMImage.from_array(make_sem_array(), PIXEL_NM)
    cropped = sem.crop(top=10, bottom=50, left=5, right=105)
    assert cropped.shape == (40, 100)
    assert sem.shape == (H, W)                 # 原对象不变
    assert cropped.pixel_size == sem.pixel_size


def test_find_databar_none_found():
    img = np.full((100, 100), 50, np.uint8)
    assert SEMImage.find_databar(img) == 100


def test_display_range():
    sem = SEMImage.from_array(make_sem_array(), PIXEL_NM)
    assert sem.display_range() == (0.0, 255.0)
    lo, hi = sem.display_range(True)
    assert 0 <= lo < hi <= 255
    f = SEMImage.from_array(np.linspace(1.0, 2.0, 100).reshape(10, 10), 1)
    assert f.display_range() == (1.0, 2.0)


def test_plot_is_one_to_one(zeiss_tiff):
    sem = SEMImage.from_tiff(zeiss_tiff)
    fig = sem.plot(length=2, units="um", dpi=300)
    w_in, h_in = fig.get_size_inches()
    assert round(w_in * 300) == sem.shape[1]
    assert round(h_in * 300) == sem.shape[0]


def test_save_one_to_one(zeiss_tiff, tmp_path):
    sem = SEMImage.from_tiff(zeiss_tiff)
    out = sem.save(tmp_path / "out.png", length=2, box=True)
    with Image.open(out) as im:
        assert im.size == (sem.shape[1], sem.shape[0])


def test_add_scalebar_options():
    import matplotlib.pyplot as plt

    sem = SEMImage.from_array(make_sem_array(), PIXEL_NM)
    fig, ax = plt.subplots()
    ax.imshow(sem.data)
    bar = sem.add_scalebar(ax, None, color="yellow", location="lower left",
                           scale_loc="top")
    assert bar.fixed_value is None
    assert bar.location in ("lower left", 3)     # 3 是 matplotlib 里 lower left 的代码
    assert bar.color == "yellow"
    assert bar.scale_loc == "top"
    plt.close(fig)
