# SPDX-License-Identifier: GPL-3.0-or-later
"""
pyscience.fonts —— 绘图字体的查找与回退

科研作图常要求 Times New Roman。它是微软的字体，不能随本项目（GPL-3.0）分发，
所以这里只使用电脑上已经安装的字体：

- Windows、macOS 一般自带 Times New Roman，直接使用；
- 没有安装时（例如部分 Linux），按 SERIF_FALLBACKS 依次寻找字形相近的衬线字体，
  其中 Liberation Serif、TeX Gyre Termes 与 Times New Roman 字宽一致，
  最后退回 matplotlib 自带的 DejaVu Serif，并发出 FontFallbackWarning 提醒。

也可以直接传入 .ttf / .otf / .ttc 字体文件的路径，使用任何未安装的字体。

用法：
    from pyscience.fonts import resolve_font
    family = resolve_font("Times New Roman")   # 实际使用的字体名
"""

from __future__ import annotations

import warnings
from functools import cache
from pathlib import Path

from matplotlib import font_manager

__all__ = [
    "DEFAULT_FONT",
    "FontFallbackWarning",
    "CJK_FALLBACKS",
    "SERIF_FALLBACKS",
    "available_fonts",
    "font_family_with_cjk",
    "font_exists",
    "resolve_font",
]

#: 图形界面默认使用的字体。
DEFAULT_FONT = "Times New Roman"

#: 找不到 Times New Roman 时依次尝试的衬线字体（前几个与它字宽一致）。
SERIF_FALLBACKS = (
    "Times New Roman",
    "Times",
    "Liberation Serif",
    "TeX Gyre Termes",
    "Nimbus Roman",
    "FreeSerif",
    "DejaVu Serif",
)

#: 文字里有中文时，按顺序补上的中文字体（只用电脑上已安装的）。
#: Times New Roman 没有中文字形，宋体类与它搭配最常见，所以排在前面。
CJK_FALLBACKS = (
    "SimSun",
    "Songti SC",
    "STSong",
    "Noto Serif CJK SC",
    "Source Han Serif SC",
    "Microsoft YaHei",
    "SimHei",
    "PingFang SC",
    "Hiragino Sans GB",
    "Noto Sans CJK SC",
    "Source Han Sans SC",
    "WenQuanYi Micro Hei",
)

_FONT_FILE_SUFFIXES = {".ttf", ".otf", ".ttc"}


class FontFallbackWarning(UserWarning):
    """请求的字体不存在、改用了其他字体时发出的警告。"""


def available_fonts() -> list[str]:
    """
    列出 matplotlib 能找到的全部字体名称（已去重、按字母排序）。

    Returns
    -------
    list of str
        字体族名称，例如 "Arial"、"Times New Roman"。
    """
    names = {f.name for f in font_manager.fontManager.ttflist}
    return sorted(names, key=str.casefold)


@cache
def _installed_lookup() -> dict[str, str]:
    """返回 {小写字体名: 正式字体名}，用于不区分大小写地匹配。"""
    return {name.casefold(): name for name in available_fonts()}


def font_exists(name: str) -> bool:
    """
    判断某个字体是否已安装（不区分大小写）。

    Parameters
    ----------
    name : str
        字体族名称，例如 "Times New Roman"。

    Returns
    -------
    bool
        已安装返回 True。
    """
    return name.casefold() in _installed_lookup()


def _register_font_file(path: Path) -> str:
    """注册一个字体文件并返回它的字体族名称。"""
    if not path.is_file():
        raise FileNotFoundError(f"找不到字体文件：{path}")
    font_manager.fontManager.addfont(str(path))
    _installed_lookup.cache_clear()
    return font_manager.FontProperties(fname=str(path)).get_name()


def resolve_font(font: str | Path | None, *, warn: bool = True) -> str | None:
    """
    把用户指定的字体换成实际可用的字体名。

    Parameters
    ----------
    font : str or pathlib.Path or None
        字体族名称（如 "Times New Roman"、"Arial"），或 .ttf/.otf/.ttc
        字体文件路径；None 或空字符串表示使用 matplotlib 默认字体
        （DejaVu Sans）。
    warn : bool, optional
        改用其他字体时是否发出 FontFallbackWarning，默认 True。

    Returns
    -------
    str or None
        实际使用的字体族名称；font 为 None 或空字符串时返回 None。

    Raises
    ------
    FileNotFoundError
        font 是字体文件路径但文件不存在。

    Notes
    -----
    找不到指定的字体时：如果请求的是 Times / Times New Roman 或其他衬线字体
    名单里的字体，按 SERIF_FALLBACKS 回退；其他字体回退到 matplotlib
    默认字体（DejaVu Sans）。
    """
    if font is None:
        return None
    if isinstance(font, Path) or (
        isinstance(font, str) and Path(font).suffix.lower() in _FONT_FILE_SUFFIXES
    ):
        return _register_font_file(Path(font))

    name = str(font).strip()
    if not name:
        return None
    lookup = _installed_lookup()
    if name.casefold() in lookup:
        return lookup[name.casefold()]

    if name.casefold() in {f.casefold() for f in SERIF_FALLBACKS}:
        candidates = [f for f in SERIF_FALLBACKS if f.casefold() in lookup]
        used = lookup[candidates[0].casefold()] if candidates else "DejaVu Serif"
    else:
        used = "DejaVu Sans"
    if warn:
        warnings.warn(
            f"没有找到字体 {name!r}，改用 {used!r}。",
            FontFallbackWarning,
            stacklevel=2,
        )
    return used


def font_family_with_cjk(font: str | Path | None) -> list[str]:
    """
    字体列表：先用指定字体，缺字（如中文）时自动换用已安装的中文字体。

    matplotlib（3.6 及以上）会对列表里的字体逐个字符回退，所以西文和数字仍用
    指定的字体（如 Times New Roman），中文用宋体等。

    Parameters
    ----------
    font : str or pathlib.Path or None
        字体名或字体文件路径，含义同 resolve_font()；None 表示 matplotlib 默认字体。

    Returns
    -------
    list of str
        可直接传给 matplotlib 的 fontfamily 参数的字体名列表。
    """
    from matplotlib import rcParams

    family = resolve_font(font)
    first = [family] if family is not None else list(rcParams["font.family"])
    cjk = [name for name in CJK_FALLBACKS if font_exists(name)]
    return first + [name for name in cjk if name not in first]
