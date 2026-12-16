# Changelog

## 0.1.0 (unreleased)

- `pyscience.sem`: `SEMImage` (read Zeiss / FEI SEM TIFF, crop data bar, add scale bar,
  1:1 export) and `combine_images` (figure panels with (a)(b)(c) labels).
- `combine_images` accepts `save_path=None` to return the figure without saving.
- `pyscience.apps.sem_figure`: Flet desktop app for scale bars and figure panels.
- GitHub Actions: tests on Windows / macOS / Linux, Windows exe build.
