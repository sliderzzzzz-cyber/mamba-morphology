# Mamba Morphology 2.1.0 issue register

**Important limitations for quantitative work.** [2D labelling](#ki-010)
and [3D labelling](#ki-011) may give incorrect labels and corrupt native
memory on dense inputs. Avoid these paths, including indirect measurement
calls, for dense masks or highly fragmented partitions. A final component
count cannot protect against earlier out-of-bounds writes. [Repeated 3D
labelling](#ki-012) can leak memory; [slice mutation](#ki-013) can invalidate
C pointers. [Stack reuse](#ki-014), [reloading](#ki-015) and [failed
writes](#ki-024) can mix or destroy data. [Saturated reliefs](#ki-016)
and [full-range watershed](#ki-017) can prevent completion. Keep originals,
use fresh outputs, and verify values and geometry independently.

**Open TIFF risks.** A Deflate-compressed big-endian signed 32-bit image
can load with incorrect values and no warning ([KI-009](#ki-009)).
Big-endian unsigned 32-bit files can fail to open ([KI-007](#ki-007)).
A separate [disk-read failure](#ki-023) was observed in one environment.
Keep the original and verify the pixel values independently before measurement.

The table compares [RC2](https://github.com/sliderzzzzz-cyber/mamba-morphology/releases/tag/v2.1.0rc2)
with [2.1.0](CHANGELOG.md#210), incorporating the unpublished internal RC3
review candidate. KI-010 through KI-028 are open findings documented during
and after the RC3 review. Fixed entries describe changes in the 2.1.0 source,
first tested in RC3; the build report for each exact distribution is separate.

| ID | Affected operation or file | Origin | Severity | RC2 / 2.1.0 |
| --- | --- | --- | --- | --- |
| [KI-001](#ki-001) | `ultimateBuildOpening` | Inherited | Medium | Open in RC2, [fixed in 2.1.0 source](CHANGELOG.md#210) |
| [KI-002](#ki-002) | `diameterLabelling` | Inherited | Medium | Open in RC2, [fixed in 2.1.0 source](CHANGELOG.md#210) |
| [KI-003](#ki-003) | Standard viewer zoom | Inherited | Medium | Open in RC2, [fixed in 2.1.0 source](CHANGELOG.md#210) |
| [KI-004](#ki-004) | Initial zoom in interactive dialogs | Inherited | Low | Open in RC2, [fixed in 2.1.0 source](CHANGELOG.md#210) |
| [KI-005](#ki-005) | Missing guide in the source distribution | Introduced | Low | Open in RC2, [fixed in 2.1.0 source](CHANGELOG.md#210) |
| [KI-006](#ki-006) | `feretDiameterLabelling` connectivity | Inherited behavior | Unrated | RC2 question [clarified in 2.1.0](CHANGELOG.md#210), no defect confirmed |
| [KI-007](#ki-007) | Big-endian unsigned TIFF import | External (generated files); original file under investigation | Unrated | Open in both; upstream report closed |
| [KI-008](#ki-008) | 32-bit labels saved as PNG | Inherited | High | Open in RC2, [fixed in 2.1.0 source](CHANGELOG.md#210) |
| [KI-009](#ki-009) | Deflate-compressed big-endian int32 TIFF import | External (Pillow) | High | Open in both; upstream report closed, workaround available |
| [KI-010](#ki-010) | label (2D; 1/8/32-bit) | Inherited | High | RC3 confirmed; open |
| [KI-011](#ki-011) | label3D (8/32-bit) | Inherited | High | RC3 confirmed; open |
| [KI-012](#ki-012) | label3D (8/32-bit memory leak) | Inherited | High | RC3 confirmed; open |
| [KI-013](#ki-013) | image3DMb slice conversion/replacement | Inherited | High | RC3 mechanism confirmed; open |
| [KI-014](#ki-014) | image3DMb.save/load | Inherited | High | RC3 confirmed; open |
| [KI-015](#ki-015) | imageMb.load (8 to 32 bits) | Inherited | High | RC3 confirmed; open |
| [KI-016](#ki-016) | hierarchical segmentation at 255 | Inherited | High | RC3 confirmed; open |
| [KI-017](#ki-017) | watershedSegment (32-bit full flooding) | Inherited | High | RC3 confirmed; open |
| [KI-018](#ki-018) | label / areaLabelling (aliased buffers) | Inherited | High | RC3 confirmed; open |
| [KI-019](#ki-019) | shift (32-bit row fill) | Inherited | High | RC3 confirmed; open |
| [KI-020](#ki-020) | cellsComputeDistance (8/32-bit background and large IDs) | Inherited | High | RC3 confirmed; open |
| [KI-021](#ki-021) | largeDodecagonalDilate/Erode (size 2) | Inherited | High | RC3 confirmed; open |
| [KI-022](#ki-022) | mulRealConst | Inherited | Medium | RC3 confirmed; open |
| [KI-023](#ki-023) | Deflate 32-bit TIFF disk read | Under investigation | High | RC3 environment-specific symptom; open |
| [KI-024](#ki-024) | imageMb.save (unsupported JPEG/BMP) | External + unprotected inherited save path | High | RC3 confirmed; open |
| [KI-025](#ki-025) | Ordinary and accelerated dodecagons (frame edge) | Inherited | Medium | RC3 discrepancy confirmed; open |
| [KI-026](#ki-026) | largeLinearDilate3D/Erode3D (FCC edge) | Inherited | Medium | RC3 discrepancy confirmed; open |
| [KI-027](#ki-027) | `computeConnectivityNumber` (SQUARE) | Inherited | High | RC3 confirmed, open |
| [KI-028](#ki-028) | DOS and mixed line endings in tracked files | Inherited | Low | Confirmed in source, open |

## How to read the table

- **Inherited** means the relevant behavior or implementation is present in
  [Mamba Image 2.0.2](https://github.com/nicolasBeucher/mamba-image/tree/31f605dbbf603c0103f8ae5d193e147947a3ff4a).
  Links to the original code use this baseline. The exact symptom can depend on Python or Pillow.
- **External** identifies behavior in a dependency; it does not exclude a
  downstream exposure or missing protection. An upstream fix is not a verified
  fix in a released dependency or in Mamba Morphology.
- **Introduced** means a change in Mamba Morphology created the problem.
- **Under investigation** means the cause or the expected behavior still needs confirmation.
- **Regression** is an additional label. Use it only when the same case worked
  in an identified earlier version. Record both the last working version and
  the first known failing version. No entry below has that evidence yet.

Severity describes practical risk. High includes potential native memory corruption,
unsafe or silently wrong measurements, data loss, and failure to complete critical
processing. Medium covers more limited measurement discrepancies or failed
operations; low indicates an inconvenience with a straightforward workaround.
Keep each ID when a fix ships and link it to the corresponding changelog entry.

## Measurement and connectivity

### KI-001

**Scope and confidence:** Mamba Image 2.0.2 and RC1/RC2; high confidence from source and regression tests; medium severity. Expected consistent requested-grid reconstruction. Final-distribution acceptance remains pending.

**Ultimate opening by reconstruction.** When `grid` differs from `DEFAULT_GRID`,
`ultimateBuildOpening` can change the residue or the size assigned to a structure.
The [original erosion and reconstruction](https://github.com/nicolasBeucher/mamba-image/blob/31f605dbbf603c0103f8ae5d193e147947a3ff4a/src/python/packages/mamba/residues.py#L249-L262)
use the requested structuring element and the global reconstruction grid respectively.
The same calls remain in RC1 and RC2. Use the [grid workaround](#grid-workaround) for those releases.

**Fixed in 2.1.0 source (first tested in RC3).** Every erosion and reconstruction uses
the selected grid. Omitting `grid` uses the current default.

### KI-002

**Scope and confidence:** Mamba Image 2.0.2 and RC1/RC2; high confidence from source and regression tests; medium severity. Expected one consistent connectivity for the requested grid. Final-distribution acceptance remains pending.

**Directional diameter.** With different explicit and default grids,
`diameterLabelling` may count boundary pixels in the wrong connected component.
The [original boundary calculation](https://github.com/nicolasBeucher/mamba-image/blob/31f605dbbf603c0103f8ae5d193e147947a3ff4a/src/python/packages/mamba/labellings.py#L111-L132)
uses the requested grid. The subsequent [component measurement](https://github.com/nicolasBeucher/mamba-image/blob/31f605dbbf603c0103f8ae5d193e147947a3ff4a/src/python/packages/mamba/labellings.py#L37-L57)
uses default connectivity. RC1 and RC2 retain both steps.

**Fixed in 2.1.0 source (first tested in RC3).** `diameterLabelling` uses the selected
grid for boundary detection and component labelling on 1-, 8- and 32-bit
images. Omitting `grid` uses the current default. The published RC2 files
are unchanged.

In Serge Beucher's [Labelling Operators](https://www.researchgate.net/publication/281185482_Labelling_Operators_Programming_tricks_with_MAMBA)
(pp. 3–7), directional intersections are counted per component. The
direction and the component grouping must use consistent connectivity.
An integer intersection count does not include the metric scale factor
used by `computeDiameter`.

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

**Scope and confidence:** Mamba Image 2.0.2 and RC2 and 2.1.0 behavior; high confidence in tested connectivity, no confirmed defect and no severity rating. Expected connected-cell extents; no workaround needed beyond recording the default grid.

**Feret diameter.** The RC2 review raised a question about diagonal contacts.
The results agree with the connected-component definition. 2.1.0 documents and tests (first clarified in RC3)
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

**Scope and confidence:** Mamba Image 2.0.2 mechanism and RC2 reproduction; medium severity, high confidence. Expected a valid nonzero display size. Final manual Tk acceptance remains pending.

**Standard viewer in RC2.** Zooming a 256 × 8 strip below 12.5% in `image.show()`
can request a 16 × 0 resize and trigger a Tk callback error. The
[original zoom check](https://github.com/nicolasBeucher/mamba-image/blob/31f605dbbf603c0103f8ae5d193e147947a3ff4a/src/python/packages/mambaDisplay/display2D.py#L314-L325)
tests the current width twice. The image data remain intact.
Press lowercase `z` to return to a valid scale. The RC2 lower limit applies
only to `dynamicThreshold`, `interactiveSegment` and `superpose`.

**Fixed in 2.1.0 source (first tested in RC3).** The standard viewer keeps the current scale
and warns when the next zoom-out step would make either display dimension
zero. A 256 × 8 strip stops at 32 × 1 pixels (12.5%). The next zoom-in step
returns it to 64 × 2 pixels (25%).

### KI-004

**Scope and confidence:** Mamba Image 2.0.2 mechanism and RC2 reproduction; low severity, high confidence. Expected the initial scale to respect both dimensions. Final manual Tk acceptance remains pending.

**Initial scale in RC2.** Those three dialogs may open a 64 × 256 image at 400%
(256 × 1024). The [original sizing loop](https://github.com/nicolasBeucher/mamba-image/blob/31f605dbbf603c0103f8ae5d193e147947a3ff4a/src/python/packages/mambaDisplay/extra.py#L68-L81)
compares lists in width-first order, so a tall image can exceed the height limit.
Press `a` or scroll down to reduce the scale.

**Fixed in 2.1.0 source (first tested in RC3).** All three dialogs check both dimensions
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

**Scope and confidence:** RC2 wheel and generated TIFFs at source 5eb1986, with the three tested Pillow releases; 2.1.0 retains the affected read path tested in RC3. High confidence for generated files, unresolved original-file cause; severity unrated for that report. Expected identical bits for both byte orders. Open downstream; upstream issue closed.

**Big-endian unsigned TIFF import.** An external big-endian (`MM`) unsigned
32-bit TIFF raised `UnidentifiedImageError` during RC2 review. The original
file was unavailable for retesting. Both the [original loader](https://github.com/nicolasBeucher/mamba-image/blob/31f605dbbf603c0103f8ae5d193e147947a3ff4a/src/python/packages/mamba/utils.py#L137-L158)
and Mamba Morphology call Pillow's `Image.open` before converting pixels.
The cause of the reported failure on that specific file remains unconfirmed.
The generated-file case was traced to Pillow and reported as
[Pillow #10898](https://github.com/python-pillow/Pillow/issues/10898).
The issue was closed as completed on 18 December 2026 in
[PR #10901](https://github.com/python-pillow/Pillow/pull/10901).
A released Pillow build containing the fix has not yet been accepted for
Mamba Morphology. Keep the workaround for the affected builds.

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

**Scope and confidence:** original save mechanism and RC2 with tested Pillow versions; high severity, high confidence. Expected exact supported values or rejection before writing. Fixed in 2.1.0 source; final package acceptance is separate.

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

**Fixed in 2.1.0 source (first tested in RC3).** For depth 32, `image.save("labels.png")`
writes a 16-bit grayscale PNG without scaling if every label is at most 65,535.
A larger label raises `ValueError` before Mamba opens the file or writes to a
named stream. The 2D viewer displays the error and suggests TIFF.
Calling `mamba.Mamba2PIL(image).save("labels.png")` bypasses this check
and still depends on Pillow's mode `I` encoder.

### KI-009

**Scope and confidence:** RC2 wheel with tested Pillow releases, 2.1.0 retains the read path tested in RC3; external, high severity and high confidence for the generated files. Expected identical signed values before Mamba conversion irrespective of compression or byte order. Open downstream; upstream issue closed.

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
[Pillow #10897](https://github.com/python-pillow/Pillow/issues/10897)
was closed as completed on 18 December 2026 in
[PR #10899](https://github.com/python-pillow/Pillow/pull/10899).
This is an upstream fix, not confirmation of a released Pillow build or
of resolution of [KI-023](#ki-023). Keep the workaround for affected builds.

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

**Scope and confidence:** RC2 source distribution, introduced by the fork; low severity, high confidence. Expected all linked guide files in the archive. Recheck the final source distribution.

**Missing guide in the RC2 source distribution.** The fork added the
[supplement](https://github.com/sliderzzzzz-cyber/mamba-morphology/commit/59371d60f3c7d78bc5c26a3d40bdc7da3a0881ee)
and linked it from the [RC2 README](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/a045e585a77e76ba7038647253821223e2c123d0/README.md#L10).
The [RC2 source manifest](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/a045e585a77e76ba7038647253821223e2c123d0/MANIFEST.in) omitted the guide.
The published `mamba_morphology-2.1.0rc2.tar.gz` contains the README but
lacks `doc/mamba-morphology-guide.md`. Use the
[English supplement](https://github.com/sliderzzzzz-cyber/mamba-morphology/releases/download/v2.1.0rc2/USER-GUIDE.md)
or the [Russian supplement in the repository](doc/mamba-morphology-guide.md).

**Fixed in 2.1.0 source (first tested in RC3).** New source distributions include
the [English supplement](doc/mamba-morphology-guide-en.md), the Russian
supplement, [installation instructions](INSTALL.md), [compatibility notes](doc/compatibility.md),
the original manual sources, the changelog and this register. The published
RC2 archive remains unchanged.

The review wheel targets Windows x64, standard CPython 3.13 and the x64 Microsoft
Visual C++ runtime. The display tools require Tk. The realtime extension is separate.

**Test coverage.** The fork's [partial-build tests](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/a045e585a77e76ba7038647253821223e2c123d0/test/testmamba/testGridPropagation.py)
check output but do not isolate the final reconstruction step.
The passing RC2 suite does not establish correctness for all grid combinations.


## Findings documented after RC3 review

The following findings refer to the internally reviewed RC3 source
[bcfb55a](https://github.com/sliderzzzzz-cyber/mamba-morphology/commit/bcfb55a40842ea5d7873e4675aff946dff7b1386).
For entries marked inherited, the cited implementation mechanism is present
in Mamba Image 2.0.2 (31f605d) and retained in 2.1.0, including the intervening
RC1/RC2 source; this is not a claim that every symptom was run on every
released wheel. Observations below refer to the RC3 review unless stated
otherwise. The reviewed Windows x64 wheel used CPython 3.13.18 and
Pillow 13.0.0. Source comparison, independent reference results and
review observations are distinguished from new release acceptance tests.
No regression boundary or fix for these findings has been established.
Workarounds marked precautions avoid the affected operation but are not
a certified fix.

### KI-010

**2D labelling capacity.** High severity; inherited; high confidence
(code and reviewer data); open. `label` on binary masks or 8-/32-bit
partitions should assign one valid distinct label per connected component
and preserve memory. For N pixels, the binary `MB_Labelb.c` allocates N/4
entries for EQ and CEQ; `MB_Label8.c` and `MB_Label32.c` allocate N.
Temporary labels start at 1, so index equal to capacity is already
out of bounds. HEXAGONAL masks can exceed N/4 isolated components.
On SQUARE, a 64 by 4 binary boundary case returned 63 instead of 64
in ten of ten reviewer runs; a dense 64 by 64 HEXAGONAL control
with 1,376 isolated components versus capacity 1,024 terminated
abnormally in all three runs. Wrong identities, areas and native memory
corruption are possible, including through measurements calling label.

**Precaution:** avoid this path for dense masks and fragmented partitions;
use an independently validated connected-component implementation with
the same connectivity. Neither switching grids nor inspecting the final
number of labels is a memory-safety guarantee: intermediate labels also
matter. No verified safe general density threshold is available.

### KI-011

**3D labelling capacity.** High severity; inherited; high confidence
(code and reviewer data); open. `label3D` on 8-/32-bit partitions can
index past an N-entry EQ/CEQ table in `MB3D_Label8.c` and
`MB3D_Label32.c` when N voxels require N temporary labels (numbering
starts at 1). A 1,024-isolated-voxel case returned 1,023 or incorrect
identities rather than all components, for both CUBIC and FCC. The
capacity-minus-one control was correct. This risks memory corruption and
wrong volumes. The binary 3D path is not implicated by this finding.

**Precaution:** use a separately validated 3D component implementation;
validate CUBIC and FCC connectivity separately. No verified safe general
threshold; the final count cannot protect memory.

### KI-012

**Repeated 3D labelling leaks memory.** High severity; inherited; high
confidence (source and reviewer measurements); open. `MB3D_Label8.c`
and `MB3D_Label32.c` allocate CEQ twice, overwriting the first pointer.
All temporary storage should be reclaimed per call. About four bytes per
voxel are lost per call; a 64-cubed stack grew by 21,098,496 bytes over 20
calls. The binary control did not show that growth. Both 8- and 32-bit
volumes exhibited the leak. Long runs may exhaust
memory. **Precaution:** bound batches and restart a separate worker
between batches; this does not repair the leak.

### KI-013

**Slice and C stack consistency.** High severity; inherited; high
confidence in the mechanism, actual failure depends on memory state;
open. The C stack records slice pointers in `image3DMb` construction
(`base3D.py`, MB3D_Stack). Individual slice depth conversion or direct
replacement in `seq` can leave a stale pointer instead of a coherent 3D
image. Direct editing of seq is not a guaranteed API contract. Native
access to inconsistent storage may give incorrect results or fail.

**Precaution:** use the whole-volume `convert` method, which rebuilds
the C stack; copy pixels into existing same-depth slices instead of
replacing their objects. No guarantee for arbitrary slice replacement.

### KI-014

**Mixed stacks on save or load.** High severity; inherited; high
confidence (reproduced); open. `image3DMb.save` writes numbered slices
individually and `load` into an existing stack loads only the minimum of
file count and stack length (`base3D.py`). A complete replacement should
not silently include earlier experiment data. Saving three slices over
five and reloading yielded 10, 11, 12, 53, 54; partial writes and short
loads leave a mixed stack or stale tail. The short-series TIFF case
predates the fork's PNG guard; that guard can also interrupt a series.

**Precaution:** save each entire stack in a new empty directory; after a
failure restart the whole save in another new directory. Construct a fresh
volume to load, verify numbering, depth, shape, length and all slice values
before replacing previous data. Never assume a successful prefix is a volume.

### KI-015

**Stale upper bytes on load.** High severity; inherited; high confidence
(reproduced); open. `imageMb.load` uses MB_Convert
(`base.py`, C conversion path). Loading an 8-bit PNG containing 7
into an existing 32-bit image filled with 0xFF000000 produced 0xFF000007,
rather than 7: the low byte is inserted without clearing higher bytes.
This can silently change label identities and quantitative values.
**Workaround:** load into a fresh 32-bit image; if reusing a separate
working buffer, reset it before loading and verify the full 32-bit values.

### KI-016

**Saturated reliefs in hierarchical segmentation.** High severity;
inherited; high confidence in reproduced fixed-point states and source
loops; open. `hierarchicalLevel` and hierarchy drivers
(`waterfalls`, `enhancedWaterfalls`, `standardSegment`, `segmentByP`,
`generalSegment`; see `hierarchies.py`) should
progress to their documented termination. A 64 by 4 relief with a
vertical line of 255 at x=1 repeated its input at the next level; the
254 control gave an empty result. A constant 255 relief had no minima: the saturated addConst in
`extrema.py` leaves the reconstruction residue zero. The dual
zero-valued constant case also has missing maxima. Some drivers can therefore fail to finish, or generalSegment can
raise an error. This occurs even with matching grids; the grid fix is
not the cause. Infinite execution was not deliberately repeated.

**Precaution:** isolate processing, monitor time and repeated states, and
discard incomplete results. Rescaling may change the segmentation and
is not a verified equivalent workaround.

Serge Beucher's [Maxima and Minima](https://people.cmm.minesparis.psl.eu/users/beucher/publi/maxima-minima.pdf#page=2)
(pp. 2–3) explains the reconstruction from a relief raised by one.
At 255 the raised 8-bit value is unchanged. For the enhanced waterfalls,
standard and P algorithms, compare successive reconstructions as well
as testing for empty lines. The two tests answer different questions
([Unification of segmentation algorithms](https://people.cmm.minesparis.psl.eu/users/beucher/publi/Unified_Segmentation.pdf#page=2),
pp. 2–4).

### KI-017

**Full 32-bit watershed near the upper range.** High severity; inherited;
high confidence in the source arithmetic and reviewer timeout; open.
`watershedSegment` with full flooding (max_level=0) should finish
without unsigned range overflow. For processed relief levels in the
upper band, the last interval's upper limit can wrap in the inherited
32-bit watershed path (`MB_Watershed32.c`). A flat 0xFFFF0000 relief with two markers
exceeded 12 seconds; a control with a high value only at an initial
marker completed. This is not a claim about every image with a high
maximum. Incomplete segmentation or nontermination can result.

**Precaution:** avoid full flooding in that band; no verified equivalent
workaround. The related 3D and basin paths require separate checks.

Nicolas and Serge Beucher describe an earlier implementation using
slices in [Hierarchical Queues](https://people.cmm.minesparis.psl.eu/users/beucher/publi/HQ_algo_desc.pdf#page=19)
(pp. 19–20). Its range handling cannot establish the safety of the
current C implementation.

### KI-018

**Aliased input and output buffers.** High severity; inherited; high
confidence (label and areaLabelling reproduced); open. `label` and
`areaLabelling` may overwrite input needed later when the same 32-bit
image is passed as input and output. A single particle disappeared in
label; areas of three stripes changed from 80, 80, 96 to 256, 256, 256.
The [original manual](doc/mamba-um/mamba-um.tex) (§7.1) generally permits
in-place processing, so an operation that cannot support aliasing should reject it before mutation.
An alias-safe result cannot be assumed. The inherited implementation
clears or modifies destination storage before finishing input use.
**Workaround:** pass distinct input and output images. For watershed,
keep the relief separate from the marker image, whose documented role is
input/output; related alias cases still require separate testing.

### KI-019

**32-bit shift fill value.** High severity; inherited; high confidence
(reproduced); open. `shift` should fill newly exposed pixels with the
requested 32-bit value. `MB_Shift32.c` uses byte-wise MB_memset for whole
rows, so fill=5 yields 0x05050505 in those rows. This occurred on SQUARE
in directions 1, 2, 4, 5, 6 and 8. Incorrect labels can contaminate
measurements. **Workaround:** use zero fill if appropriate, or explicitly
set the exposed region by a mask; verify all filled pixels.

### KI-020

**Distances in partition cells.** High severity. Inherited, reproduced
on both grids with `edge=EMPTY` and open. Two independent problems
affect `cellsComputeDistance` in `partitions.py`.

- **Background (8 and 32 bits).** Even a completely zero image gives
  distance 1 everywhere. The last step adds 1 to every pixel.
- **Cell identity (32 bits).** The threshold 1 through 255 discards
  eroded interiors with higher IDs. In a 5 × 5 cell, changing the ID
  from 255 to 256 or 65536 changes the center distance from 3 to 1.
  The boundary stays at 1. Expanding the threshold alone leaves the
  background error intact.

Serge Beucher's [Basic Morphological Operators Applied On Partitions](https://people.cmm.minesparis.psl.eu/users/beucher/publi/Partitions.pdf#page=7)
(§3.4, pp. 7–8) adds the indicator of the original nonzero cells to
the distance computed from their eroded interiors. The [listing on p. 20](https://people.cmm.minesparis.psl.eu/users/beucher/publi/Partitions.pdf#page=20)
already contains both implementation choices above. The distinction
matters when averaging distances across a field containing background.

**Workaround.** Start with a zeroed 32-bit result. For each connected
nonzero cell, compute `computeDistance` on its binary mask using the same
grid and edge rule. Copy distances only inside that cell. Keep disconnected
cells separate even when they share an ID (§2.1). Never truncate IDs to
one byte. Observe [KI-010](#ki-010) if extracting cells by labelling.
The treatment of zero here is specific to distance. See [KI-006](#ki-006)
for Feret measurements.

### KI-021

**Accelerated dodecagonal morphology, size 2.** High severity;
inherited; high confidence (reproduced against independent geometry);
open. In `erodilLarge.py`, `largeDodecagonalDilate` and
`largeDodecagonalErode` at size 2 should match the ordinary dodecagonal
operators. Instead the point footprint (or removed footprint for
erosion) has 9 rather than 13 pixels; the measured axis ratio was
1.1055 rather than 1, biased along x. This distorts shape measurements.
Serge Beucher's [description of erosions and dilations](https://www.cmm.minesparis.psl.eu/~beucher/publi/Algorithmic%20description%20of%20erosions%20and%20dilations%20in%20Mamba.pdf#page=6)
(pp. 6–8, Table 2) gives an ordinary hexagon of size 0 and a conjugate
hexagon of size 1 here. The ordinary hexagon is too small to fill the
sparse conjugate footprint (see [KI-025](#ki-025), Fig. 12 of the cited
paper). Two size-1 passes do not define the size-2 reference.

**Workaround.** For size 2 use ordinary `dodecagonalDilate` or
`dodecagonalErode` on a sufficiently extended field. See [KI-025](#ki-025)
before measuring objects near a boundary.

### KI-022

**Precision of real multiplication.** Medium severity; inherited;
high confidence (reproduced); open. `mulRealConst` uses
int(v * 10**precision) in `arithmetic.py`; a coefficient specified
as 2.55 at precision=2 should retain its two decimal digits. The binary
floating-point product can truncate to 254 rather than 255, giving 254
for an input value of 100 where 255 is expected. Contour levels 1, 50, 20
can change the hierarchy map without changing its number of levels.
**Precaution:** compare with a decimal reference and test sensitivity of
the partition to the factor. No verified general exact workaround in
the operator.

Serge Beucher's [unification paper](https://people.cmm.minesparis.psl.eu/users/beucher/publi/Unified_Segmentation.pdf#page=4)
(pp. 4, 9 and 12) compares a scaled contour height with a hierarchy level.
The appendix truncates to two decimal places. A factor of 2.55 already
has two places. Losing a hundredth before the comparison can move the
selected boundaries even when the level count agrees.

### KI-023

**Deflate 32-bit TIFF disk-read failure.** High severity; under
investigation; high confidence in the reported environment-specific
symptom, low confidence in its cause; open. In a Windows RC3 environment
with Pillow 13.0.0, file-path reads of Deflate int32 II/MM and uint32 II
terminated the process with 0xC0000409, including Pillow-only reads.
uint32 MM instead raised an open error. Lossless reading should return
the original bits or a controlled exception. The symptom prevents
analysis and can interrupt processing; the exact codec/environment
cause and affected version range are not established. Separate from
KI-007 and KI-009, whose tests used controlled TIFF bytes.

**Precaution:** keep originals, use an independently decoded and verified
uncompressed II copy; test in a clean environment. This is not a
verified fix for the process failure.

### KI-024

**Existing file destroyed by failed save.** High severity; external
Pillow behavior plus the inherited unprotected downstream save path;
high confidence (reproduced); open. On RC3/Pillow 13.0.0, saving a
32-bit image to an existing JPEG or BMP truncated the file before
Pillow rejected the incompatible mode. Unsupported encoding should fail
without destroying a previous file. The ordinary `imageMb.save` path
in `base.py` delegates to Pillow without an atomic replacement or
preflight for those formats. The fork's TIFF and PNG paths are separate.
No confirmed regression range.

**Precaution:** reject incompatible formats at the caller; write a new
file and validate it independently before replacing the old one.
The PNG guard in KI-008 is not a general save guarantee.

### KI-025

**Dodecagonal dilation and erosion at the frame edge.** Medium severity.
Inherited discrepancy, reproduced in RC3 and open. Both ordinary and
accelerated operators can differ from an operation on an extended image
cropped only once. Clipping intermediate results can remove points that
would re-enter the field. Serge Beucher discusses this in *Fast implementation
of large erosions and dilations in Mamba*, pp. 11–12, Figs. 12–13
([bibliography, item 2](https://people.cmm.minesparis.psl.eu/users/beucher/publi/Mamba_Exercises_v2.pdf#page=37)).

For a single foreground pixel in a 64 × 64 binary image, these counts
use dilation with `EMPTY`. The dual test with a single zero and `FILLED`
erosion gave the same counts of removed pixels.

| Seed and size | Ordinary | Accelerated | Ordinary on extended field, then cropped |
| --- | ---: | ---: | ---: |
| (30, 30), size 2 | 13 | 9 | 13 |
| (0, 0), size 2 | 4 | 4 | 5 |
| (0, 0), size 3 | 9 | 10 | 10 |

At size 2 the two four-pixel masks differ. At size 3 the ordinary
operation loses (0, 3). Across 12 seed locations and sizes 3–18, the
ordinary mask differed from the cropped reference in 32 of 192 cases
per operation. The accelerated mask agreed in all 192. This tests one
boundary convention on these inputs. It does not validate every size
or the intrinsic shape of the element (see [KI-021](#ki-021)).

**Workaround.** Flag objects near the edge. For a constant exterior,
extend the input before the first operation, preserve row parity on
the hexagonal grid, and crop once at the end. Use the ordinary operator
at size 2. In the example, use a 192 × 192 field, offset (64, 64),
and fill the exterior with zero for dilation or one for erosion.
Increase the margin and compare full cropped masks until stable.
If the exterior is unknown, report the assumption or exclude affected
objects from quantitative comparisons. This 2D check does not establish
the FCC boundary rule in [KI-026](#ki-026).

### KI-026

**Accelerated linear 3D morphology at FCC boundaries.** Medium severity;
inherited; high confidence in the observed discrepancy; open.
`largeLinearDilate3D` and `largeLinearErode3D` in
`erodilLarge3D.py` can disagree with stepwise
`linearDilate3D`/ `linearErode3D` on side faces of FCC stacks:
the intermediate step can leave and return to the finite frame.
Direction 9 was reproduced; the review also reported direction 12
from size 3. Expected equality depends on the chosen finite-frame
convention. This may change volumes and shapes at the boundary.
**Precaution:** use ordinary stepwise operators for boundary objects,
validate both directions and specify the edge rule; do not generalize
the result to all directions, grids or sizes.

### KI-027

**Euler characteristic on SQUARE.** High severity. Inherited and open.
`computeComponentsNumber` counts diagonally touching foreground pixels
as connected (8 neighbors). On the tested masks, `computeConnectivityNumber`
returned the Euler characteristic for 4-connected foreground and
8-connected background. Combining the two results can silently give
an incorrect hole count.

For example, set only pixels (3, 3) and (4, 4) in a 64 × 8 binary image
to 1. With `grid=mamba.SQUARE`, RC3 reports one component and an Euler
characteristic of 2. The difference gives −1 holes. With 8-connected
foreground and 4-connected background, the image has one component,
no holes and an Euler characteristic of 1.

**Workaround.** Count enclosed 4-connected background regions independently.
Exclude every region that touches the frame. For the Euler characteristic,
subtract that hole count from the number of 8-connected foreground
components. Check [KI-010](#ki-010) before using any labelling path.

**Evidence.** The [RC3 source tested after review](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/0115a8fa2f67335749715b52b0d6b6670a6e33e2/src/python/packages/mamba/measure.py#L118-L156)
matches [Mamba Image 2.0.2](https://github.com/nicolasBeucher/mamba-image/blob/31f605dbbf603c0103f8ae5d193e147947a3ff4a/src/python/packages/mamba/measure.py#L118-L156).
In chapter 3, exercise 1 of *Mamba Exercises*, RC3 reproduces the printed
result of 2,097 for `noise` on SQUARE. An independent count with 8-connected
foreground and 4-connected background gives 2,549 components and 2,381
holes, hence an Euler characteristic of 168.

See Serge Beucher's [Measures in Mamba](https://people.cmm.minesparis.psl.eu/users/beucher/publi/Measures%20in%20Mamba.pdf#page=4)
(p. 4) and [exercise solution](https://people.cmm.minesparis.psl.eu/users/beucher/publi/Mamba_Exercises_v2.pdf#page=43)
(pp. 43–44). The text specifies 8-connected foreground. Agreement with
the printed value alone does not test that convention.

### KI-028

**DOS and mixed line endings.** Low severity. Inherited, confirmed in
source and open. [Mamba Image issue 3](https://github.com/nicolasBeucher/mamba-image/issues/3)
reports DOS line endings. Both the 2.0.2 Git tree and commit
[`24cd459`](https://github.com/sliderzzzzz-cyber/mamba-morphology/commit/24cd4591f02a175e5de4745f246fe4ad43cc2b7c)
contain the same 104 CRLF files (100 Python, two C, one C++ and one BAT).
Two more mix LF and CRLF, `src/python/packages/mamba/arithmetic.py`
and `test/tools/__init__.py`. Automatic conversions can obscure a small
change in a whole-file diff or interfere with patch application.

**Precaution.** Check the index column (`i/`) of `git ls-files --eol`
separately from checkout settings. Preserve existing line endings for
2.1.0. The first commit after release will isolate text normalization
and repository attributes, retain CRLF for Windows batch checkouts,
and leave binary files untouched.

## Contracts and questions requiring clarification

These are not accepted fixes or proven defects beyond the specific
observations recorded above.

### Touching markers and plateau symmetry

Nicolas and Serge Beucher, [Hierarchical Queues](https://people.cmm.minesparis.psl.eu/users/beucher/publi/HQ_algo_desc.pdf#page=5)
(§3.2.1, p. 5), require distinct initial markers to be separated for
watersheds **with lines**. Check neighbors on the selected grid, including
diagonals on SQUARE. Pixels of the same marker can touch. Decide whether
the API should warn or reject conflicting seeds before changing it.

On a 64 × 2 relief with column 1 at 255 and zeros elsewhere, place IDs
1 and 2 at (0, 0) and (1, 0). In RC3, `watershedSegment` marked the
second seed as a line (`0xFF000002`). Only basin 1 survived. With the
same input, `basinSegment` retained both IDs. This was observed on both
grids at depths 8 and 32. Moving seed 2 to (2, 0) preserved both basins
with a separating line. For `markerControlledWatershed`, adjacent binary
pixels already form one component before flooding.

**Plateaux.** Neighbor order can resolve equal priorities differently
([pp. 6 and 9](https://people.cmm.minesparis.psl.eu/users/beucher/publi/HQ_algo_desc.pdf#page=6)).
Compare aligned line masks and areas after reversing the transformation.
For a 64 × 2 SQUARE relief with ones in columns 30 and 31, the line
moved from column 31 to 30 after reflection and alignment. Heights 1
and 2 gave column 31 both ways.

On three synthetic ellipses, transposition preserved the SQUARE gradient,
minima and four basins including the background. The object areas changed
from 32, 184, 44 to 32, 196, 37 pixels. The review reported an orientation
difference of up to 7.31°. All 84 changed line pixels had equal minimum
flood heights from multiple seeds in an independent minimax path check
(16 at height 120 and 68 at 200). This locates the ambiguity but does
not select a unique line or guarantee unbiased orientation measurements.

From a checkout with the wheel installed, run
`python -I test/testmamba/testWatershedGeometry.py` for controls and
repeat with `--diagnose` for observations. The tests allow different
tie choices and do not require loss of an adjacent seed.

### Other contracts

- **Depth conversion:** 32-to-8 scaling is documented; 1, 2, 3, 300,
  1000 became 0, 0, 0, 76, 255 in one test. Request depth 32 explicitly
  for label maps and stacks. Whether a maximum of 319 should always
  scale to exactly 255 is a separate numerical contract question.
- **Packed markers:** lower 24 bits hold IDs and the high byte is
  state. Do not reuse a packed watershed result as fresh markers.
  Clarify invalid IDs and intermediate states of partial flooding;
  repeated execution is not promised to be idempotent. The
  [idempotence statement on p. 9](https://people.cmm.minesparis.psl.eu/users/beucher/publi/HQ_algo_desc.pdf#page=9)
  concerns applying `valuedWatershed` twice to a weighted line image.
  The plateau test checks this on a nonsaturated example.
- **Other boundaries:** the documented constructor alignment (width
  multiple of 64, even height) requires measuring the original extent;
  odd-height images are not ordinary constructor inputs. Validate
  8-bit input ranges. Adding grid parameters to area/volumeLabelling is
  an API extension, not an accepted KI-002 defect. An unnamed stream
  without a format does not violate KI-008. Very large radii on narrow
  images raise performance questions.
