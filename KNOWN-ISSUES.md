# Mamba Morphology 2.1.0rc3 issue register

**Open TIFF risks.** A Deflate-compressed big-endian signed 32-bit image
can load with incorrect values and no warning ([KI-009](#ki-009)).
Big-endian unsigned 32-bit files can fail to open ([KI-007](#ki-007)).
Keep the original and verify the pixel values independently before measurement.

The table compares [RC2](https://github.com/sliderzzzzz-cyber/mamba-morphology/releases/tag/v2.1.0rc2)
with the unpublished [RC3 candidate](CHANGELOG.md#210rc3). Fixed entries
describe changes in the candidate source. See the build report for checks
on a specific distribution.

| ID | Affected operation or file | Origin | Severity | RC2 → RC3 |
| --- | --- | --- | --- | --- |
| [KI-001](#ki-001) | `ultimateBuildOpening` | Inherited | Medium | Open in RC2, [fixed in RC3](CHANGELOG.md#210rc3) |
| [KI-002](#ki-002) | `diameterLabelling` | Inherited | Medium | Open in RC2, [fixed in RC3](CHANGELOG.md#210rc3) |
| [KI-003](#ki-003) | Standard viewer zoom | Inherited | Medium | Open in RC2, [fixed in RC3](CHANGELOG.md#210rc3) |
| [KI-004](#ki-004) | Initial zoom in interactive dialogs | Inherited | Low | Open in RC2, [fixed in RC3](CHANGELOG.md#210rc3) |
| [KI-005](#ki-005) | Missing guide in the source distribution | Introduced | Low | Open in RC2, [fixed in RC3](CHANGELOG.md#210rc3) |
| [KI-006](#ki-006) | `feretDiameterLabelling` connectivity | Inherited behavior | Unrated | RC2 question [clarified in RC3](CHANGELOG.md#210rc3), no defect confirmed |
| [KI-007](#ki-007) | Big-endian unsigned TIFF import | Under investigation | Unrated | Open in both, reproduced on generated files |
| [KI-008](#ki-008) | 32-bit labels saved as PNG | Inherited | High | Open in RC2, [fixed in RC3](CHANGELOG.md#210rc3) |
| [KI-009](#ki-009) | Deflate-compressed big-endian int32 TIFF import | External (Pillow) | High | Open in both, workaround available |

## How to read the table

- **Inherited** means the relevant behavior or implementation is present in
  [Mamba Image 2.0.2](https://github.com/nicolasBeucher/mamba-image/tree/31f605dbbf603c0103f8ae5d193e147947a3ff4a).
  Links to the original code use this baseline. The exact symptom can depend on Python or Pillow.
- **Introduced** means a change in Mamba Morphology created the problem.
- **Under investigation** means the cause or the expected behavior still needs confirmation.
- **Regression** is an additional label. Use it only when the same case worked
  in an identified earlier version. Record both the last working version and
  the first known failing version. No entry below has that evidence yet.

Severity describes the practical risk. High indicates potential silent loss of
stored data, medium indicates a measurement error or a failed operation, and
low indicates an inconvenience with a straightforward workaround.
Keep each ID when a fix ships and link it to the corresponding changelog entry.

## Measurement and connectivity

### KI-001

**Ultimate opening by reconstruction.** When `grid` differs from `DEFAULT_GRID`,
`ultimateBuildOpening` can change the residue or the size assigned to a structure.
The [original erosion and reconstruction](https://github.com/nicolasBeucher/mamba-image/blob/31f605dbbf603c0103f8ae5d193e147947a3ff4a/src/python/packages/mamba/residues.py#L249-L262)
use the requested structuring element and the global reconstruction grid respectively.
The same calls remain in RC1 and RC2. Use the [grid workaround](#grid-workaround) for those releases.

**Fixed in RC3 source.** Every erosion and reconstruction uses
the selected grid. Omitting `grid` uses the current default.

### KI-002

**Directional diameter.** With different explicit and default grids,
`diameterLabelling` may count boundary pixels in the wrong connected component.
The [original boundary calculation](https://github.com/nicolasBeucher/mamba-image/blob/31f605dbbf603c0103f8ae5d193e147947a3ff4a/src/python/packages/mamba/labellings.py#L111-L132)
uses the requested grid. The subsequent [component measurement](https://github.com/nicolasBeucher/mamba-image/blob/31f605dbbf603c0103f8ae5d193e147947a3ff4a/src/python/packages/mamba/labellings.py#L37-L57)
uses default connectivity. RC1 and RC2 retain both steps.

**Fixed in RC3 source.** `diameterLabelling` uses the selected
grid for boundary detection and component labelling on 1-, 8- and 32-bit
images. Omitting `grid` uses the current default. The published RC2 files
are unchanged.

### Grid workaround

In RC1 and RC2, match the global grid to the explicit argument during the call.
Save a grid constant because `setDefaultGrid` mutates the default object in place.
Use this only in a single thread or an isolated process. Record the grid with your results.

```python
import mamba

def measure_diameter(binary, direction, grid):
    previous = (mamba.SQUARE if mamba.DEFAULT_GRID == mamba.SQUARE
                else mamba.HEXAGONAL)
    result = mamba.imageMb(binary, 32)
    try:
        mamba.setDefaultGrid(grid)
        mamba.diameterLabelling(binary, result, direction, grid=grid)
    finally:
        mamba.setDefaultGrid(previous)
    return result
```

For KI-001 in RC1 and RC2, use the same `try` and `finally` pattern around
`mamba.ultimateBuildOpening(image, residue, sizes, grid=grid)`.
Allocate `residue` at the input depth and `sizes` at depth 32.

### KI-006

**Feret diameter.** The RC2 review raised a question about diagonal contacts.
The results agree with the connected-component definition. RC3 documents and tests
this behavior. The calculation and API are unchanged.

`feretDiameterLabelling` uses the current `DEFAULT_GRID` for connectivity and
has no `grid` argument. Binary background stays zero. In 8-bit and 32-bit
partitions, each connected region of equal value is a separate cell, including
regions with value zero. The horizontal and vertical labels count columns and
rows from the minimum through the maximum coordinate, inclusive.

For example, two isolated foreground pixels at `(20, 2)` and `(21, 3)` form
one particle on `SQUARE` and two on `HEXAGONAL`. Both pixels get 2 on each
axis on the first grid and 1 on the second. Move the pair down one row and
both grids give 2. Record the default grid with your measurements.

Serge Beucher's [Labelling Operators](https://www.researchgate.net/publication/281185482_Labelling_Operators_Programming_tricks_with_MAMBA)
describes the coordinate field and reconstruction in section 2.2.1 and the
annex. The [Mamba Image 2.0.2 implementation](https://github.com/nicolasBeucher/mamba-image/blob/31f605dbbf603c0103f8ae5d193e147947a3ff4a/src/python/packages/mamba/labellings.py#L134-L196)
uses `SQUARE` to generate coordinates. It leaves connectivity to `build` and
`dualBuild` for particles and to `cellsBuild` for partition cells.

## Windows display

### KI-003

**Standard viewer in RC2.** Zooming a 256 × 8 strip below 12.5% in `image.show()`
can request a 16 × 0 resize and trigger a Tk callback error. The
[original zoom check](https://github.com/nicolasBeucher/mamba-image/blob/31f605dbbf603c0103f8ae5d193e147947a3ff4a/src/python/packages/mambaDisplay/display2D.py#L314-L325)
tests the current width twice. The image data remain intact.
Press lowercase `z` to return to a valid scale. The RC2 lower limit applies
only to `dynamicThreshold`, `interactiveSegment` and `superpose`.

**Fixed in RC3 source.** The standard viewer keeps the current scale
and warns when the next zoom-out step would make either display dimension
zero. A 256 × 8 strip stops at 32 × 1 pixels (12.5%). The next zoom-in step
returns it to 64 × 2 pixels (25%).

### KI-004

**Initial scale in RC2.** Those three dialogs may open a 64 × 256 image at 400%
(256 × 1024). The [original sizing loop](https://github.com/nicolasBeucher/mamba-image/blob/31f605dbbf603c0103f8ae5d193e147947a3ff4a/src/python/packages/mambaDisplay/extra.py#L68-L81)
compares lists in width-first order, so a tall image can exceed the height limit.
Press `a` or scroll down to reduce the scale.

**Fixed in RC3 source.** All three dialogs check both dimensions
when choosing the initial scale. With the default bounds of 256 and 512
pixels, a 64 × 256 image opens at 200% (128 × 512 pixels). If the two bounds
cannot both be met at a power-of-two scale, the dialogs keep both dimensions
at least one pixel and stay within the maximum whenever possible.

**Space in `superpose`.** The [original display modes](https://github.com/nicolasBeucher/mamba-image/blob/31f605dbbf603c0103f8ae5d193e147947a3ff4a/src/python/packages/mambaDisplay/extra.py#L947-L995)
remain in use. Space switches two grayscale images. If either input is binary,
the overlay stays visible. RC2 corrected the Windows key binding. The tagged
guide described its visible effect too broadly.

## File formats

### KI-007

**Big-endian unsigned TIFF import.** An external big-endian (`MM`) unsigned
32-bit TIFF raised `UnidentifiedImageError` during RC2 review. The original
file was unavailable for retesting. Both the [original loader](https://github.com/nicolasBeucher/mamba-image/blob/31f605dbbf603c0103f8ae5d193e147947a3ff4a/src/python/packages/mamba/utils.py#L137-L158)
and Mamba Morphology call Pillow's `Image.open` before converting pixels.
The cause of the reported failure on that specific file remains unconfirmed.

We compared the RC2 Windows wheel and source at `5eb1986` on Windows x64
with CPython 3.13.18, tifffile 2026.11.16 and Pillow 11.1.0, 12.3.0 and
13.0.0. The input pair contained the same eight labels in single-channel,
uncompressed classic TIFFs (32-bit unsigned, black is zero). tifffile read
both byte orders exactly. All three Pillow versions gave the same results.

- **Little-endian (`II`).** `Image.open` and `load()` succeeded. Mode `I`
  displayed `0xffffffff` as −1 but preserved all bits. Both
  `imageMb(path, 32)` and `image.load(path)` at depth 32 recovered every
  unsigned value in the original rows, excluding alignment padding.
- **Big-endian (`MM`).** `Image.open` raised `UnidentifiedImageError` before
  Pillow returned an image. Neither `load()` nor Mamba's pixel conversion
  could run. This result applies to the tested files and versions.

**Workaround for a single 2D label map.** Keep the original file. Use the
optional tifffile package to write a separate little-endian copy, then
verify its type, shape and values before loading it. This copies pixels
only. It does not preserve calibration or other metadata.

```python
import numpy as np
import tifffile

labels = tifffile.imread("labels-mm.tif")
if labels.ndim != 2 or labels.dtype.name != "uint32":
    raise ValueError("Expected one 2D uint32 label map")
with open("labels-ii.tif", "xb") as out:
    tifffile.imwrite(out, labels, byteorder="<", photometric="minisblack",
                     compression=None, bigtiff=False, metadata=None)
copy = tifffile.imread("labels-ii.tif")
if copy.dtype.name != "uint32" or not np.array_equal(copy, labels):
    raise ValueError("TIFF conversion changed the label map")
```

All eight labels survived this conversion and both Mamba loading paths.
The RC2 Windows writer already uses `II`. The tested legacy signed Mamba
files retained their bits. See [KI-009](#ki-009) for compressed signed MM files.

### KI-008

**PNG export.** The [original save path](https://github.com/nicolasBeucher/mamba-image/blob/31f605dbbf603c0103f8ae5d193e147947a3ff4a/src/python/packages/mamba/base.py#L206-L220)
passes images to Pillow. RC2 still uses that path for PNG. In tests with
Pillow 11.1.0 and 12.3.0, 65,536 became 65,535 and 4,294,967,295 became zero.
Only 12.3.0 emitted a deprecation warning. Pillow 13.0.0 rejected mode `I`
even for small labels and could truncate an existing file before raising an error.

Use `image.save("labels.tif")` or `.tiff`. The RC2 Windows writer produces
little-endian, single-channel, unsigned classic TIFF. It does not write BigTIFF.
`Mamba2PIL()` retains the [original Pillow mode I](https://github.com/nicolasBeucher/mamba-image/blob/31f605dbbf603c0103f8ae5d193e147947a3ff4a/src/python/packages/mamba/utils.py#L161-L183).
The bits survive, but Pillow reads the high bit as a sign, so 4,294,967,295
appears as −1.

**Fixed in RC3 source.** For depth 32, `image.save("labels.png")`
writes a 16-bit grayscale PNG without scaling if every label is at most 65,535.
A larger label raises `ValueError` before Mamba opens the file or writes to a
named stream. The 2D viewer displays the error and suggests TIFF.
Calling `mamba.Mamba2PIL(image).save("labels.png")` bypasses this check
and still depends on Pillow's mode `I` encoder.

### KI-009

**Silent byte reversal in signed 32-bit TIFF import.** When reading a
big-endian (`MM`), single-channel `int32` TIFF with Deflate compression,
Pillow returned incorrect pixels without an error. Both `imageMb(path, 32)`
and `image.load(path)` at depth 32 received those values. For example,
`1` became `16777216` and `0x01020304` became `0x04030201`. This can change
label identities and invalidate measurements. Checking only zero and −1
misses the problem because reversing their bytes leaves them unchanged.

The error was visible in Pillow before Mamba converted the pixels. We
tested the RC2 Windows wheel on x64 with CPython 3.13.18. Reading the
same TIFF bytes from memory with Pillow 11.1.0, 12.3.0 and 13.0.0 preserved
only two of eight values. The uncompressed signed MM control and both
little-endian (`II`) controls preserved all eight in this test. [KI-007](#ki-007)
covers a separate failure to open unsigned MM files.

**Workaround for one 2D signed image.** Keep the original with its metadata.
Use the optional tifffile package to read the original directly and write
a new, uncompressed little-endian copy. Verify the signed values before
importing the copy. Re-saving an image already misread by Pillow cannot
recover the original values.

```python
import numpy as np
import tifffile

with tifffile.TiffFile("signed-mm.tif") as src:
    if len(src.pages) != 1 or src.pages[0].samplesperpixel != 1:
        raise ValueError("Expected one single-channel TIFF page")
    pixels = src.pages[0].asarray()
if pixels.ndim != 2 or pixels.dtype.name != "int32":
    raise ValueError("Expected a 2D int32 image")
with open("signed-ii.tif", "xb") as out:
    tifffile.imwrite(out, pixels, byteorder="<", compression=None,
                     photometric="minisblack", metadata=None)
check = tifffile.imread("signed-ii.tif")
if check.dtype.name != "int32" or not np.array_equal(check, pixels):
    raise ValueError("TIFF conversion changed the image")
```

This copies pixel values only. Mamba interprets the preserved bits as
unsigned labels at depth 32. For example, −1 becomes `4294967295`. For
signed measurements, retain the signed array for numerical analysis.

## Packaging and documentation

### KI-005

**Missing guide in the RC2 source distribution.** The fork added the
[supplement](https://github.com/sliderzzzzz-cyber/mamba-morphology/commit/59371d60f3c7d78bc5c26a3d40bdc7da3a0881ee)
and linked it from the [RC2 README](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/a045e585a77e76ba7038647253821223e2c123d0/README.md#L10).
The [RC2 source manifest](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/a045e585a77e76ba7038647253821223e2c123d0/MANIFEST.in) omitted the guide.
The published `mamba_morphology-2.1.0rc2.tar.gz` contains the README but
lacks `doc/mamba-morphology-guide.md`. Use the
[English supplement](https://github.com/sliderzzzzz-cyber/mamba-morphology/releases/download/v2.1.0rc2/USER-GUIDE.md)
or the [Russian supplement in the repository](doc/mamba-morphology-guide.md).

**Fixed in RC3 source.** New source distributions include
the [English supplement](doc/mamba-morphology-guide-en.md), the Russian
supplement, [installation instructions](INSTALL.md), [compatibility notes](doc/compatibility.md),
the original manual sources, the changelog and this register. The published
RC2 archive remains unchanged.

The review wheel targets Windows x64, standard CPython 3.13 and the x64 Microsoft
Visual C++ runtime. The display tools require Tk. The realtime extension is separate.

**Test coverage.** The fork's [partial-build tests](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/a045e585a77e76ba7038647253821223e2c123d0/test/testmamba/testGridPropagation.py)
check output but do not isolate the final reconstruction step.
The passing RC2 suite does not establish correctness for all grid combinations.
