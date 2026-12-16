# SPDX-License-Identifier: GPL-3.0-or-later
"""
image_combiner —— 把多张图拼成带 (a)(b)(c) 编号的组图

用法：
    fig = combine_images(["a.png", "b.png", "c.png"], ncols=3,
                         save_path="combined.tif")
"""

import matplotlib.pyplot as plt
from PIL import Image

from pyscience.fonts import resolve_font

__all__ = ["combine_images"]


def combine_images(image_paths, ncols=2, width_mm=180, gap_mm=2,
                   labels=None, label_size=10, label_color="white",
                   dpi=600, save_path="combined.tif", label_font=None):
    """
    将已有图像按网格拼成一张带 (a)(b)(c) 编号的组图。

    每一行内的图像等高，并按各自宽高比分配宽度，因此图像不会变形，
    每一行也都正好占满总宽度。

    Parameters
    ----------
    image_paths : list of str or pathlib.Path
        图像路径，按从左到右、从上到下的顺序排列。
    ncols : int, optional
        每行的图像数量，默认 2。
    width_mm : float, optional
        组图总宽度，单位 mm，默认 180。
    gap_mm : float, optional
        图像之间的间距，单位 mm，默认 2。
    labels : list of str or None, optional
        各子图编号；None 时自动生成 (a)、(b)、(c)……
    label_size : float, optional
        编号字号，单位 pt，默认 10。
    label_color : str, optional
        编号颜色，默认 "white"。
    dpi : int, optional
        输出分辨率，默认 600。
    save_path : str or pathlib.Path or None, optional
        保存路径，格式由扩展名决定，默认 "combined.tif"；
        None 时只返回 Figure、不保存（例如只想预览）。
    label_font : str or pathlib.Path or None, optional
        编号字体，可以是字体名（如 "Times New Roman"）或字体文件路径；
        None 使用 matplotlib 默认字体，默认 None。找不到时按
        pyscience.fonts.resolve_font() 的规则回退并发出警告。

    Returns
    -------
    matplotlib.figure.Figure
        拼好的组图对象。
    """
    images = [Image.open(p).convert("RGB") for p in image_paths]
    if labels is None:
        labels = [f"({chr(97 + i)})" for i in range(len(images))]

    family = resolve_font(label_font)
    font_kw = {} if family is None else {"fontfamily": family}

    rows = [images[i:i + ncols] for i in range(0, len(images), ncols)]

    # 每行高度 = 该行可用宽度 / 该行宽高比之和
    heights = [
        (width_mm - gap_mm * (len(row) - 1))
        / sum(im.width / im.height for im in row)
        for row in rows
    ]
    total_h = sum(heights) + gap_mm * (len(rows) - 1)

    fig = plt.figure(figsize=(width_mm / 25.4, total_h / 25.4))
    k, top = 0, total_h
    for row, h in zip(rows, heights):
        left = 0
        for im in row:
            w = h * im.width / im.height
            ax = fig.add_axes([left / width_mm, (top - h) / total_h,
                               w / width_mm, h / total_h])
            ax.imshow(im, aspect="auto")
            ax.axis("off")
            ax.text(0.03, 0.96, labels[k], transform=ax.transAxes,
                    ha="left", va="top", fontsize=label_size,
                    fontweight="bold", color=label_color, **font_kw)
            left += w + gap_mm
            k += 1
        top -= h + gap_mm

    if save_path is not None:
        fig.savefig(save_path, dpi=dpi)
    return fig
