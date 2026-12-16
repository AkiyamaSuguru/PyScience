# SPDX-License-Identifier: GPL-3.0-or-later
"""pyscience.sem.combine 的测试。"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402
from PIL import Image  # noqa: E402

from pyscience.sem import combine_images  # noqa: E402


@pytest.fixture
def images(tmp_path):
    """三张宽高比不同的测试图。"""
    paths = []
    for i, size in enumerate([(400, 300), (300, 300), (200, 400)]):
        p = tmp_path / f"img{i}.png"
        Image.new("RGB", size, (40 * i, 80, 120)).save(p)
        paths.append(p)
    return paths


def test_combine_saves_with_expected_width(images, tmp_path):
    out = tmp_path / "combined.png"
    fig = combine_images(images, ncols=2, width_mm=100, dpi=254, save_path=out)
    with Image.open(out) as im:
        assert im.size[0] == 1000          # 100 mm × 254 dpi / 25.4
    plt.close(fig)


def test_combine_auto_labels(images):
    fig = combine_images(images, ncols=2, save_path=None)
    texts = [t.get_text() for ax in fig.axes for t in ax.texts]
    assert texts == ["(a)", "(b)", "(c)"]
    plt.close(fig)


def test_combine_rows_fill_width(images):
    fig = combine_images(images, ncols=2, width_mm=180, gap_mm=2, save_path=None)
    first_row = fig.axes[:2]
    right_edge = max(ax.get_position().x1 for ax in first_row)
    assert right_edge == pytest.approx(1.0)
    plt.close(fig)


def test_combine_custom_labels_and_no_save(images, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    fig = combine_images(images, labels=["A", "B", "C"], save_path=None)
    assert [t.get_text() for ax in fig.axes for t in ax.texts] == ["A", "B", "C"]
    assert not (tmp_path / "combined.tif").exists()
    plt.close(fig)
