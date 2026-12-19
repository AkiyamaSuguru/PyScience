# Changelog

## 0.1.2

- App: a "使用须知" (disclaimer) dialog opens at startup. It says PyScience is open-source
  software under the GPL-3.0, comes with no warranty, and that you should check pixel sizes,
  scale bars and measurements yourself. Tick "启动时不再显示" to stop it opening at startup;
  the choice is saved in `settings.json` in your user folder (Windows: `%APPDATA%\PyScience`).
  The 使用须知 button at the top right of the window opens it again at any time.
- README: a disclaimer section in Chinese and English.

## 0.1.1

Look and feel of the app; no new tools.

- App: redesigned layout. Settings are grouped into cards (Images, Scale bar, Annotations,
  Export), the preview sits on a dark background, and the window has a title bar with the
  version.
- App: two-point tools (arrow, circle, box, measure) now guide you step by step. A banner
  above the preview says which step you are on. After the first click, a dashed outline
  follows the mouse, and the measure line shows its real length live. Right-click or Esc
  cancels the first point; Ctrl+Z (⌘Z) undoes the last annotation. The pointer position is
  shown in px and µm.
- App: more style freedom. Sliders for scale bar font size and thickness, annotation line
  width, font size and arrow size; color swatches plus any custom `#RRGGBB` color; solid /
  dashed / dotted lines; an optional dark box behind annotation text; measure precision.
- `pyscience.sem.annotate`: every annotation takes `linestyle=` and `text_box=`;
  `Arrow` takes `head_scale=`. Defaults draw exactly as before.

## 0.1.0

First release.

- `pyscience.sem`: `SEMImage` (read Zeiss / FEI SEM TIFF, crop data bar, add scale bar,
  1:1 export) and `combine_images` (figure panels with (a)(b)(c) labels).
- Scale bar text sits above the bar by default (`scale_loc="top"`); pass
  `scale_loc="bottom"` to put it below.
- `pyscience.sem.annotate`: `Arrow`, `Text`, `Circle`, `Rectangle` and `Measure`
  (a line labeled with its real length). Pass them as `annotations=[...]` to `plot()` /
  `save()`, or draw them on any axes with `draw_annotations()`. Coordinates are image pixels.
- `SEMImage.measure(p1, p2, unit="um")` returns the real distance between two pixels.
- `pyscience.fonts`: find installed fonts, accept a font file path, and fall back to a
  metric-compatible serif (Liberation Serif, TeX Gyre Termes, …) with a
  `FontFallbackWarning` when Times New Roman is missing. Annotation text falls back to an
  installed Chinese font for characters the chosen font lacks.
- `SEMImage.add_scalebar()` / `plot()` / `save()` take `font=`; `combine_images()` takes
  `label_font=` and `save_path=None` to return the figure without saving.
- `pyscience.apps.sem_figure`: Flet desktop app for scale bars, annotations and figure
  panels.
- GitHub Actions: tests on Windows / macOS / Linux, Windows exe build.
