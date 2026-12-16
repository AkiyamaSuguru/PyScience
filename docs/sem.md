# SEM 工具：标尺与组图

`pyscience.sem` 里有两个工具：

- `SEMImage`：一张 SEM 图 = 图像数组 + 像素尺寸（m/px）；
- `combine_images`：把多张图拼成带编号的组图。

## SEMImage

### 读取

```python
from pyscience.sem import SEMImage

sem = SEMImage.from_tiff("sample.tif")              # 默认自动裁掉底部信息栏
sem = SEMImage.from_tiff("sample.tif", crop=False)  # 保留信息栏
sem = SEMImage.from_tiff("sample.tif", bright=180, margin=5)  # 调整信息栏识别参数
```

支持的文件：

| 厂商 | 像素尺寸来源 |
| --- | --- |
| Zeiss | TIFF 标签 34118（CZ_SEM）里的 `ap_image_pixel_size` |
| FEI / Thermo | TIFF 标签 34680 / 34682 里的 `[Scan] PixelWidth`（单位 m） |

读不到像素尺寸时会直接报错，不会画出错误的标尺。此时用 `from_array()` 手动给出像素尺寸
（例如在原图标尺上量出来的）：

```python
import tifffile
sem = SEMImage.from_array(tifffile.imread("x.tif"), pixel_size=52.1, unit="nm").crop_databar()
```

### 信息栏识别

`find_databar()` 在图像底部 `search_frac`（默认 25%）的范围内，找第一行平均灰度大于
`bright`（默认 200）的行，再往上退 `margin`（默认 3）行去掉边框线。

### 画图与导出

```python
fig = sem.plot(length=50, units="um")        # 画布像素 = 图像像素，无白边
fig = sem.plot(length=None)                  # 标尺长度自动选择
fig = sem.plot(10, "um", stretch=True)       # 按 0.5%–99.5% 百分位数拉伸对比度
fig = sem.plot(10, "um", fontsize=18, color="black", location="lower left", box=True)
fig = sem.plot(10, "um", font="Times New Roman")   # 标尺文字用新罗马字体

sem.save("out.png", length=10)               # 1:1 导出
sem.save("out.tif", length=10, box=True)
```

注意：

- `plot()` 的 `length` 默认是 50，`save()` 的 `length` 默认是 5，建议总是显式写出来；
- 导出时不要用 `bbox_inches="tight"`，否则会加白边、改变尺寸；
- `fontsize` 是 pt，和 `dpi` 一起决定文字占多少像素（`dpi=300` 时 14 pt ≈ 58 px）；
- `font` 默认 None（matplotlib 默认字体 DejaVu Sans），字体规则见下面的“字体”一节。

### 其他常用属性

```python
sem.shape            # (高, 宽)，px
sem.field_of_view    # (宽, 高)，m
sem.length_to_px(10, "um")
sem.crop(top=0, bottom=600, left=100, right=900)   # 返回新对象
```

## combine_images

```python
from pyscience.sem import combine_images

fig = combine_images(
    ["a.png", "b.png", "c.png"],
    ncols=2,            # 每行张数
    width_mm=180,       # 总宽度（期刊双栏图一般 170–180 mm）
    gap_mm=2,           # 图间距
    labels=None,        # None → (a)、(b)、(c)……
    label_size=10,      # pt
    label_color="white",
    dpi=600,
    save_path="combined.tif",   # None 表示不保存，只返回 Figure
    label_font="Times New Roman",  # 编号字体；默认 None = matplotlib 默认字体
)
```

每一行内的图等高，按各自宽高比分配宽度，所以图不会变形，每一行都正好占满总宽度。

## 字体

`SEMImage.add_scalebar()/plot()/save()` 的 `font` 和 `combine_images()` 的 `label_font`
都可以填：

- 字体名，如 `"Times New Roman"`、`"Arial"`（不区分大小写）；
- 字体文件路径，如 `"C:/Windows/Fonts/times.ttf"`，可以使用没有安装的字体；
- `None`：matplotlib 默认字体。

Times New Roman 是微软的字体，不能随本项目分发，所以只用电脑上已安装的：
Windows 和 macOS 一般自带。找不到时会发出 `FontFallbackWarning`，并依次改用
Liberation Serif、TeX Gyre Termes 等字宽相同的衬线字体，最后退回 DejaVu Serif；
其他找不到的字体退回 DejaVu Sans。

```python
from pyscience.fonts import available_fonts, resolve_font

available_fonts()                  # 本机所有可用字体
resolve_font("Times New Roman")    # 实际会用哪个字体
```

## 图形界面

`pyscience.apps.sem_figure` 把上面两个工具做成了桌面程序，启动方法见 README。
界面里的“手动像素尺寸”只在文件读不到 SEM 元数据时才会用到。
“字体”和“编号字体”默认是 Times New Roman，可以输入字体名搜索；
电脑上没有所选字体时，下拉框下方会提示实际使用的字体。
