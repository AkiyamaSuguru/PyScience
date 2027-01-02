# PyScience

**用 Python 做科研数据处理的小工具合集** —— 也是 PyScience 开源 / 视频系列的配套代码仓库。

*PyScience is a growing collection of small, practical Python tools for scientific data
processing, built alongside a video series on Python for research. Each tool area lives in
its own subpackage, so new tools can be added without touching the existing ones.*

---

## 现有工具

| 子包 | 工具 | 说明 |
| --- | --- | --- |
| `pyscience.sem` | `SEMImage` | 读取 Zeiss / FEI(Thermo) SEM 的 TIFF，自动读像素尺寸、裁掉底部信息栏、加标尺，1:1 导出 |
| `pyscience.sem` | 标注 `Arrow`、`Text`、`Circle`、`Rectangle`、`Measure` | 在 SEM 图上画箭头、文字、圆圈、方框和带实际长度的测量线 |
| `pyscience.sem` | `combine_images` | 把多张图拼成带 (a)(b)(c) 编号的组图，每行等高、不变形 |
| `pyscience.apps.sem_figure` | **SEM 标尺与组图**（图形界面） | 上面两个工具的 Flet 桌面程序，可打包成 Windows exe |

以后的工具（拉曼、XRD、XPS 数据处理、数学 / 物理原理演示……）会按同样的结构陆续加入，
见 [docs/adding_a_tool.md](docs/adding_a_tool.md)。

## 安装

推荐用 [uv](https://docs.astral.sh/uv/)：

```bash
git clone https://github.com/AkiyamaSuguru/PyScience.git
cd PyScience
uv sync                 # 只装工具库（和开发用的 pytest、ruff）
uv sync --extra gui     # 再加上图形界面（Flet）
```

也可以用 pip：`pip install -e .` 或 `pip install -e ".[gui]"`。

## 快速上手

### 给 SEM 图加标尺

```python
from pyscience.sem import SEMImage

sem = SEMImage.from_tiff("demo_200x.tif")   # 读取 + 自动裁掉信息栏
print(sem)                                  # SEMImage(demo_200x.tif, 1024×690 px, 520.9 nm/px)
fig = sem.plot(length=50)                   # 画图（marimo 里放在 cell 最后一行即可显示）
sem.save("out.png", length=50)              # 1:1 导出：输出像素数 = 原图像素数
```

标尺文字默认在比例尺上方，`scale_loc="bottom"` 放到下方。加标注（坐标单位是图像像素）：

```python
from pyscience.sem import Arrow, Measure

sem.save("out.png", length=50, annotations=[
    Arrow((300, 150), (420, 260), "裂纹"),     # 箭尾 → 箭头，文字写在箭尾
    Measure((100, 700), (600, 700)),           # 自动标出实际长度，如 26.0 µm
])
sem.measure((100, 700), (600, 700))            # 两点间实际距离，单位 µm
```

没有元数据的图，可以自己给出像素尺寸：

```python
import tifffile
sem = SEMImage.from_array(tifffile.imread("no_meta.tif"), pixel_size=52.1, unit="nm")
sem = sem.crop_databar()
```

### 拼组图

```python
from pyscience.sem import combine_images

combine_images(["a.png", "b.png", "c.png", "d.png"], ncols=2,
               width_mm=180, save_path="figure1.tif")
```

更多参数见 [docs/sem.md](docs/sem.md)，也可以直接打开 marimo 示例：

```bash
uv run --with marimo marimo edit examples/sem_quickstart.py
```

## 图形界面：SEM 标尺与组图

```bash
uv run --extra gui pyscience-sem
# 或者
uv run --extra gui python -m pyscience.apps.sem_figure
```

- **SEM 标尺**页：批量添加 SEM 图 → 调整标尺长度、单位、字号、粗细、字体、颜色、位置、文字在上 / 下 → 在预览图上点选添加标注（箭头、文字、圆圈、方框、测量线；两点工具会一步步提示，并显示跟随鼠标的预览）→ 导出当前或全部导出（1:1 像素）；
  导出的图可以自动加入组图列表。
- **组图**页：调整顺序、每行张数、总宽度、间距、编号及其字体 → 预览 → 保存为 TIFF / PNG / PDF。

程序启动时会弹出“使用须知”（即下面的免责声明），勾选“启动时不再显示”后不再自动弹出，
随时可以点标题栏右边的 **使用须知** 再看。这个选择保存在用户目录的 `settings.json` 里
（Windows：`%APPDATA%\PyScience`）。

Windows 用户可以直接下载打包好的 `PyScience-SEM.exe`（见仓库的 Releases 或 Actions 页面），
自己打包的步骤见 [docs/build_windows_exe.md](docs/build_windows_exe.md)。

## 视频教程配套代码

- [tutorials/numpy/](tutorials/numpy/)：**NumPy 系列**，从 ndarray 的内存布局讲到广播、线性代数、FFT 和性能，每集一个可直接运行的脚本，只用模拟数据；是 xarray 系列的“前传”。
- [tutorials/xarray/](tutorials/xarray/)：**xarray 系列**，从 NumPy、pandas 出发讲清 xarray，每集一个可直接运行的脚本，只用模拟数据。
- [tutorials/python/](tutorials/python/)：**Python 系列**，从零讲清 Python 语言本身：对象和引用、数据结构、函数、迭代、面向对象和解释器，每集一个带运行结果的笔记本和同内容的脚本（Python 3.15.3）。
- [tutorials/pandas/](tutorials/pandas/)：**pandas 系列**，从零讲清 pandas：带标签的表格、读写与清理、分组统计、合并变形和时间数据，每集一个带运行结果的笔记本和同内容的脚本（pandas 3.1.2）。
- [tutorials/matplotlib/](tutorials/matplotlib/)：**Matplotlib 系列**，从零讲清 Matplotlib：图的结构、中文字体、基本图形、坐标轴、颜色、二维数据、布局与保存、动画，每集一个带运行结果的笔记本和同内容的脚本（Matplotlib 3.11.2）。

## 仓库结构

```text
PyScience/
├── src/pyscience/
│   ├── fonts.py             # 绘图字体查找与回退（各工具共用）
│   ├── sem/                 # SEM 图像工具（库）
│   │   ├── scalebar.py      # SEMImage：读取、裁剪、标尺、测量、导出
│   │   ├── annotate.py      # 标注：箭头、文字、圆圈、方框、测量线
│   │   └── combine.py       # combine_images：组图
│   └── apps/                # 图形界面程序（可选依赖 flet）
│       └── sem_figure/      # SEM 标尺与组图
│           ├── services.py  # 计算层：读图、预览、导出（不依赖 Flet，可单独测试）
│           ├── widgets.py   # 界面小部件：滑块、取色、工具按钮、标注草图
│           ├── settings.py  # 本地设置（如“启动时不再显示使用须知”）
│           └── app.py       # Flet 界面
├── tests/                   # pytest 测试（用合成的 SEM TIFF，不需要真实数据）
├── examples/                # marimo 示例笔记本
├── tutorials/               # 视频教程配套代码（只用模拟数据）
│   ├── numpy/               # NumPy 系列：每集一个脚本 + 简单示例数据生成器
│   ├── xarray/              # xarray 系列：每集一个脚本 + 简单示例数据生成器
│   ├── python/              # Python 系列：每集一个笔记本 + 同内容的脚本
│   ├── pandas/              # pandas 系列：每集一个笔记本 + 同内容的脚本
│   └── matplotlib/          # Matplotlib 系列：每集一个笔记本 + 同内容的脚本
├── docs/                    # 使用说明、打包说明、新增工具的约定
├── packaging/               # 打包 exe 的入口脚本
└── .github/workflows/       # 自动测试 + Windows exe 打包
```

## 开发

```bash
uv sync --extra gui
uv run pytest
uv run ruff check .
```

## 免责声明

PyScience 是开源软件，按 GNU 通用公共许可证第 3 版（GPL-3.0）发布。本软件按“原样”提供，
不附带任何明示或暗示的保证，包括但不限于适销性和特定用途适用性的保证；作者不对使用本软件
产生的任何结果或损失负责。

像素尺寸、标尺长度、测量值和导出的图片都可能因为元数据读取错误、手动输入错误或程序缺陷而
不准确。用于论文、报告等正式场合之前，请务必自行检查结果的正确性。

*PyScience is open-source software released under the GPL-3.0. It is provided "as is",
without warranty of any kind, express or implied, including but not limited to the
warranties of merchantability and fitness for a particular purpose. Pixel sizes, scale
bars, measurements and exported images may be wrong because of metadata errors, manual
input errors or bugs. Please check your results yourself before using them in papers,
reports or other formal work.*

## 许可证

本项目以 [GNU GPL v3.0 或更新版本](LICENSE) 发布。
