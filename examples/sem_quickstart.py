# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · SEM 标尺与组图 快速上手（marimo 笔记本）

运行：uv run --with marimo marimo edit examples/sem_quickstart.py
把 SEM_FILES 换成自己的 TIFF 路径即可；留空时会生成一张合成示例图。
"""

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import tempfile
    from pathlib import Path

    import marimo as mo
    import numpy as np
    import tifffile

    from pyscience.sem import SEMImage, combine_images

    return Path, SEMImage, combine_images, mo, np, tempfile, tifffile


@app.cell
def _(mo):
    mo.md("""
    # SEM 标尺与组图

    1. 读取 SEM TIFF（自动读像素尺寸、裁掉信息栏）
    2. 加标尺、1:1 导出
    3. 把几张图拼成带 (a)(b)(c) 编号的组图
    """)
    return


@app.cell
def _(Path, np, tempfile, tifffile):
    # 换成自己的文件，例如 SEM_FILES = ["D:/SEM/a.tif", "D:/SEM/b.tif"]
    SEM_FILES: list[str] = []

    def make_demo(path, pixel_nm=52.09):
        """
        生成一张带 Zeiss 像素尺寸元数据和白色信息栏的合成 SEM 图。

        Parameters
        ----------
        path : pathlib.Path
            输出路径。
        pixel_nm : float, optional
            像素尺寸，单位 nm，默认 52.09。

        Returns
        -------
        pathlib.Path
            输出路径。
        """
        rng = np.random.default_rng(0)
        h, w = 900, 1200
        yy, xx = np.mgrid[:h, :w]
        img = rng.normal(70, 12, (h, w))
        for _ in range(60):
            cy, cx, r = rng.integers(0, 780), rng.integers(0, w), rng.integers(15, 60)
            img += 110 * np.exp(-((yy - cy) ** 2 + (xx - cx) ** 2) / (2 * r**2))
        img = np.clip(img, 0, 250).astype(np.uint8)
        img[800:] = 255
        text = f"\r\nAP_IMAGE_PIXEL_SIZE\r\nImage Pixel Size = {pixel_nm} nm\r\n"
        tifffile.imwrite(path, img, extratags=[(34118, "s", 0, text, True)])
        return path

    workdir = Path(tempfile.mkdtemp())
    files = [Path(p) for p in SEM_FILES] or [
        make_demo(workdir / "demo_a.tif", 52.09),
        make_demo(workdir / "demo_b.tif", 26.0),
    ]
    return files, workdir


@app.cell
def _(SEMImage, files):
    sems = [SEMImage.from_tiff(p) for p in files]
    sems
    return (sems,)


@app.cell
def _(sems):
    fig = sems[0].plot(length=10, units="um", box=True)
    fig
    return


@app.cell
def _(combine_images, sems, workdir):
    outs = [s.save(workdir / f"{i}_scalebar.png", length=10) for i, s in enumerate(sems)]
    panel = combine_images(outs, ncols=2, width_mm=180,
                           save_path=workdir / "combined.tif")
    panel
    return


if __name__ == "__main__":
    app.run()
