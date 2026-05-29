# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-05-29

### Added
- First public release.
- Sparklines (`sparkline`) with eighth-block glyphs and ASCII fallback.
- Line charts (`line`) with single and multi-series support on a braille canvas.
- Bar charts: horizontal (`barh`), vertical (`barv`), and `bar(orientation=...)`.
- Histograms (`histogram`) with automatic or fixed binning (NumPy-accelerated
  when available, pure-Python otherwise).
- Scatter plots (`scatter`) on a braille canvas.
- Heatmaps (`heatmap`) using truecolor backgrounds or shade glyphs.
- Real-time, in-place updates via `LiveChart` and the `live()` helper.
- Four color themes: `dark`, `light`, `neon`, `minimal`.
- Automatic terminal width/height detection and responsive sizing.
- Automatic color and Unicode capability detection with graceful degradation.
- Windows ANSI support via colorama (optional) or a ctypes fallback.
- Data loaders for CSV, TSV, JSON, plain-text numbers, and stdin.
- A `termplotx` command-line interface with `sparkline`, `line`, `bar`, `hist`,
  `scatter`, `heatmap`, and auto-detecting `plot` subcommands.
- Full pytest suite and `py.typed` marker for type checkers (Pylance/mypy).

[Unreleased]: https://github.com/amanmukati09/termplot/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/amanmukati09/termplot/releases/tag/v0.1.0
