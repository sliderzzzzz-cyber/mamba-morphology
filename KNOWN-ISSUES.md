# Mamba Morphology issue register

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

**Check before processing.** [Geodesic distance](#ki-029) can cycle even with [reachable sources](#ki-030). [Isotropic distance](#ki-052) can stall on a full mask. [Binary skeletons](#ki-031) can vanish at the frame. Review [P thresholds](#ki-032) and [iteration histories](#ki-033) before interpreting a hierarchy.

## Open issues

These 44 entries affect 2.1.0 or its accompanying Git examples and remain open on the development branch. The release had 21 open entries in its original register. [KI-028](#ki-028) has since been fixed on `master`. The 24 additional reports document pre-existing behavior.

| ID | Operation or file | Origin | Severity | Status |
| --- | --- | --- | --- | --- |
| [KI-007](#ki-007) | Big-endian unsigned TIFF import | External (generated files); original file under investigation | Unrated | Open |
| [KI-009](#ki-009) | Deflate-compressed big-endian int32 TIFF import | External (Pillow) | High | Open |
| [KI-010](#ki-010) | label (2D; 1/8/32-bit) | Inherited | High | Open |
| [KI-011](#ki-011) | label3D (8/32-bit) | Inherited | High | Open |
| [KI-012](#ki-012) | label3D (8/32-bit memory leak) | Inherited | High | Open |
| [KI-013](#ki-013) | image3DMb slice conversion/replacement | Inherited | High | Open |
| [KI-014](#ki-014) | image3DMb.save/load | Inherited | High | Open |
| [KI-015](#ki-015) | imageMb.load (8 to 32 bits) | Inherited | High | Open |
| [KI-016](#ki-016) | hierarchical segmentation at 255 | Inherited | High | Open |
| [KI-017](#ki-017) | watershedSegment (32-bit full flooding) | Inherited | High | Open |
| [KI-018](#ki-018) | label / areaLabelling (aliased buffers) | Inherited | High | Open |
| [KI-019](#ki-019) | shift (32-bit row fill) | Inherited | High | Open |
| [KI-020](#ki-020) | cellsComputeDistance (8/32-bit background and large IDs) | Inherited | High | Open |
| [KI-021](#ki-021) | largeDodecagonalDilate/Erode (size 2) | Inherited | High | Open |
| [KI-022](#ki-022) | mulRealConst | Inherited | Medium | Open |
| [KI-023](#ki-023) | Deflate 32-bit TIFF disk read | Under investigation | High | Open |
| [KI-024](#ki-024) | imageMb.save (unsupported JPEG/BMP) | External + unprotected inherited save path | High | Open |
| [KI-025](#ki-025) | Ordinary and accelerated dodecagons (frame edge) | Inherited | Medium | Open |
| [KI-026](#ki-026) | largeLinearDilate3D/Erode3D (FCC edge) | Inherited | Medium | Open |
| [KI-027](#ki-027) | `computeConnectivityNumber` (SQUARE) | Inherited | High | Open |
| [KI-029](#ki-029) | Library — Geodesic distance without a source | Inherited | High | Open |
| [KI-030](#ki-030) | Library — Geodesic distance without the center | Inherited | High | Open |
| [KI-031](#ki-031) | Library — Missing binary skeleton at an empty edge | Inherited | High | Open |
| [KI-032](#ki-032) | API documentation — Threshold in standard and P segmentation | Inherited | Medium | Open |
| [KI-033](#ki-033) | API documentation — P thresholds can misrepresent iterations | Inherited | High | Open |
| [KI-034](#ki-034) | Example — Python 3 directional operators | Inherited | Medium | Open |
| [KI-035](#ki-035) | Example documentation — Fiber intercept length | Inherited | Medium | Open |
| [KI-036](#ki-036) | Example — Rock marker filtering discards the closing | Inherited | Medium | Open |
| [KI-037](#ki-037) | Example — Low-byte truncation of size maps | Inherited | High | Open |
| [KI-038](#ki-038) | Example — Flood level and accepted mask disagree | Inherited | High | Open |
| [KI-039](#ki-039) | Example — Floating flood increment | Inherited | Medium | Open |
| [KI-040](#ki-040) | Example — Zero starts full flooding | Inherited | High | Open |
| [KI-041](#ki-041) | Example — Unwritten flood output above capacity | Inherited | Medium | Open |
| [KI-042](#ki-042) | Example — Refinement can leave the valid flood interval | Inherited | Medium | Open |
| [KI-043](#ki-043) | Example — Queued pixels drawn as flooded | Inherited | High | Open |
| [KI-044](#ki-044) | Example — Terrain maxima share the flood color | Inherited | Medium | Open |
| [KI-045](#ki-045) | Historical example — Road marker acceptance favors low overlap | Inherited | Medium | Open |
| [KI-046](#ki-046) | Historical example — Floating coordinates in both Road examples | Inherited | Medium | Open |
| [KI-047](#ki-047) | Historical example documentation — Missing Road color display switch | Inherited | Low | Open |
| [KI-048](#ki-048) | Historical example — Obsolete Road import | Inherited | Low | Open |
| [KI-049](#ki-049) | Example — Adaptive horizontal opening depends on the default grid | Inherited | Medium | Open |
| [KI-050](#ki-050) | Example — Traffic height passed as a float | Inherited | Medium | Open |
| [KI-051](#ki-051) | Example documentation — Traffic subtraction described in reverse | Inherited | Medium | Open |
| [KI-052](#ki-052) | Library — Isotropic distance on a full field | Inherited | High | Open |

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

## TIFF import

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

## Processing and data integrity

The initial evidence for KI-010 through KI-026 came from internal RC3 review at [bcfb55a](https://github.com/sliderzzzzz-cyber/mamba-morphology/commit/bcfb55a40842ea5d7873e4675aff946dff7b1386), including Windows x64, CPython 3.13.18 and Pillow 13.0.0. Mechanisms remain in 2.1.0. Reproductions apply to the stated configurations. A precaution may change the result.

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
workaround. The same 32-bit upper bound wraps to zero in
[MB_Basins32](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/src/c-std/MB_Basins32.c#L95-L101),
[MB3D_Basins32](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/src/c-std/MB3D_Basins32.c#L96-L102)
and [MB3D_Watershed32](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/src/c-std/MB3D_Watershed32.c#L107-L113).
This extends the arithmetic risk. Termination on each path needs separate evidence.
In the 8-bit basin control a 255 barrier remains queued at exclusive limit 255
and is processed at 256 or 0. The value 256 has a different meaning for 32-bit reliefs.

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

Changing only the cell ID must preserve distance. A direct 5 × 5 check on both grids gave center 3 for IDs 1 and 255, but 1 for 256 and 257. Zero background gave 1 in every case.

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

On HEXAGONAL, `ultimateIsotropicOpening` uses the accelerated primitives and can reach size 2. Validate every measured scale independently. This is separate from loss at the physical buffer edge.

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

At input 100, gains 1.13 through 1.16 in hundredths produced 112 through 115. Controls 1.50 and 2 gave 150 and 200. At gain 1.15 the [P comparison](#ki-032) therefore uses 113 instead of 114. A height of 114 changes the decision before gap repair.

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

The relevant edge is the allocated buffer edge. Record the original image bounds separately. Constructor alignment may already have introduced pixels outside the acquisition.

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

On the released Windows CPython 3.13 wheel, `noise` also gave 2,097, matching a separate 4/8 count (3,309 − 1,212). HEXAGONAL with 6/6 adjacency gave 2,901 − 1,745 = 1,156, agreeing with the measured value. On `holes`, both controls gave 6 − 7 = −1. A 3 × 3 ring missing one corner illustrates why SQUARE `closeHoles` cannot count holes for 8/4. The central zero escapes diagonally on an 8-connected background and stays enclosed on a 4-connected background.

## Additional findings since 2.1.0

Each entry below is open and inherited from the 2.0.2 source. Scope and severity appear in the table and each description. Examples belong to Git, including the historical `script.ignore` files. They are absent from the published source distribution and four wheels. Example errors do not establish library defects. Python 3 checks used isolated functions on Windows x64, CPython 3.13. Cycles were established by finite transitions. Descriptions of source comments and docstrings refer to the unchanged code.

### KI-029

**Geodesic distance without a source.** Library · High · Open · 2.1.0 and master.

A mask component fully covered by the input never shrinks. For two horizontal neighbors, take both as the mask and input. Two individual `lowerGeodesicErode` steps give 11 → 11 → 11. The loop tests only for emptiness. With one input pixel and a full neighborhood the states are 10 → 00 → 00. For symmetric neighborhoods including the center, require at least one mask pixel outside the input in every component. Otherwise flag unreachable distances separately. Never run the loop to test suspected cycles.

[geodesy.py 251–269](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/src/python/packages/mamba/geodesy.py#L251-L269)

### KI-030

**Geodesic distance without the center.** Library · High · Open · 2.1.0 and master.

Even with a reachable source, removing direction 0 can make the complement alternate instead of expanding. Use the same horizontal pair with only the left pixel set in the input and all nonzero directions. Two individual steps on either grid give 10 → 01 → 10. The distance loop cannot finish. Include the center for ordinary graph distances and check [source coverage](#ki-029). This changes the element. No equivalent workaround for a prescribed centerless element is known.

[geodesy.py 251–269](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/src/python/packages/mamba/geodesy.py#L251-L269) · [erodil.py 314–325](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/src/python/packages/mamba/erodil.py#L314-L325)

### KI-031

**Missing binary skeleton at an empty edge.** Library · High · Open · 2.1.0 and master.

`binarySkeletonByOpening` passes `EMPTY` to the distance transform but the top hat still erodes with a filled exterior. On a 64 × 8 field put a 2 × 2 square at the top left on SQUARE. On HEXAGONAL omit (1,1). All four or three singleton balls should survive. Both outputs are zero, so reconstruction loses the object. Translating by (+2,+2) recovers every center with code 1. With known zero exterior, pad with zeros, preserve row parity and crop after extraction. Check reconstruction. `FILLED` gives one center with code 2 and changes the problem.

[residues.py 93–114](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/src/python/packages/mamba/residues.py#L93-L114)

### KI-032

**Threshold in standard and P segmentation.** API documentation · Medium · Open · 2.1.0 and master.

The docstrings describe an inclusive comparison with the product. Before gap repair the effective ceiling for height `a` is `max(a, min(255, max(0, mulRealConst(a,gain) - 1)))`. For 3 and gain 2, height 5 passes and 6 fails. Use that predicate to audit decisions. The subtraction agrees with the discrete rule in the [unification paper](https://people.cmm.minesparis.psl.eu/users/beucher/publi/Unified_Segmentation.pdf#page=4) (pp. 4, 8–9). Fractional products also undergo integer conversion. [Coefficient truncation](#ki-022) is separate. This discrepancy concerns the description. No algorithm change is implied.

[hierarchies.py 129–171](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/src/python/packages/mamba/hierarchies.py#L129-L171) · [hierarchies.py 184–224](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/src/python/packages/mamba/hierarchies.py#L184-L224)

### KI-033

**P thresholds can misrepresent iterations.** API documentation · High · Open · 2.1.0 and master.

`segmentByP` adds masks before each update. A threshold of the sum always gives nested sets. It cannot reproduce a contour that disappears and returns. On a zero 128 × 32 8-bit field use Python `random.Random(9)`. For x = 8, 16, …, 120 and, within each column, y = 0, 8, 16, 24, fill (x,y) through (x,y+7) with the next `randrange(1,32)`. Apply `valuedWatershed` then trace up to four P steps, SQUARE and gain 2. At (8,3) heights are 15, 0, 17, 0. Code 2 includes the point at threshold 2 and excludes it at 3, reversing the two middle observations. Save individual masks for temporal analysis. Thresholds remain useful for the derived hierarchy. This test establishes no defect in the choice of hierarchy itself.

[hierarchies.py 184–235](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/src/python/packages/mamba/hierarchies.py#L184-L235)

### KI-034

**Python 3 directional operators.** Example · Medium · Open · 2.1.0 and master.

In all three scripts call `directionalErode` or `directionalDilate` with direction 1 or 2 and size 1. `/` passes a float to a bit shift in `linearErode` or `linearDilate` and raises `TypeError`. In isolated copies integer division for the even and odd direction formulas allowed all twelve calls to complete. This checks dispatch only.

[Fibers_orientation_coding 65–116](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Fibers_orientation_coding/script.py#L65-L116) · [Modulus_and_azimut_of_directional_gradient 62–111](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Moderate/Modulus_and_azimut_of_directional_gradient/script.py#L62-L111) · [Directional_morphological_operators_in_12_or_16_directions 65–114](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Moderate/Directional_morphological_operators_in_12_or_16_directions/script.py#L65-L114)

### KI-035

**Fiber intercept length.** Example documentation · Medium · Open · 2.1.0 and master.

After the [direction correction](#ki-034), feed `linearUltimateOpen` isolated horizontal runs of lengths 1 through 7 on SQUARE, direction 5. Codes are 0, 0, 1, 1, 2, 2, 3. Each standard erosion advances two pixels. The code counts surviving scales and cannot recover the claimed pixel length. Count the pixels directly for ordinary runs. No exact inverse from the code exists.

[Fibers_orientation_coding 119–161](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Fibers_orientation_coding/script.py#L119-L161)

### KI-036

**Rock marker filtering discards the closing.** Example · Medium · Open · 2.1.0 and master.

`buildOpen` reads `imWrk8` again and overwrites `imWrk9`. A 5 × 5 marker with a central hole leaves 0 pixels on SQUARE or 24 on HEXAGONAL. Feeding the closed mask into the opening gives 25 on both grids, as does a solid control. On `rocks.png` the marker area before background separation changes from 18,567 to 18,622 with sequential filtering. Keep a separate closed mask to implement the stated sequence. Recheck particle statistics.

[Segmentation_of_heap_of_rocks_for_evaluating_its_size_distribution 63–70](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Segmentation_of_heap_of_rocks_for_evaluating_its_size_distribution/script.py#L63-L70)

### KI-037

**Low-byte truncation of size maps.** Example · High · Open · 2.1.0 and master.

The examples use byte 0 for subsequent measurements. A value of 256 becomes zero. In `rocks.png`, 8,586 granulometry pixels exceed 255 (maximum 497). On a 256 × 64 field, columns 0 through 250 at 180 and the rest zero, the size and distance maxima are 290 and 289. In the color example a 320 × 64 step in red at x=315 with constant other channels gives quasi-distance 313 at the left edge, stored as 57. A road mask spanning columns 4 through 314 on 320 × 32 gives a maximum row code of 255 despite width 311. Check ranges before each conversion and keep full precision for measurements. No validated general replacement pipeline is available.

[Segmentation_of_heap_of_rocks_for_evaluating_its_size_distribution 42–64](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Segmentation_of_heap_of_rocks_for_evaluating_its_size_distribution/script.py#L42-L64) · [Color_image_segmentation_with_quasidistance_of_gradient 34–53](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Color_image_segmentation_with_quasidistance_of_gradient/script.py#L34-L53) · [Traffic_measurement_vehicles_detection_and_counting 86–97](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Traffic_measurement_vehicles_detection_and_counting/script.py#L86-L97)

### KI-038

**Flood level and accepted mask disagree.** Example · High · Open · 2.1.0 and master.

With `NED10Meter.tif`, SQUARE, seed 255 at (1337,81) and target 20,000,000, the first successful exclusive limit is 6667 on the coarse pass. The code backs up the level but keeps the successful volume. It returns about 6546.78 on Python 3 with 101,275 pixels and volume 28,104,118 from 6667. Integer steps alone still return 6547. Recompute mask and volume together at each trial. Independent integer checks at limits 6577 and 6578 give 19,950,289 and 20,030,554. The latter accepts 80,512 pixels. These are sample units.

[Volume_controlled_flooding 43–88](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Volume_controlled_flooding/script.py#L43-L88)

### KI-039

**Floating flood increment.** Example · Medium · Open · 2.1.0 and master.

On a 64 × 16 32-bit DEM of 201 with a single seeded pixel at height 1, target 1, refinement passes a float to `basinSegment` and raises `TypeError` on Python 3. The step also keeps shrinking past unit precision. Supply integer limits and stop after the unit step. Integer probes work, but the other search errors still apply.

[Volume_controlled_flooding 69–88](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Volume_controlled_flooding/script.py#L69-L88)

### KI-040

**Zero starts full flooding.** Example · High · Open · 2.1.0 and master.

Use a 64 × 16 32-bit DEM of 3 with one seeded pixel at 0 and target 1. The first limit is 0, the full-flood sentinel. All 1,024 pixels are accepted immediately and the returned level is about −120.22. A positive exclusive limit of 1 cannot pass the barrier. Start with explicit positive limits and verify the accepted mask. This small example is independent of [upper-band overflow](#ki-017).

[Volume_controlled_flooding 69–88](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Volume_controlled_flooding/script.py#L69-L88)

### KI-041

**Unwritten flood output above capacity.** Example · Medium · Open · 2.1.0 and master.

Set a 64 × 16 32-bit DEM to 4 except for one seed at height 1. Target 4 exceeds capacity 3. The function returns (5, 3) but leaves the single input marker in place instead of writing the whole flooded field. Reject infeasible targets before using the output. Verify the capacity separately on the full mask.

[Volume_controlled_flooding 51–65](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Volume_controlled_flooding/script.py#L51-L65)

### KI-042

**Refinement can leave the valid flood interval.** Example · Medium · Open · 2.1.0 and master.

On the same 1-to-4 field with feasible target 1, the first limit 1 accepts no volume. The next coarse limit 101 exceeds the search interval. Subtracting 200 gives −99 and the unsigned argument raises `OverflowError` before the next measurement. A direct positive limit 5 floods the field. Keep an explicit bracket including the top endpoint. No complete search fix has been validated.

[Volume_controlled_flooding 69–84](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Volume_controlled_flooding/script.py#L69-L84)

### KI-043

**Queued pixels drawn as flooded.** Example · High · Open · 2.1.0 and master.

At limit 6667 on the supplied DEM, 5,531 queued pixels have packed value `0x010000ff`. Byte 0 colors them like the 101,275 accepted pixels with value 255. Use the accepted full-word mask for this one-seed case. The archived PNG colors 106,809 pixels blue, including the separate background collision below. Its generating software version is unknown.

[Volume_controlled_flooding 104–110](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Volume_controlled_flooding/script.py#L104-L110)

### KI-044

**Terrain maxima share the flood color.** Example · Medium · Open · 2.1.0 and master.

Scaling the DEM to 0–255 and reserving 255 for blue makes the three unflooded global maxima blue too. Even a correct mask leaves this ambiguity. Render the mask separately or reserve a color outside the terrain scale. The union of maxima and low-byte selections reproduces the archived blue coordinates exactly.

[Volume_controlled_flooding 20–27](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Volume_controlled_flooding/script.py#L20-L27) · [Volume_controlled_flooding 104–110](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Volume_controlled_flooding/script.py#L104-L110)

### KI-045

**Road marker acceptance favors low overlap.** Historical example · Medium · Open · 2.1.0 and master.

Both `script.ignore` files describe accepting similar markers. The code accepts intersection below 0.2 times union. Overlaps 3/5 and 1/5 retain the old marker, 0/8 replaces it, two empty masks retain it. These are direct branch evaluations without video. Decide whether the threshold denotes minimum overlap or maximum change before reusing this logic. No validated tracking workaround.

[Road_segmentation_in_realtime_condition 74–93](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Road_segmentation_in_realtime_condition/script.ignore#L74-L93) · [Road_color_segmentation_in_realtime_condition 75–93](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Road_color_segmentation_in_realtime_condition/script.ignore#L75-L93)

### KI-046

**Floating coordinates in both Road examples.** Historical example · Medium · Open · 2.1.0 and master.

After isolating initialization from imports, a 64 × 64 frame gives center coordinates 32.0 under Python 3. `drawSquare` raises `TypeError` in `range`. Integer halves give a 31 × 31 square. This control does not validate capture or tracking.

[Road_segmentation_in_realtime_condition 108–109](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Road_segmentation_in_realtime_condition/script.ignore#L108-L109) · [Road_color_segmentation_in_realtime_condition 109–110](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Road_color_segmentation_in_realtime_condition/script.ignore#L109-L110)

### KI-047

**Missing Road color display switch.** Historical example documentation · Low · Open · 2.1.0 and master.

The comment promises a `draw` switch. `roadColorSegmentation` has no such argument and always uses basins in the overlay. Compare the monochrome [branch](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Road_segmentation_in_realtime_condition/script.ignore#L57-L66). Use the color listing only as a basin display reference. No tested edge mode.

[Road_color_segmentation_in_realtime_condition 21–23](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Road_color_segmentation_in_realtime_condition/script.ignore#L21-L23) · [Road_color_segmentation_in_realtime_condition 56–65](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Road_color_segmentation_in_realtime_condition/script.ignore#L56-L65)

### KI-048

**Obsolete Road import.** Historical example · Low · Open · 2.1.0 and master.

Both ignored scripts import `mamba.extra` before capture. The module is absent. `mambaDisplay.extra` resolves, but neither a complete port nor the separate realtime dependency was tested. No verified end-to-end workaround.

[Road_segmentation_in_realtime_condition 22–26](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Road_segmentation_in_realtime_condition/script.ignore#L22-L26) · [Road_color_segmentation_in_realtime_condition 13–17](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Road_color_segmentation_in_realtime_condition/script.ignore#L13-L17)

### KI-049

**Adaptive horizontal opening depends on the default grid.** Example · Medium · Open · 2.1.0 and master.

With scale 2, a horizontal run of three pixels survives on HEXAGONAL and disappears on SQUARE. Directions 2 and 5 are horizontal opposites only on HEXAGONAL. Set that default for this example and restore it afterwards. A length-two control disappears on both. The assumed nine-meter road width requires local calibration.

[Traffic_measurement_vehicles_detection_and_counting 41–68](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Traffic_measurement_vehicles_detection_and_counting/script.py#L41-L68) · [Traffic_measurement_vehicles_detection_and_counting 81–97](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Traffic_measurement_vehicles_detection_and_counting/script.py#L81-L97)

### KI-050

**Traffic height passed as a float.** Example · Medium · Open · 2.1.0 and master.

For the supplied traffic and mean frames the difference maximum is 144. Python 3 passes 72.0 to `subConst` through the local `deepMaxima`. `MB_ConSub` rejects it with `TypeError`. An integer 72 gives 1,903 selected pixels. This check covers an even maximum only. Choose a rounding rule before adapting it to odd maxima.

[Traffic_measurement_vehicles_detection_and_counting 27–38](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Traffic_measurement_vehicles_detection_and_counting/script.py#L27-L38) · [Traffic_measurement_vehicles_detection_and_counting 99–107](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Traffic_measurement_vehicles_detection_and_counting/script.py#L99-L107)

### KI-051

**Traffic subtraction described in reverse.** Example documentation · Medium · Open · 2.1.0 and master.

The description subtracts the mean from the current frame and later calls the markers minima. The code selects maxima of the clipped mean minus current frame. For mean 100 and current 40 the signal is 60 instead of 0. Reversing the contrast swaps the results. Follow the code for dark shadows.

[Traffic_measurement_vehicles_detection_and_counting 9–19](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Traffic_measurement_vehicles_detection_and_counting/script.py#L9-L19) · [Traffic_measurement_vehicles_detection_and_counting 99–109](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Traffic_measurement_vehicles_detection_and_counting/script.py#L99-L109)

### KI-052

**Isotropic distance on a full field.** Library · High · Open · 2.1.0 and master.

A completely foreground binary field with the default `FILLED` exterior stays full under both erosion branches. On 64 × 8, individual ordinary and conjugate steps each keep 512 pixels. The loop requires zero. A constant rock image can produce exactly this flat-zone mask. Reject a full mask before calling `isotropicDistance`. With `EMPTY` the same steps leave 372 and 244 pixels. Use that convention only for known empty surroundings. No finite distance to an absent background exists.

[erodil.py 497–524](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/src/python/packages/mamba/erodil.py#L497-L524) · [Segmentation_of_heap_of_rocks_for_evaluating_its_size_distribution 49–57](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/f609c9bc686f890a9dce6c1fccaec3c481b8375f/examples/Advanced/Segmentation_of_heap_of_rocks_for_evaluating_its_size_distribution/script.py#L49-L57)

## Fixed issues

| ID | First fixed | Change |
| --- | --- | --- |
| <a id="ki-001"></a>KI-001 | [2.1.0](CHANGELOG.md#210) | `ultimateBuildOpening` respects the selected grid throughout. |
| <a id="ki-002"></a>KI-002 | [2.1.0](CHANGELOG.md#210) | `diameterLabelling` uses consistent connectivity. |
| <a id="ki-003"></a>KI-003 | [2.1.0](CHANGELOG.md#210) | The standard viewer stops before a dimension reaches zero. |
| <a id="ki-004"></a>KI-004 | [2.1.0](CHANGELOG.md#210) | Initial dialog zoom accounts for both dimensions. |
| <a id="ki-005"></a>KI-005 | [2.1.0](CHANGELOG.md#210) | The source distribution includes both guides and the manual inputs. |
| <a id="ki-008"></a>KI-008 | [2.1.0](CHANGELOG.md#210) | 32-bit PNG export preserves 0–65,535 and rejects higher values. Use TIFF above 65,535. |
| <a id="ki-028"></a>KI-028 | [Unreleased](CHANGELOG.md#unreleased) | [Normalized tracked text and defined Git attributes](https://github.com/sliderzzzzz-cyber/mamba-morphology/commit/f609c9bc686f890a9dce6c1fccaec3c481b8375f). Still present in 2.1.0. |

## Clarified behavior

### KI-006

**Feret diameter.** [Clarified in 2.1.0](CHANGELOG.md#210). The inherited calculation and API are unchanged. The connected-component tests confirm the stated convention.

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

**Skeleton and gradient codes.** In `binarySkeletonByOpening` a surviving center has distance code `r + 1` for a maximal ball obtained by `r` elementary dilations. Zero is reserved for absence. A singleton has code 1. In `skeletonByOpening` the first output is the largest residual thickness, which can differ from the top of a cylinder. Positive ties favor the largest index. `fullRegularisedGradient` also keeps the largest size at a positive tie, so record `maxSize` with the result.
