# Changelog

## 2.1.0rc2

### Fixes to behavior inherited from Mamba Image

- Composite morphology operators now use the requested grid throughout.
  The final reconstruction in 2D and 3D partial builds previously fell back
  to the default grid, which could propagate a marker across the wrong
  neighbors. The same fallback affected reconstruction in hierarchical
  watershed segmentation and endpoint detection in `multiplePoints`.
- Loading a numbered stack of RGB slices with `image3DMb(path, depth,
  rgbfilter=...)` now uses the supplied grayscale weights. The explicit-depth
  constructor previously ignored them.
- Writing binary data to bit plane 31 of a 32-bit image now uses an unsigned
  mask, so setting and clearing the high bit no longer depends on a signed
  shift with undefined behavior in C. The other bit planes retain their values.
- The Windows mouse wheel now zooms in both directions in `dynamicThreshold`,
  `interactiveSegment`, and `superpose`. The original callbacks passed a
  floating-point step count to `range()` under Python 3.
- Zooming out in those three windows now stops at the last scale that keeps
  both dimensions at least one pixel. This prevents a resize error on narrow
  images and lets the user zoom back in. In `superpose`, A zooms out on Windows
  and Space switches images.
- `image.show(at=(x, y))` now divides the vertical position by the image
  height, which fixes scrolling to the requested point on rectangular images.
- `mambaShell.Demo1()` now accepts Enter and q at its pauses on Python 3.
  The first Enter loads the bundled `demo.bmp` on Windows with the path
  preserved verbatim. The original command could interpret backslashes as
  escape sequences.

### Additions in Mamba Morphology

- `imageMb.save()` exports a depth-32 image to `.tif` or `.tiff` as a
  single-channel, unsigned 32-bit TIFF. External readers can now recover the
  full range from 0 to 4,294,967,295. Mamba can also reload legacy signed TIFF
  files without changing pixel bits. `Mamba2PIL()` retains Pillow mode `I`
  and its signed interpretation.
- Added a Russian user-guide supplement with examples of the corrected grid
  propagation, RGB stack loading, bit-plane insertion, TIFF export and Windows
  interface behavior.
- Added regression coverage for grid propagation, RGB stack loading,
  bit plane 31, the demo and display controls, and TIFF compatibility,
  including independent decoding with `tifffile`.
