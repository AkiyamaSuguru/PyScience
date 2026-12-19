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
fig = sem.plot(10, "um", scale_loc="bottom") # 文字放在比例尺下方（默认 "top"，上方）
```

注意：

- `plot()` 的 `length` 默认是 50，`save()` 的 `length` 默认是 5，建议总是显式写出来；
- 导出时不要用 `bbox_inches="tight"`，否则会加白边、改变尺寸；
- `fontsize` 是 pt，和 `dpi` 一起决定文字占多少像素（`dpi=300` 时 14 pt ≈ 58 px）；
- `font` 默认 None（matplotlib 默认字体 DejaVu Sans），字体规则见下面的“字体”一节；
- `scale_loc` 是标尺文字相对比例尺的位置：`"top"`（默认）、`"bottom"`、`"left"`、`"right"`。
  默认在上方，想放在标尺下方请写 `scale_loc="bottom"`。

### 测量

```python
sem.measure((100, 700), (600, 700))              # 两点间实际距离，默认单位 µm
sem.measure((100, 700), (600, 700), unit="nm")
```

点的坐标是图像像素 (x, y)：x 向右、y 向下，原点在左上角；裁剪信息栏后的图也一样。
可以用它量涂层厚度、颗粒直径、裂纹长度等。

## 标注

`pyscience.sem` 提供 5 种标注，坐标都是图像像素 (x, y)，线宽和字号单位是 pt：

| 类 | 参数 | 用途 |
| --- | --- | --- |
| `Arrow(tail, head, text="")` | 箭尾、箭头尖端、箭尾文字 | 指出裂纹、孔洞、析出相 |
| `Text(xy, text)` | 文字中心、文字 | 写样品条件、区域编号 |
| `Circle(center, radius, text="")` | 圆心、半径 (px)、右上方文字 | 圈出颗粒、孔洞 |
| `Rectangle(corner1, corner2, text="")` | 两个对角、左上方文字 | 框出 EDS 区域、放大区域 |
| `Measure(start, end, unit="um", text="", digits=3)` | 起点、终点、单位 | 测量线，自动标出实际长度 |

所有标注都可以加关键字参数 `color`（默认 `"yellow"`）、`linewidth`（默认 2）、
`fontsize`（默认 14）、`font`（默认与标尺相同）、`linestyle`（`"solid"` 实线 / `"dashed"` 虚线 /
`"dotted"` 点线，默认实线）和 `text_box`（文字加半透明黑底，默认不加）。
`Arrow` 还可以用 `head_scale` 调箭头大小（默认 1.0，即原来的大小）。

```python
from pyscience.sem import Arrow, Circle, Measure, Rectangle, Text

anns = [
    Arrow((300, 150), (420, 260), "裂纹"),
    Text((150, 80), "800 °C", fontsize=20),
    Circle((800, 300), 70, "孔洞", color="red"),
    Rectangle((900, 500), (1100, 650), "EDS"),
    Measure((100, 700), (600, 700)),                 # → 26.0 µm
    Measure((1150, 100), (1150, 450), unit="nm", color="cyan"),
]
fig = sem.plot(10, "um", font="Times New Roman", annotations=anns)
sem.save("annotated.png", 10, "um", annotations=anns)
```

也可以用 `draw_annotations(ax, anns, pixel_size=sem.pixel_size)` 画到自己的 matplotlib 图上。
标注文字里的中文会自动换用电脑上已安装的中文字体（宋体、Songti SC、Noto Serif CJK SC 等），
西文和数字仍用所选字体。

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
“文字位置”选择标尺文字在比例尺上方（默认）还是下方。

“标注”一栏：先选一个工具（浏览、箭头、文字、圆圈、方框、测量线），再在右边预览图上点击。
预览图上方的提示条会告诉你现在是第几步：

- 箭头、圆圈、方框、测量线要点两下。点第一下后提示条变色，图上出现一条跟着鼠标走的虚线（或虚线框、虚线圆），
  测量线还会实时显示长度；再点一下就放好了。
- 文字工具先在“标注文字”里输入，再在图上点一下。
- 点错了第一个点：右键或按 Esc 取消；放错了标注：按 Ctrl+Z（macOS 上 ⌘Z）或点“撤销”。

颜色可以点色块，也可以在旁边输入任意颜色（如 `#FF8800`、`red`）后回车。
线宽、字号、箭头大小用滑块调；线型可选实线、虚线、点线；测量线可选保留几位有效数字，
单位跟随标尺单位。标尺一栏同样可以用滑块调字号和粗细。
下方列表可以逐个删除，也可以清空本图标注。每张图的标注分开保存，导出时一起画进图里。
标注只在程序打开期间保存，关闭程序后不会保留。

程序启动时会弹出“使用须知”：PyScience 是 GPL-3.0 开源软件，不做任何保证，结果请自行核对。
勾选“启动时不再显示”后，以后启动不会自动弹出，点标题栏右边的“使用须知”随时可以再看
（取消勾选并点“我已了解”，下次启动又会弹出）。
