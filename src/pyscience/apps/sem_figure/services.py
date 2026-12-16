# SPDX-License-Identifier: GPL-3.0-or-later
"""
SEM 标尺与组图程序的计算层。

这里只放和界面无关的函数（读图、生成预览、导出），
都可以脱离 Flet 单独调用和测试；界面代码见 app.py。
"""

from __future__ import annotations

import io
from dataclasses import replace
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")  # 无界面后端：在打包的 exe 和子线程里都安全

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import tifffile as tf  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from PIL import Image  # noqa: E402

from pyscience.sem import SEMImage, combine_images  # noqa: E402

__all__ = [
    "SUPPORTED_SEM_EXTENSIONS",
    "SUPPORTED_IMAGE_EXTENSIONS",
    "load_sem",
    "figure_to_png",
    "preview_scalebar",
    "export_scalebar",
    "preview_combined",
    "save_combined",
    "parse_labels",
]

SUPPORTED_SEM_EXTENSIONS = ["tif", "tiff"]
"""SEM 原始图的扩展名（带元数据的 TIFF）。"""

SUPPORTED_IMAGE_EXTENSIONS = ["png", "tif", "tiff", "jpg", "jpeg", "bmp"]
"""组图可以使用的图片扩展名。"""


def _read_gray(path: Path) -> np.ndarray:
    """
    把任意图片读成二维灰度数组（用于没有 SEM 元数据的文件）。

    Parameters
    ----------
    path : pathlib.Path
        图片路径。

    Returns
    -------
    numpy.ndarray
        二维灰度数组；RGB 图按 SEMImage.from_tiff 的规则取三通道平均值。
    """
    if path.suffix.lower() in {".tif", ".tiff"}:
        img = tf.imread(path)
        if img.ndim == 3 and img.shape[0] in (3, 4) and img.shape[-1] not in (3, 4):
            img = np.moveaxis(img, 0, -1)          # (C, H, W) → (H, W, C)
    else:
        with Image.open(path) as im:
            img = np.asarray(im.convert("RGB") if im.mode not in ("L", "I;16") else im)
    if img.ndim == 3:
        img = img[..., :3].mean(axis=2).astype(np.uint8)
    return img


def load_sem(path: str | Path, pixel_size: float | None = None,
             unit: str = "nm", crop: bool = True,
             **crop_kwargs: Any) -> SEMImage:
    """
    读取一张 SEM 图：优先用 TIFF 元数据，读不到时用手动给出的像素尺寸。

    Parameters
    ----------
    path : str or pathlib.Path
        图片路径。
    pixel_size : float or None, optional
        手动像素尺寸（每像素长度）。None 表示只用元数据，
        读不到时报错；给出数值时，只在元数据读取失败时才使用。
    unit : str, optional
        pixel_size 的单位，默认 "nm"。
    crop : bool, optional
        是否自动裁掉底部信息栏，默认 True。
    **crop_kwargs
        传给 SEMImage.crop_databar() 的参数，如 bright、margin。

    Returns
    -------
    SEMImage
        读取（并按需裁剪）后的对象，source 为文件路径。

    Raises
    ------
    ValueError
        读不到像素尺寸且没有给出 pixel_size 时。
    """
    path = Path(path)
    try:
        return SEMImage.from_tiff(path, crop=crop, **crop_kwargs)
    except (ValueError, tf.TiffFileError):
        if pixel_size is None:
            raise
    sem = replace(SEMImage.from_array(_read_gray(path), pixel_size, unit),
                  source=str(path))
    return sem.crop_databar(**crop_kwargs) if crop else sem


def figure_to_png(fig: Figure, dpi: float) -> bytes:
    """
    把 Figure 存成 PNG 字节串并关闭它。

    Parameters
    ----------
    fig : matplotlib.figure.Figure
        要导出的图。
    dpi : float
        导出分辨率。

    Returns
    -------
    bytes
        PNG 文件内容。
    """
    buf = io.BytesIO()
    try:
        fig.savefig(buf, format="png", dpi=dpi)
    finally:
        plt.close(fig)
    return buf.getvalue()


def preview_scalebar(sem: SEMImage, max_px: int = 1200,
                     length: float | None = 5, units: str = "um",
                     dpi: int = 300, **plot_kwargs: Any) -> bytes:
    """
    生成加了标尺的预览图（缩小到最长边不超过 max_px）。

    缩小是整张画布一起缩放，标尺和文字的相对大小与 1:1 导出完全一致。

    Parameters
    ----------
    sem : SEMImage
        要预览的图。
    max_px : int, optional
        预览图最长边的像素数上限，默认 1200。
    length : float or None, optional
        标尺长度；None 表示自动选择，默认 5。
    units : str, optional
        标尺长度的单位，默认 "um"。
    dpi : int, optional
        与 SEMImage.plot() 相同的 dpi，默认 300。
    **plot_kwargs
        传给 SEMImage.plot() 的其他参数，如 stretch、fontsize、color、box。

    Returns
    -------
    bytes
        PNG 文件内容。
    """
    fig = sem.plot(length, units, dpi=dpi, **plot_kwargs)
    scale = min(1.0, max_px / max(sem.shape))
    return figure_to_png(fig, dpi * scale)


def export_scalebar(sem: SEMImage, out_dir: str | Path, fmt: str = "png",
                    suffix: str = "_scalebar", length: float | None = 5,
                    units: str = "um", **plot_kwargs: Any) -> Path:
    """
    以 1:1 像素导出加了标尺的图，文件名为 原文件名 + suffix + 扩展名。

    Parameters
    ----------
    sem : SEMImage
        要导出的图。
    out_dir : str or pathlib.Path
        输出文件夹，不存在时会自动创建。
    fmt : str, optional
        输出格式（扩展名，不带点），如 "png"、"tif"，默认 "png"。
    suffix : str, optional
        加在原文件名后的后缀，默认 "_scalebar"。
    length : float or None, optional
        标尺长度；None 表示自动选择，默认 5。
    units : str, optional
        标尺长度的单位，默认 "um"。
    **plot_kwargs
        传给 SEMImage.save() 的其他参数，如 stretch、fontsize、color、box。

    Returns
    -------
    pathlib.Path
        输出文件路径。
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(sem.source).stem if sem.source else "sem"
    out = out_dir / f"{stem}{suffix}.{fmt.lstrip('.')}"
    return sem.save(out, length, units, **plot_kwargs)


def preview_combined(image_paths: list[str | Path], max_px: int = 1400,
                     **combine_kwargs: Any) -> bytes:
    """
    生成组图预览（缩小到宽度不超过 max_px，不写文件）。

    Parameters
    ----------
    image_paths : list of str or pathlib.Path
        图片路径，按从左到右、从上到下的顺序排列。
    max_px : int, optional
        预览图宽度的像素数上限，默认 1400。
    **combine_kwargs
        传给 combine_images() 的参数，如 ncols、width_mm、gap_mm、labels；
        其中 save_path 和 dpi 会被忽略。

    Returns
    -------
    bytes
        PNG 文件内容。
    """
    combine_kwargs.pop("save_path", None)
    combine_kwargs.pop("dpi", None)
    fig = combine_images(image_paths, save_path=None, **combine_kwargs)
    width_in = fig.get_figwidth()
    return figure_to_png(fig, max_px / width_in)


def save_combined(image_paths: list[str | Path], save_path: str | Path,
                  **combine_kwargs: Any) -> Path:
    """
    生成组图并保存到文件。

    Parameters
    ----------
    image_paths : list of str or pathlib.Path
        图片路径，按从左到右、从上到下的顺序排列。
    save_path : str or pathlib.Path
        保存路径，格式由扩展名决定。
    **combine_kwargs
        传给 combine_images() 的其他参数，如 ncols、width_mm、dpi。

    Returns
    -------
    pathlib.Path
        保存的文件路径。
    """
    fig = combine_images(image_paths, save_path=save_path, **combine_kwargs)
    plt.close(fig)
    return Path(save_path)


def parse_labels(text: str, n: int) -> list[str] | None:
    """
    把界面里输入的编号文字解析成列表。

    Parameters
    ----------
    text : str
        用英文或中文逗号分隔的编号，如 "(a), (b), (c)"；空字符串表示自动编号。
    n : int
        图片数量；编号数量不足时报错。

    Returns
    -------
    list of str or None
        编号列表；text 为空时返回 None（交给 combine_images 自动生成）。

    Raises
    ------
    ValueError
        编号数量少于图片数量时。
    """
    text = text.strip()
    if not text:
        return None
    labels = [s.strip() for s in text.replace("，", ",").split(",")]
    if len(labels) < n:
        raise ValueError(f"编号只有 {len(labels)} 个，但有 {n} 张图")
    return labels
