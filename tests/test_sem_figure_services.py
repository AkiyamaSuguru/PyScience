# SPDX-License-Identifier: GPL-3.0-or-later
"""SEM 标尺与组图程序计算层（不需要 Flet）的测试。"""

from __future__ import annotations

import io
import math

import pytest
from PIL import Image

from conftest import PIXEL_NM
from pyscience.apps.sem_figure import services


def _png_size(data: bytes) -> tuple[int, int]:
    with Image.open(io.BytesIO(data)) as im:
        assert im.format == "PNG"
        return im.size


def test_load_sem_with_metadata(zeiss_tiff):
    sem = services.load_sem(zeiss_tiff)
    assert math.isclose(sem.pixel_size, PIXEL_NM * 1e-9)


def test_load_sem_plain_tiff_needs_pixel_size(plain_tiff):
    with pytest.raises(ValueError):
        services.load_sem(plain_tiff)
    sem = services.load_sem(plain_tiff, pixel_size=10, unit="nm")
    assert math.isclose(sem.pixel_size, 1e-8)
    assert sem.source == str(plain_tiff)
    assert sem.shape[0] < 240                  # 信息栏已裁掉


def test_load_sem_from_png(tmp_path):
    p = tmp_path / "x.png"
    Image.new("RGB", (64, 48), (100, 100, 100)).save(p)
    sem = services.load_sem(p, pixel_size=1, unit="um", crop=False)
    assert sem.shape == (48, 64)


def test_metadata_wins_over_manual_pixel_size(fei_tiff):
    sem = services.load_sem(fei_tiff, pixel_size=999, unit="nm")
    assert math.isclose(sem.pixel_size, PIXEL_NM * 1e-9)


def test_preview_scalebar_is_downscaled(zeiss_tiff):
    sem = services.load_sem(zeiss_tiff)
    w, h = _png_size(services.preview_scalebar(sem, max_px=160, length=2))
    assert max(w, h) <= 161
    assert w / h == pytest.approx(sem.shape[1] / sem.shape[0], rel=0.02)


def test_export_scalebar(zeiss_tiff, tmp_path):
    sem = services.load_sem(zeiss_tiff)
    out = services.export_scalebar(sem, tmp_path / "out", fmt="tif", length=2)
    assert out.name == "zeiss_scalebar.tif"
    with Image.open(out) as im:
        assert im.size == (sem.shape[1], sem.shape[0])


def test_preview_and_save_combined(zeiss_tiff, fei_tiff, tmp_path):
    a = services.export_scalebar(services.load_sem(zeiss_tiff), tmp_path, length=2)
    b = services.export_scalebar(services.load_sem(fei_tiff), tmp_path, length=2)
    w, _ = _png_size(services.preview_combined([a, b], max_px=500, ncols=2,
                                               save_path="ignored.tif", dpi=600))
    # matplotlib 版本不同，bbox 取整可能差 1 像素
    assert w == pytest.approx(500, abs=2)
    out = services.save_combined([a, b], tmp_path / "fig.png", ncols=1, dpi=100)
    assert out.exists()
    assert not (tmp_path / "ignored.tif").exists()


def test_parse_labels():
    assert services.parse_labels("  ", 3) is None
    assert services.parse_labels("(a), (b)，(c)", 3) == ["(a)", "(b)", "(c)"]
    with pytest.raises(ValueError):
        services.parse_labels("a, b", 3)
