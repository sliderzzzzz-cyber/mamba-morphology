# Changelog

## 2.1.0rc2 (in preparation)

### Fixes to behavior inherited from Mamba Image

- Saving a 32-bit image as TIFF previously marked its pixels as signed integers.
  External readers displayed values from `2**31` through `2**32 - 1` as negative.
  `imageMb.save()` now writes single-channel unsigned 32-bit TIFF for both
  `.tif` and `.tiff`, preserving the full range of pixel values.
  `Mamba2PIL()` retains Pillow mode `I` and its signed interpretation.
- On Windows, `mambaShell.Demo1()` now loads the bundled `demo.bmp` after
  the first pause. The original Mamba Image demo inserted the path into a
  quoted Python command, where backslashes could be interpreted as escapes.
- In `dynamicThreshold`, `interactiveSegment`, and `superpose`, zooming out
  now checks that both dimensions at the next zoom remain at least one pixel.
  The original Mamba Image check used the current width twice. In `superpose`,
  Space now switches the image by keysym, so A can zoom out on Windows.

### Tests added by Mamba Morphology

- Added independent decoding with `tifffile` for the unsigned TIFF export,
  Mamba round trips for new and legacy TIFF files, and checks for the Pillow
  conversion at the signed/unsigned boundary.
- Added a regression test that presses Enter in `Demo1()`, checks that
  `im1.load()` receives the original Windows path, and quits at the next pause.
- Added regressions for repeated zoom-out attempts at the limit and subsequent
  zoom-in in all three windows, plus the Windows Space binding in `superpose`.
