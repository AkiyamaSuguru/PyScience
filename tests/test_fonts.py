# SPDX-License-Identifier: GPL-3.0-or-later
"""pyscience.fonts 以及标尺/组图字体参数的测试。"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pytest  # noqa: E402
from matplotlib.font_manager import FontProperties  # noqa: E402
from matplotlib_scalebar.scalebar import ScaleBar  # noqa: E402
from PIL import Image  # noqa: E402

from pyscience import fonts  # noqa: E402
from pyscience.sem import SEMImage, combine_images  # noqa: E402

DEJAVU_TTF = Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSans.ttf"


def test_none_and_empty_mean_default():
    assert fonts.resolve_font(None) is None
    assert fonts.resolve_font("   ") is None


def test_installed_font_is_case_insensitive():
    assert fonts.font_exists("dejavu sans")
    assert fonts.resolve_font("dejavu serif") == "DejaVu Serif"
    assert "DejaVu Sans" in fonts.available_fonts()


def test_times_new_roman_uses_installed_or_serif_fallback():
    if fonts.font_exists("Times New Roman"):
        assert fonts.resolve_font("Times New Roman") == "Times New Roman"
        return
    with pytest.warns(fonts.FontFallbackWarning):
        used = fonts.resolve_font("Times New Roman")
    lookup = {f.casefold() for f in fonts.available_fonts()}
    assert used.casefold() in lookup
    assert used in fonts.SERIF_FALLBACKS


def test_unknown_font_falls_back_to_default_sans():
    with pytest.warns(fonts.FontFallbackWarning):
        assert fonts.resolve_font("No Such Font 12345") == "DejaVu Sans"
    assert fonts.resolve_font("No Such Font 12345", warn=False) == "DejaVu Sans"


def test_font_file_path(tmp_path):
    assert fonts.resolve_font(DEJAVU_TTF) == "DejaVu Sans"
    assert fonts.resolve_font(str(DEJAVU_TTF)) == "DejaVu Sans"
    with pytest.raises(FileNotFoundError):
        fonts.resolve_font(tmp_path / "missing.ttf")


def test_scalebar_font():
    sem = SEMImage.from_array(np.zeros((600, 800)), pixel_size=50, unit="nm")
    fig = sem.plot(length=5, units="um", font="DejaVu Serif")
    bar = next(a for a in fig.axes[0].artists if isinstance(a, ScaleBar))
    assert bar.font_properties.get_family() == ["DejaVu Serif"]
    fig.canvas.draw()                      # 真的能用这个字体画出来
    plt.close(fig)

    fig = sem.plot(length=5, units="um")   # 不指定时和原来一样
    bar = next(a for a in fig.axes[0].artists if isinstance(a, ScaleBar))
    assert bar.font_properties.get_family() == FontProperties().get_family()
    plt.close(fig)


def test_combine_label_font(tmp_path):
    paths = []
    for i in range(2):
        p = tmp_path / f"{i}.png"
        Image.new("RGB", (100, 80), (90, 90, 90)).save(p)
        paths.append(p)
    fig = combine_images(paths, save_path=None, label_font="DejaVu Serif")
    texts = [t for ax in fig.axes for t in ax.texts]
    assert [t.get_text() for t in texts] == ["(a)", "(b)"]
    assert all(t.get_fontfamily() == ["DejaVu Serif"] for t in texts)
    assert all(t.get_fontweight() == "bold" for t in texts)
    fig.canvas.draw()
    plt.close(fig)


def test_font_family_with_cjk_keeps_requested_font_first():
    from pyscience.fonts import CJK_FALLBACKS, font_family_with_cjk

    fam = font_family_with_cjk("DejaVu Sans")
    assert fam[0] == "DejaVu Sans"
    assert all(name in CJK_FALLBACKS for name in fam[1:])
    assert font_family_with_cjk(None)[0]
