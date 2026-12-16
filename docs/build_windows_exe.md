# 把“SEM 标尺与组图”打包成 Windows exe

有两种方式，结果一样：一个可以直接双击运行的 `PyScience-SEM.exe`（单文件，约 80–100 MB）。

## 方式一：用 GitHub Actions 自动打包（推荐）

仓库里的 `.github/workflows/build-apps.yml` 会在 GitHub 的 Windows 机器上打包。

**手动打包一次：**

1. 打开仓库页面 → **Actions** → 左边选 **Build Windows exe**；
2. 点右边的 **Run workflow** → **Run workflow**；
3. 等运行结束（几分钟），点进这次运行，页面底部 **Artifacts** 里下载 `PyScience-SEM-windows`，解压得到 exe。

**发版本时自动附到 Release：**

```bash
git tag v0.2.0
git push origin v0.2.0
```

推送 `v` 开头的标签后会自动打包，并把 exe 附到同名 Release 上，别人可以直接在 Releases 页面下载。
（发版前记得把 `src/pyscience/__init__.py` 和 `pyproject.toml` 里的版本号改成一致。）

## 方式二：在自己的 Windows 电脑上打包

需要先装好 [uv](https://docs.astral.sh/uv/getting-started/installation/) 和 Git。
在 PowerShell 里：

```powershell
git clone https://github.com/AkiyamaSuguru/PyScience.git
cd PyScience

# 1. 装依赖：工具库 + 界面（flet）+ 打包工具（flet-cli、PyInstaller）
uv sync --extra gui --group build

# 2. 先确认程序能正常运行
uv run pyscience-sem

# 3. 打包
uv run flet pack packaging/pyscience_sem.py --name PyScience-SEM --product-name "PyScience SEM" --yes
```

打包完成后，exe 在 `dist\PyScience-SEM.exe`。

说明：

- 第一次打包时 `flet pack` 会从 GitHub 下载 Flet 的 Windows 客户端（几十 MB），需要能访问 GitHub；
- 想要启动更快、但是一个文件夹而不是单个 exe，可以加 `--onedir`；
- 想换图标：准备一个 `.ico` 文件，加 `--icon 路径\icon.ico`；
- 杀毒软件偶尔会误报 PyInstaller 打包的单文件 exe，这是常见现象，可以改用 `--onedir`。

## 在 macOS 上

同样的命令在 Mac 上会打包出 `dist/PyScience-SEM.app`：

```bash
uv sync --extra gui --group build
uv run flet pack packaging/pyscience_sem.py --name PyScience-SEM --yes
```

PyInstaller 不能跨平台打包：Windows 的 exe 只能在 Windows（或 GitHub Actions 的 Windows 机器）上打。
