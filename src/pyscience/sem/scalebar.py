# SPDX-License-Identifier: GPL-3.0-or-later
"""
sem_scalebar —— 给 SEM 图加标尺的小工具

用法：
    sem = SEMImage.from_tiff("demo_200x.tif")    # 读取 + 自动裁掉信息栏
    fig = sem.plot(length=50)                    # 画图（marimo 里把 fig 放在最后一行即可显示）
    sem.save("out.png", length=50)               # 1:1 导出
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import tifffile as tf
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib_scalebar.scalebar import ScaleBar

from pyscience.fonts import resolve_font
from pyscience.sem.annotate import Annotation, draw_annotations

__all__ = ["SEMImage", "to_meter"]

# 长度单位 → 米。"µ"(U+00B5) 和 "μ"(U+03BC) 两种写法都要收
_UNIT_TO_M = {"pm": 1e-12, "nm": 1e-9, "µm": 1e-6, "μm": 1e-6,
              "um": 1e-6, "mm": 1e-3, "cm": 1e-2, "m": 1.0}


def to_meter(value: float, unit: str) -> float:
    """
    把 (数值, 单位) 换算成米。

    Parameters
    ----------
    value : float
        长度数值。
    unit : str
        长度单位，可选 "pm"、"nm"、"um"、"µm"、"μm"、"mm"、"cm"、"m"；
        首尾空格会被忽略。

    Returns
    -------
    float
        换算后的长度，单位 m。

    Raises
    ------
    ValueError
        单位无法识别时。
    """
    unit = unit.strip()
    if unit not in _UNIT_TO_M:
        raise ValueError(f"无法识别的长度单位: {unit!r}")
    return float(value) * _UNIT_TO_M[unit]


@dataclass(frozen=True, eq=False)
class SEMImage:
    """
    一张 SEM 图：图像数组 + 像素尺寸。

    所有处理方法（crop、crop_databar）都返回新对象，不修改原对象，
    这样在 marimo 里不同 cell 之间不会互相影响。

    Parameters
    ----------
    data : numpy.ndarray
        二维灰度数组。
    pixel_size : float
        像素尺寸，单位 m/px。
    source : str, optional
        来源文件路径，只用于提示，默认 ""。
    """

    data: np.ndarray
    pixel_size: float
    source: str = ""

    # ------------------------------------------------------------------
    # 创建
    # ------------------------------------------------------------------
    @classmethod
    def from_tiff(cls, path: str | Path, crop: bool = True,
                  **crop_kwargs) -> SEMImage:
        """
        读取 Zeiss 或 FEI/Thermo 的 SEM TIFF。

        读不到像素尺寸时直接报错，不会给出错误的标尺。

        Parameters
        ----------
        path : str or pathlib.Path
            TIFF 文件路径。
        crop : bool, optional
            是否自动裁掉底部信息栏，默认 True。
        **crop_kwargs
            传给 crop_databar() 的参数，如 bright=200、margin=3。

        Returns
        -------
        SEMImage
            读取（并按需裁剪）后的新对象。

        Raises
        ------
        ValueError
            文件不是 Zeiss/FEI 的 SEM TIFF，或元数据里没有像素尺寸时。
        """
        path = Path(path)
        with tf.TiffFile(path) as tif:
            img = tif.pages[0].asarray()
            if tif.is_sem:
                meta = tif.sem_metadata
                if meta is None or "ap_image_pixel_size" not in meta:
                    raise ValueError(f"{path.name}: Zeiss 元数据里没有 ap_image_pixel_size")
                _, value, unit = meta["ap_image_pixel_size"]
                pixel_size = to_meter(value, unit)
            elif tif.is_fei:
                fei = tif.fei_metadata
                if fei is None:
                    raise ValueError(f"{path.name}: 读不到 FEI 元数据")
                pixel_size = float(fei["Scan"]["PixelWidth"])     # FEI 单位就是米
            else:
                raise ValueError(
                    f"{path.name}: 不是 Zeiss 或 FEI 的 SEM 文件；"
                    "可以用 SEMImage.from_array() 手动给出像素尺寸"
                )

        if img.ndim == 3:                     # 偶尔存成 RGB，转成灰度
            img = img[..., :3].mean(axis=2).astype(np.uint8)

        sem = cls(img, pixel_size, str(path))
        return sem.crop_databar(**crop_kwargs) if crop else sem

    @classmethod
    def from_array(cls, data: np.ndarray, pixel_size: float,
                   unit: str = "nm") -> SEMImage:
        """
        元数据丢失时使用：自己给出像素尺寸（例如在原标尺上量出来的）。

        Parameters
        ----------
        data : numpy.ndarray
            二维灰度数组。
        pixel_size : float
            每个像素对应的长度数值。
        unit : str, optional
            pixel_size 的单位，默认 "nm"。

        Returns
        -------
        SEMImage
            新对象（不会自动裁剪信息栏）。
        """
        return cls(np.asarray(data), to_meter(pixel_size, unit))

    # ------------------------------------------------------------------
    # 属性
    # ------------------------------------------------------------------
    @property
    def shape(self) -> tuple[int, int]:
        """
        图像尺寸。

        Returns
        -------
        tuple of int
            (高, 宽)，单位 px。
        """
        h, w = self.data.shape[:2]
        return h, w

    @property
    def field_of_view(self) -> tuple[float, float]:
        """
        视场大小。

        Returns
        -------
        tuple of float
            (宽, 高)，单位 m。
        """
        h, w = self.shape
        return w * self.pixel_size, h * self.pixel_size

    def length_to_px(self, length: float, unit: str = "um") -> float:
        """
        某个实际长度对应多少像素，例如 length_to_px(100, "um")。

        Parameters
        ----------
        length : float
            实际长度数值。
        unit : str, optional
            length 的单位，默认 "um"。

        Returns
        -------
        float
            对应的像素数。
        """
        return to_meter(length, unit) / self.pixel_size

    def measure(self, p1: tuple[float, float], p2: tuple[float, float],
                unit: str = "um") -> float:
        """
        两点之间的实际距离，例如量涂层厚度、颗粒直径。

        Parameters
        ----------
        p1 : tuple of float
            第一个点 (x, y)，单位 px（x 为列、y 为行）。
        p2 : tuple of float
            第二个点 (x, y)，单位 px。
        unit : str, optional
            返回值的单位，默认 "um"。

        Returns
        -------
        float
            两点间的实际距离，单位为 unit。
        """
        dist_px = float(np.hypot(p2[0] - p1[0], p2[1] - p1[1]))
        return dist_px * self.pixel_size / to_meter(1, unit)

    def __repr__(self) -> str:
        """
        简短描述：文件名、尺寸和像素尺寸。

        Returns
        -------
        str
            形如 "SEMImage(a.tif, 1024×768 px, 52.09 nm/px)" 的字符串。
        """
        h, w = self.shape
        name = Path(self.source).name if self.source else "array"
        return (f"SEMImage({name}, {w}×{h} px, "
                f"{self.pixel_size * 1e9:.4g} nm/px)")

    # ------------------------------------------------------------------
    # 裁剪（像素尺寸不变）
    # ------------------------------------------------------------------
    def crop(self, top: int = 0, bottom: int | None = None,
             left: int = 0, right: int | None = None) -> SEMImage:
        """
        按像素裁剪，返回新对象。

        参数含义与切片 data[top:bottom, left:right] 相同。

        Parameters
        ----------
        top : int, optional
            起始行，默认 0。
        bottom : int or None, optional
            结束行（不含），None 表示到底，默认 None。
        left : int, optional
            起始列，默认 0。
        right : int or None, optional
            结束列（不含），None 表示到最右，默认 None。

        Returns
        -------
        SEMImage
            裁剪后的新对象，像素尺寸不变。
        """
        return replace(self, data=self.data[top:bottom, left:right])

    @staticmethod
    def find_databar(img: np.ndarray, search_frac: float = 0.25,
                     bright: float = 200, margin: int = 3) -> int:
        """
        返回信息栏之前的行号，可直接用于 img[:row]。

        在底部 search_frac 范围内找第一行平均灰度 > bright 的行，
        再往上退 margin 行去掉边框线；找不到则返回原高度。

        Parameters
        ----------
        img : numpy.ndarray
            二维灰度数组。
        search_frac : float, optional
            在图像底部多大比例的范围内搜索，默认 0.25。
        bright : float, optional
            判定为信息栏的行平均灰度阈值，默认 200。
        margin : int, optional
            找到后再往上退的行数，默认 3。

        Returns
        -------
        int
            信息栏之前的行号（至少为 1）；没找到信息栏时为原高度。
        """
        h = img.shape[0]
        start = int(h * (1 - search_frac))
        row_mean = img[start:].astype(float).mean(axis=1)
        hits = np.nonzero(row_mean > bright)[0]
        if hits.size == 0:
            return h
        return max(start + int(hits[0]) - margin, 1)

    def crop_databar(self, search_frac: float = 0.25, bright: float = 200,
                     margin: int = 3) -> SEMImage:
        """
        自动裁掉底部信息栏，返回新对象。

        Parameters
        ----------
        search_frac : float, optional
            见 find_databar()，默认 0.25。
        bright : float, optional
            见 find_databar()，默认 200。
        margin : int, optional
            见 find_databar()，默认 3。

        Returns
        -------
        SEMImage
            裁掉信息栏后的新对象。
        """
        row = self.find_databar(self.data, search_frac, bright, margin)
        return self.crop(bottom=row)

    # ------------------------------------------------------------------
    # 标尺与绘图
    # ------------------------------------------------------------------
    def add_scalebar(self, ax: Axes, length: float | None = 5,
                     units: str = "um", *, fontsize: float = 14,
                     color: str = "white", location: str = "lower right",
                     box: bool = False, font: str | Path | None = None,
                     scale_loc: str = "top", **kwargs) -> ScaleBar:
        """
        在已有的 ax 上加标尺（ax 里显示的必须是这张图，且没有缩放过数组）。

        Parameters
        ----------
        ax : matplotlib.axes.Axes
            显示这张图的坐标轴。
        length : float or None, optional
            标尺长度；None 表示自动选择，默认 5。
        units : str, optional
            标尺长度的单位，默认 "um"。
        fontsize : float, optional
            标尺文字字号，单位 pt，默认 14。
        color : str, optional
            标尺和文字颜色，默认 "white"。
        location : str, optional
            标尺位置，如 "lower right"、"lower left"，默认 "lower right"。
        box : bool, optional
            True 时加半透明黑底，默认 False。
        font : str or pathlib.Path or None, optional
            标尺文字字体，可以是字体名（如 "Times New Roman"）或字体文件路径；
            None 使用 matplotlib 默认字体，默认 None。找不到时按
            pyscience.fonts.resolve_font() 的规则回退并发出警告。
        scale_loc : str, optional
            标尺文字相对标尺的位置："top"（上方）、"bottom"（下方）、
            "left"、"right"，默认 "top"。
        **kwargs
            其他参数原样传给 ScaleBar，如 width_fraction、length_fraction。

        Returns
        -------
        matplotlib_scalebar.scalebar.ScaleBar
            已添加到 ax 上的标尺对象。
        """
        opts: dict = dict(color=color, location=location,
                          box_color="black", box_alpha=0.5 if box else 0,
                          scale_loc=scale_loc,
                          font_properties={"size": fontsize})
        family = resolve_font(font)
        if family is not None:
            opts["font_properties"]["family"] = family
        if length is not None:
            opts.update(fixed_value=length, fixed_units=units)
        opts.update(kwargs)
        bar = ScaleBar(self.pixel_size, "m", **opts)
        ax.add_artist(bar)
        return bar

    def display_range(self, stretch: bool | tuple[float, float] = False
                      ) -> tuple[float, float]:
        """
        根据图像数组计算灰度显示范围 (vmin, vmax)。

        浮点数组没有固定范围，stretch=False 时用数据的最小值和最大值。

        Parameters
        ----------
        stretch : bool or tuple of float, optional
            False：按数据类型的完整范围，uint8 → (0, 255)，uint16 → (0, 65535)，
            显示效果和原图一致（默认）；
            True：按 0.5% 和 99.5% 百分位数拉伸对比度；
            (低, 高)：按指定百分位数拉伸，如 (1, 99)。

        Returns
        -------
        tuple of float
            (vmin, vmax)。
        """
        d = self.data
        if stretch is False:
            if np.issubdtype(d.dtype, np.integer):
                info = np.iinfo(d.dtype)
                return float(info.min), float(info.max)
            return float(d.min()), float(d.max())
        low, high = (0.5, 99.5) if stretch is True else stretch
        lo, hi = np.percentile(d, (low, high))
        return float(lo), float(hi)

    def plot(self, length: float | None = 50, units: str = "um", *,
             dpi: int = 300, vmin: float | None = None,
             vmax: float | None = None,
             stretch: bool | tuple[float, float] = False,
             annotations: list[Annotation] | None = None,
             **bar_kwargs) -> Figure:
        """
        画一张"画布像素 = 图像像素"的图（无白边），并加标尺。

        Parameters
        ----------
        length : float or None, optional
            标尺长度；None 表示自动选择，默认 50。
        units : str, optional
            标尺长度的单位，默认 "um"。
        dpi : int, optional
            画布分辨率，只影响物理尺寸换算，不改变像素数，默认 300。
        vmin : float or None, optional
            手动指定灰度下限；None 时由 display_range(stretch) 自动计算。
        vmax : float or None, optional
            手动指定灰度上限；None 时由 display_range(stretch) 自动计算。
        stretch : bool or tuple of float, optional
            False 保持原始灰度（默认）；True 或 (低, 高) 百分位数拉伸对比度。
        annotations : list of Annotation or None, optional
            要画的标注（箭头、文字、圆圈、方框、测量线，见 pyscience.sem.annotate），
            坐标为本图（裁剪后）的像素坐标；默认 None。标注没有指定字体时
            使用标尺的 font。
        **bar_kwargs
            传给 add_scalebar() 的参数，如 fontsize、font、color、box。

        Returns
        -------
        matplotlib.figure.Figure
            画好的图；在 marimo 里放在 cell 最后一行即可显示。
        """
        auto_min, auto_max = self.display_range(stretch)
        vmin = auto_min if vmin is None else vmin
        vmax = auto_max if vmax is None else vmax

        h, w = self.shape
        fig = plt.figure(figsize=(w / dpi, h / dpi), dpi=dpi)
        ax = fig.add_axes((0, 0, 1, 1))
        ax.imshow(self.data, cmap="gray", interpolation="none",
                  vmin=vmin, vmax=vmax)
        ax.set_axis_off()
        draw_annotations(ax, annotations, pixel_size=self.pixel_size,
                         font=bar_kwargs.get("font"))
        self.add_scalebar(ax, length, units, **bar_kwargs)
        return fig

    def save(self, out: str | Path, length: float | None = 5,
             units: str = "um", *, dpi: int = 300, **plot_kwargs) -> Path:
        """
        1:1 导出：输出图片的像素数 = 图像像素数。

        注意不能用 bbox_inches="tight"，否则会加白边、改变尺寸。

        Parameters
        ----------
        out : str or pathlib.Path
            输出路径，格式由扩展名决定（.png、.tif、.jpg 等）。
        length : float or None, optional
            标尺长度；None 表示自动选择，默认 5。
        units : str, optional
            标尺长度的单位，默认 "um"。
        dpi : int, optional
            分辨率，必须和 plot() 里的一致，默认 300。
        **plot_kwargs
            传给 plot() 的其他参数，如 stretch、annotations、fontsize、font、
            color、box、scale_loc。

        Returns
        -------
        pathlib.Path
            输出文件路径。
        """
        out = Path(out)
        fig = self.plot(length, units, dpi=dpi, **plot_kwargs)
        fig.savefig(out, dpi=dpi)          # dpi 必须和 plot() 里的一致
        plt.close(fig)
        return out
