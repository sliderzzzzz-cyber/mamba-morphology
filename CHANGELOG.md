# Changelog

## 2.1.0rc2 (in preparation)

### Fixes to behavior inherited from Mamba Image

- Saving a 32-bit image as TIFF previously marked its pixels as signed integers.
  External readers displayed values from `2**31` through `2**32 - 1` as negative.
  `imageMb.save()` now writes single-channel unsigned 32-bit TIFF for both
  `.tif` and `.tiff`, preserving the full range of pixel values.
  `Mamba2PIL()` retains Pillow mode `I` and its signed interpretation.

### Tests added by Mamba Morphology

- Added independent decoding with `tifffile` for the unsigned TIFF export,
  Mamba round trips for new and legacy TIFF files, and checks for the Pillow
  conversion at the signed/unsigned boundary.
