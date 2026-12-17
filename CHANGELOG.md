# Changelog

## 0.3.0

- **Look change:** the scale bar text now sits *above* the bar by default
  (`scale_loc="top"`). Pass `scale_loc="bottom"` to `add_scalebar()` / `plot()` / `save()`
  to get the v0.2.0 look back.
- New `pyscience.sem.annotate`: `Arrow`, `Text`, `Circle`, `Rectangle` and `Measure`
  (a line labeled with its real length). Pass them as `annotations=[...]` to `plot()` /
  `save()`, or draw them on any axes with `draw_annotations()`. Coordinates are image pixels.
- `SEMImage.measure(p1, p2, unit="um")` returns the real distance between two pixels.
- `pyscience.fonts.font_family_with_cjk()`: annotation text falls back to an installed
  Chinese font (SimSun, Songti SC, Noto Serif CJK SC, …) for characters the chosen font lacks.
- App: "文字位置" (text above / below) for the scale bar, and an annotation panel: pick a
  tool, click on the preview to place it, list / undo / clear annotations per image. Exports
  include the annotations.

## 0.2.0

- New `pyscience.fonts`: find installed fonts, accept a font file path, and fall back to a
  metric-compatible serif (Liberation Serif, TeX Gyre Termes, …) with a
  `FontFallbackWarning` when Times New Roman is missing.
- `SEMImage.add_scalebar()` / `plot()` / `save()` take `font=`; `combine_images()` takes
  `label_font=`. Both default to `None`, so existing code draws exactly as before.
- App: font pickers for the scale bar and the panel labels, defaulting to Times New Roman,
  with a note when the chosen font is not installed.

## 0.1.0

- `pyscience.sem`: `SEMImage` (read Zeiss / FEI SEM TIFF, crop data bar, add scale bar,
  1:1 export) and `combine_images` (figure panels with (a)(b)(c) labels).
- `combine_images` accepts `save_path=None` to return the figure without saving.
- `pyscience.apps.sem_figure`: Flet desktop app for scale bars and figure panels.
- GitHub Actions: tests on Windows / macOS / Linux, Windows exe build.
