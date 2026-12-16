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

sem.save("out.png", length=10)               # 1:1 导出
sem.save("out.tif", length=10, box=True)
```

注意：

- `plot()` 的 `length` 默认是 50，`save()` 的 `length` 默认是 5，建议总是显式写出来；
- 导出时不要用 `bbox_inches="tight"`，否则会加白边、改变尺寸；
- `fontsize` 是 pt，和 `dpi` 一起决定文字占多少像素（`dpi=300` 时 14 pt ≈ 58 px）。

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
)
```

每一行内的图等高，按各自宽高比分配宽度，所以图不会变形，每一行都正好占满总宽度。

## 图形界面

`pyscience.apps.sem_figure` 把上面两个工具做成了桌面程序，启动方法见 README。
界面里的“手动像素尺寸”只在文件读不到 SEM 元数据时才会用到。
