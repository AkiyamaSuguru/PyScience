# SPDX-License-Identifier: GPL-3.0-or-later
"""测试共用的合成 SEM 图像（不需要真实的电镜文件）。"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
import tifffile as tf

H, W = 240, 320          # 合成图尺寸（含信息栏）
BAR_ROWS = 40            # 底部信息栏高度
PIXEL_NM = 52.09         # 合成像素尺寸，nm/px


def make_sem_array(h: int = H, w: int = W, bar_rows: int = BAR_ROWS) -> np.ndarray:
    """
    生成一张带白色信息栏的合成 SEM 灰度图。

    Parameters
    ----------
    h : int, optional
        总高度（含信息栏），单位 px。
    w : int, optional
        宽度，单位 px。
    bar_rows : int, optional
        底部信息栏高度，单位 px。

    Returns
    -------
    numpy.ndarray
        uint8 二维数组；上半部分是 40–160 的随机灰度，底部 bar_rows 行为 255。
    """
    rng = np.random.default_rng(0)
    img = rng.integers(40, 160, size=(h, w), dtype=np.uint8)
    img[h - bar_rows:] = 255
    return img


def write_zeiss_tiff(path: Path, pixel_nm: float = PIXEL_NM) -> Path:
    """
    写一个带 Zeiss CZ_SEM 标签（34118）的合成 TIFF。

    Parameters
    ----------
    path : pathlib.Path
        输出路径。
    pixel_nm : float, optional
        写入的像素尺寸，单位 nm。

    Returns
    -------
    pathlib.Path
        输出路径。
    """
    text = f"\r\nAP_IMAGE_PIXEL_SIZE\r\nImage Pixel Size = {pixel_nm} nm\r\n"
    tf.imwrite(path, make_sem_array(), extratags=[(34118, "s", 0, text, True)])
    return path


def write_fei_tiff(path: Path, pixel_m: float = PIXEL_NM * 1e-9) -> Path:
    """
    写一个带 FEI/Thermo 元数据标签（34682）的合成 TIFF。

    Parameters
    ----------
    path : pathlib.Path
        输出路径。
    pixel_m : float, optional
        写入的像素尺寸，单位 m。

    Returns
    -------
    pathlib.Path
        输出路径。
    """
    text = f"[User]\r\nUser=test\r\n[Scan]\r\nPixelWidth={pixel_m}\r\nPixelHeight={pixel_m}\r\n"
    tf.imwrite(path, make_sem_array(), extratags=[(34682, "s", 0, text, True)])
    return path


@pytest.fixture
def zeiss_tiff(tmp_path: Path) -> Path:
    """一张合成的 Zeiss SEM TIFF。"""
    return write_zeiss_tiff(tmp_path / "zeiss.tif")


@pytest.fixture
def fei_tiff(tmp_path: Path) -> Path:
    """一张合成的 FEI SEM TIFF。"""
    return write_fei_tiff(tmp_path / "fei.tif")


@pytest.fixture
def plain_tiff(tmp_path: Path) -> Path:
    """一张没有 SEM 元数据的普通 TIFF。"""
    path = tmp_path / "plain.tif"
    tf.imwrite(path, make_sem_array())
    return path
