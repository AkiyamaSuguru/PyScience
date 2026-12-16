# Changelog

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
