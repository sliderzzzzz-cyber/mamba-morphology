# Mamba Morphology 2.1.0 | Supplement to the Mamba Image user manual

This supplement covers 2.1.0. The [original Mamba Image manual](mamba-um/mamba-um.tex) covers image types, grids and basic morphology. Read the [known issues](../KNOWN-ISSUES.md) before measuring connected components or exchanging label images.

## Choosing a grid for reconstruction and segmentation

The grid determines which pixels are neighbors. In this example two bright pixels touch diagonally. A binary marker selects the first pixel. The value at the second pixel tells us whether reconstruction reached it.

```python
import mamba

image = mamba.imageMb(64, 8, 8)
marker = mamba.imageMb(image, 1)
result = mamba.imageMb(image)
image.setPixel(255, (20, 4))
image.setPixel(255, (21, 5))
marker.setPixel(1, (20, 4))

mamba.maxPartialBuild(image, marker, result, grid=mamba.SQUARE)
assert result.getPixel((21, 5)) == 255
mamba.maxPartialBuild(image, marker, result, grid=mamba.HEXAGONAL)
assert result.getPixel((21, 5)) == 0
```

The square grid connects these two pixels. The hexagonal grid leaves them separate in this row arrangement. `maxPartialBuild` and `minPartialBuild` now use the supplied grid through the last reconstruction step. The same applies to `maxPartialBuild3D` and `minPartialBuild3D` with a 3D grid. Omitting `grid` selects the current default.

For Beucher's hierarchical segmentation, use the same grid when computing a valued watershed with `valuedWatershed` and when calling `waterfalls`. The latter takes a watershed image, fills an output image and returns the number of levels. The grid corrections in `hierarchy` and `hierarchicalLevel` also affect `enhancedWaterfalls` and `segmentByP`. In `multiplePoints` the chosen neighborhood now applies to skeleton endpoint detection.

With the 2.1.0 [KI-001 fix](../KNOWN-ISSUES.md#ki-001), `ultimateBuildOpening(image, residue, sizes, grid=mamba.SQUARE)` uses the square grid for erosion and reconstruction at every iteration. Pass `mamba.HEXAGONAL` for hexagonal connectivity or omit `grid` to use the current default. Allocate `residue` at the input depth and `sizes` at depth 32.

With the 2.1.0 [KI-002 fix](../KNOWN-ISSUES.md#ki-002), `diameterLabelling` uses the same grid to find directional boundary pixels and to group them by component. For the two pixels above, `diameters = mamba.imageMb(image, 32)` followed by `mamba.diameterLabelling(image, diameters, 1, grid=mamba.SQUARE)` gives 2 at both pixels. With `grid=mamba.HEXAGONAL` each pixel forms its own component and gets 1. The background stays zero on both grids.

On 1-, 8- and 32-bit inputs, `diameterLabelling`, `measureLabelling` and `partitionLabel` use the current default when you omit `grid`. You can pass `grid` by name to all three functions.

**Feret diameters ([KI-006](../KNOWN-ISSUES.md#ki-006)).** In 2.1.0, `feretDiameterLabelling(image, diameters, "horizontal")` uses the current default grid to find connected components. There is no `grid` argument. The two bright pixels above each get 2 on `SQUARE` and 1 on `HEXAGONAL`. The same holds for `"vertical"` in this example.

Width and height include both end pixels. The 8-bit image above is a partition, so its zero-valued cell also gets a width of 64 and a height of 8. On a binary image the background stays zero. The separate function `computeFeretDiameters` measures the whole binary set and uses coordinate differences without adding one.

## Loading RGB slices into a 3D stack

`image3DMb(path, 8, rgbfilter=(1, 0, 0))` takes the red channel from each RGB slice. Specifying depth 8 gives the same result as using the default depth. Omit `rgbfilter` to use the usual luminance conversion.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
import mamba3D

with TemporaryDirectory() as folder:
    for z, color in enumerate([(100, 150, 200), (20, 80, 40)], start=1):
        Image.new("RGB", (64, 4), color).save(Path(folder) / f"{z}.png")
    red = mamba3D.image3DMb(folder, 8, rgbfilter=(1, 0, 0))
    assert [red.getPixel((0, 0, z)) for z in range(2)] == [100, 20]
```

Mamba loads numerically named files in numerical order. The first slice has coordinate `z=0`.

## Writing the high bit of a 32-bit image

`copyBitPlane(mask, 31, image)` copies each binary mask pixel into the high bit of the corresponding 32-bit pixel. A one sets the bit and a zero clears it. The lower 31 bits stay unchanged.

```python
import mamba

image = mamba.imageMb(64, 2, 32)
mask = mamba.imageMb(image, 1)
image.setPixel(5, (0, 0))
mask.setPixel(1, (0, 0))
mamba.copyBitPlane(mask, 31, image)
assert image.getPixel((0, 0)) == 0x80000005
mask.reset()
mamba.copyBitPlane(mask, 31, image)
assert image.getPixel((0, 0)) == 5
```

The C implementation now computes the high-bit mask with an unsigned shift. The Python call signature is unchanged.

## Exporting uint32 labels to TIFF

Use `image.save("labels.tif")` to exchange 32-bit label maps. Both `.tif` and `.tiff` are recognized regardless of case. Mamba writes a single unsigned channel using the dimensions returned by `getSize()`. It ignores palettes at depth 32. For an independent check, install `tifffile` in the same environment with `python -m pip install tifffile`. The writer itself does not require this package.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

import mamba
import tifffile

image = mamba.imageMb(64, 2, 32)
values = [0, 2**31 - 1, 2**31, 2**32 - 1]
for x, value in enumerate(values):
    image.setPixel(value, (x, 1))

with TemporaryDirectory() as folder:
    path = Path(folder) / "labels.tif"
    image.save(path)
    pixels = tifffile.imread(path)
    assert pixels.dtype.name == "uint32"
    assert pixels[1, :4].tolist() == values
```

For Pillow operations, `mamba.Mamba2PIL(image)` returns mode `I`. All 32 bits survive, but Pillow interprets the high bit as a sign. For the last label above, `getpixel((3, 1))` returns −1. Calling `mamba.Mamba2PIL(image).save(path)` uses Pillow's TIFF conventions. The tested Mamba TIFFs preserved all label bits.

**Import warning.** Big-endian unsigned TIFFs may fail to open ([KI-007](../KNOWN-ISSUES.md#ki-007)). For Deflate-compressed big-endian signed 32-bit TIFFs, the decoder may silently reverse pixel bytes ([KI-009](../KNOWN-ISSUES.md#ki-009)). Keep the original and verify values before measurement.

## Saving labels as PNG

With the 2.1.0 [KI-008 fix](../KNOWN-ISSUES.md#ki-008), a 32-bit Mamba image can be saved as a 16-bit grayscale PNG if every value is in the range 0–65,535. Mamba preserves each number without scaling. Even a map containing only zeros and ones uses 16 bits per pixel.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

import mamba
from PIL import Image

labels = mamba.imageMb(64, 2, 32)
values = [0, 255, 256, 65535]
for x, value in enumerate(values):
    labels.setPixel(value, (x, 0))

with TemporaryDirectory() as folder:
    path = Path(folder) / "labels.png"
    labels.save(path)
    with Image.open(path) as saved:
        assert [saved.getpixel((x, 0)) for x in range(4)] == values
```

A single value of 65,536 or more raises `ValueError` before Mamba creates or overwrites the file. The 2D viewer shows the same error. Choose `.tif` or `.tiff` explicitly to preserve the full range. The check also applies to named streams such as an open binary file with a `.PnG` extension. Opening a file with `"wb"` yourself truncates it before Mamba can check the labels.

**Saving directly with Pillow.** `mamba.Mamba2PIL(labels).save("labels.png")` bypasses Mamba's check. Depending on the Pillow version, mode `I` can lead to clipped values or a save error.

## Zoom, scrolling and the shell demo on Windows

**Initial scale in interactive dialogs.** With the 2.1.0 [KI-004 fix](../KNOWN-ISSUES.md#ki-004), `dynamicThreshold`, `interactiveSegment` and `superpose` choose a power-of-two scale using both dimensions. With the default bounds of 256 and 512 pixels, a 64 × 256 image opens at 200% (128 × 512 pixels), and a 256 × 8 strip opens at 200% (512 × 16 pixels). The maximum takes priority over the minimum when the bounds conflict, provided both displayed sides remain at least one pixel.

**Interactive windows.** In `dynamicThreshold`, `interactiveSegment` and `superpose`, scroll down or press lowercase `a` to zoom out. Scroll up or press `z` to zoom in. One step from 100% gives 75% or 125%. If either dimension would round down to zero, the window keeps the previous scale. A 256 × 8 strip stops at 32 × 1 pixels (12.5%, shown as 12%). Zooming in once gives 64 × 2 pixels (25%). In `superpose`, Space toggles between two grayscale inputs. Binary overlays keep the same combined view.

**Standard viewer.** Starting with the 2.1.0 [KI-003 fix](../KNOWN-ISSUES.md#ki-003), scrolling down or pressing lowercase `a` in `image.show()` stops at the last scale that keeps both display dimensions at least one pixel. A 256 × 8 strip stops at 32 × 1 pixels (12.5%, shown as 12%). Another zoom-out attempt displays “Cannot zoom out limit reached”. Press `z` or scroll up once to return to 64 × 2 pixels (25%). The context menu offers 100% and 200%.

**Positioning the viewer.** For a 512 × 256 image, `image.show(zoom=4, at=(128, 128))` requests horizontal and vertical scroll fractions of ¼ and ½ respectively. Window size and the available scroll range affect the visible position.

**Mamba Shell.** Run `import mambaShell` and then `mambaShell.Demo1()`. Press Enter at the first prompt. The demo loads the bundled `demo.bmp` into `im1` and pauses again. Type `q` and press Enter to quit. Mamba Image inserted a Windows path into a Python command where backslashes could be read as escape sequences. Mamba Morphology escapes the path when constructing the command. A regression test checks that the loader receives the original path and the next pause accepts `q`.

## Limitations for quantitative work

The [issue register](../KNOWN-ISSUES.md) separates open issues from fixes.
Before measuring a dense binary mask or highly fragmented partition,
avoid the affected labelling paths, including indirect calls from
measurement operators. This applies to 3D labelling and, in the published
2.1.0, to 2D labelling, since fixed on `master`. Use an independently validated component
implementation with the same connectivity. The final count is not a
memory-safety check ([KI-010](../KNOWN-ISSUES.md#ki-010),
[KI-011](../KNOWN-ISSUES.md#ki-011)). Limit repeated 8-/32-bit 3D
labelling batches and restart the worker; convert the entire volume,
not individual slices, and copy pixels without replacing slice objects
([KI-012](../KNOWN-ISSUES.md#ki-012), [KI-013](../KNOWN-ISSUES.md#ki-013)).

Load label maps and stacks at explicit depth 32 into fresh objects.
Save every whole stack to a new empty directory; check the original
extent, numbering, shape, depth, length and values independently before
replacing earlier data. Repeat a failed series in a new directory.
Use a new compatible output file and validate it before replacement.
Beware stale upper bytes, mixed slices, unsupported formats and TIFF
byte order/compression ([KI-014](../KNOWN-ISSUES.md#ki-014),
[KI-015](../KNOWN-ISSUES.md#ki-015), [KI-024](../KNOWN-ISSUES.md#ki-024),
[KI-007](../KNOWN-ISSUES.md#ki-007), [KI-009](../KNOWN-ISSUES.md#ki-009),
[KI-023](../KNOWN-ISSUES.md#ki-023)). Upstream TIFF fixes do not verify
a released Pillow build; keep originals and verify converted copies.

Keep label/measurement inputs separate from outputs, and watershed
relief separate from its input/output marker image. Saturated reliefs
and upper-range full 32-bit flooding may not finish; monitor isolated
runs and discard incomplete results. Rescaling is not guaranteed to
preserve segmentation ([KI-016](../KNOWN-ISSUES.md#ki-016),
[KI-017](../KNOWN-ISSUES.md#ki-017), [KI-018](../KNOWN-ISSUES.md#ki-018)).
Check [shift fill](../KNOWN-ISSUES.md#ki-019) and
[real multiplication](../KNOWN-ISSUES.md#ki-022) before measuring shapes.

**Cell distances.** [KI-020](../KNOWN-ISSUES.md#ki-020) affects the zero
background even in 8-bit partitions. Large 32-bit IDs can also lose
interior distances. Compute `computeDistance` separately on each nonzero
cell mask using the same grid and edge rule. Copy only cell pixels into
a zeroed result.

**Dodecagons.** At size 2 use the ordinary operator
([KI-021](../KNOWN-ISSUES.md#ki-021)). At the frame edge even the ordinary
operator can lose pixels. Extend the field with the chosen exterior,
preserve row parity, then crop once and compare full masks with a wider
margin ([KI-025](../KNOWN-ISSUES.md#ki-025)). Flag objects whose exterior
is unknown. [FCC boundaries in 3D](../KNOWN-ISSUES.md#ki-026) need a
separate check.

**Watershed lines.** Separate distinct marker IDs on the chosen grid.
Touching binary seeds can merge before flooding. On plateaux, compare
aligned line masks, areas and orientations after reflection or
transposition on SQUARE. Equal basin counts can hide changes in area.
See [marker and symmetry checks](../KNOWN-ISSUES.md#touching-markers-and-plateau-symmetry).

On SQUARE, do not subtract `computeConnectivityNumber` from
`computeComponentsNumber` to count holes. The two functions can treat
diagonal contacts differently. For 8-connected objects, count 4-connected
background regions that do not touch the frame
([KI-027](../KNOWN-ISSUES.md#ki-027)).

**Distances.** For `geodesicDistance`, use a symmetric neighborhood including the center. Each mask component must contain a pixel outside the input set. Otherwise watch for [fixed points](../KNOWN-ISSUES.md#ki-029) or [cycles](../KNOWN-ISSUES.md#ki-030). Reject full masks before computing [isotropic distance](../KNOWN-ISSUES.md#ki-052) with `FILLED`.

**Skeletons.** For a known zero exterior, pad with zeros preserving row parity before calling [binarySkeletonByOpening](../KNOWN-ISSUES.md#ki-031) with `EMPTY`. Crop both outputs and verify reconstruction. A center code equals the number of elementary dilations plus one. A singleton has code 1. For grayscale skeletons the first map stores maximum residual thickness.

**Hierarchies.** At height 3 and gain 2 the local [comparison](../KNOWN-ISSUES.md#ki-032) accepts 5 and rejects 6 before gap repair. Save each iteration mask for [segmentByP](../KNOWN-ISSUES.md#ki-033). Thresholds of the sum form nested sets but cannot date a returning contour. Check [example limitations](../KNOWN-ISSUES.md#additional-findings-since-210) before adapting Git scripts.
