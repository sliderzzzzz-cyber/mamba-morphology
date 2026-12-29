# Changelog

## Unreleased

### Fixed

- [KI-010](KNOWN-ISSUES.md#ki-010) — 2D `label` could write past its tables on dense binary masks and highly fragmented 8-/32-bit partitions. The tables now follow the proven maximum number of provisional labels for each grid and depth. The root search no longer recurses, so long chains of merged labels cannot exhaust the stack. This search is shared with `label3D`; its results are unchanged. Images too large for the memory functions return an allocation error. If `lblow` and `lbhigh` leave fewer distinct 32-bit labels than components, `label` raises `MambaError` and clears the output instead of repeating labels. New tests cover both grids and all depths. Still present in 2.1.0.
- [KI-011](KNOWN-ISSUES.md#ki-011) — `label3D` could write past its tables on 8- and 32-bit volumes in which every voxel opened a provisional label. The tables now have one entry more than the number of voxels. At all depths, volumes too large for the memory functions return an allocation error. In 2.1.0 the table size could wrap around from 1024 × 1024 × 1024 voxels. New tests cover CUBIC and FCC. The memory leak [KI-012](KNOWN-ISSUES.md#ki-012) remains open. Still present in 2.1.0.
- [KI-028](KNOWN-ISSUES.md#ki-028) — [f609c9b](https://github.com/sliderzzzzz-cyber/mamba-morphology/commit/f609c9bc686f890a9dce6c1fccaec3c481b8375f) normalized 104 CRLF and two mixed-ending text files and added Git attributes. Binary assets and the published 2.1.0 files are unchanged.

### Newly documented issues

These reports describe existing behavior. The algorithms, example scripts and source docstrings are unchanged.

- Distances and skeletons — [KI-029](KNOWN-ISSUES.md#ki-029), [KI-030](KNOWN-ISSUES.md#ki-030), [KI-031](KNOWN-ISSUES.md#ki-031), [KI-052](KNOWN-ISSUES.md#ki-052).
- Segmentation descriptions — [KI-032](KNOWN-ISSUES.md#ki-032), [KI-033](KNOWN-ISSUES.md#ki-033).
- Directional and particle examples — [KI-034](KNOWN-ISSUES.md#ki-034), [KI-035](KNOWN-ISSUES.md#ki-035), [KI-036](KNOWN-ISSUES.md#ki-036), [KI-037](KNOWN-ISSUES.md#ki-037).
- Flood search and visualization — [KI-038](KNOWN-ISSUES.md#ki-038), [KI-039](KNOWN-ISSUES.md#ki-039), [KI-040](KNOWN-ISSUES.md#ki-040), [KI-041](KNOWN-ISSUES.md#ki-041), [KI-042](KNOWN-ISSUES.md#ki-042), [KI-043](KNOWN-ISSUES.md#ki-043), [KI-044](KNOWN-ISSUES.md#ki-044).
- Historical Road listings — [KI-045](KNOWN-ISSUES.md#ki-045), [KI-046](KNOWN-ISSUES.md#ki-046), [KI-047](KNOWN-ISSUES.md#ki-047), [KI-048](KNOWN-ISSUES.md#ki-048).
- Traffic example — [KI-049](KNOWN-ISSUES.md#ki-049), [KI-050](KNOWN-ISSUES.md#ki-050), [KI-051](KNOWN-ISSUES.md#ki-051).

The guides now distinguish measured values from encoded sizes and iteration counts. The register adds evidence on connectivity, saturation, upper-band arithmetic, cell IDs, decimal gains and boundary handling. The release history and installation notes now identify the published candidates and wheels.

### Changes affecting numerical results

- [KI-010](KNOWN-ISSUES.md#ki-010) — 2D `label` and the counting, measurement, partition and segmentation functions that call it. In 2.1.0, dense masks and highly fragmented partitions could lose components or give wrong labels and areas. These inputs now give one label per component. Inputs that stayed within the 2.1.0 tables keep the same label numbers. Recompute 2D results obtained from dense masks or fragmented partitions, because the final count does not show whether the old limit was exceeded.
- [KI-011](KNOWN-ISSUES.md#ki-011) — `label3D` on 8- and 32-bit volumes. In 2.1.0, a volume needing as many provisional labels as voxels could lose a component or give wrong labels. It now gets one label per component. Other volumes smaller than 1024 × 1024 × 1024 voxels keep the same label numbers. Recompute results only for volumes with a separate component in every voxel, and any obtained from 1024 × 1024 × 1024 voxels or more.

For future numerical changes, record the affected functions and conditions, the previous and new behavior, and whether existing results need recomputation.

## 2.1.0

Version 2.1.0 is the first stable release of Mamba Morphology. RC1 and RC3 were internal review candidates. RC2 (`v2.1.0rc2`) was the only public pre-release. Its published files remain unchanged.

#### Fixes for issues inherited from Mamba Image

- [KI-001](KNOWN-ISSUES.md#ki-001) - `ultimateBuildOpening` uses the selected
  grid for both erosion and reconstruction at every iteration. Omitting `grid`
  still uses the current default.
- [KI-002](KNOWN-ISSUES.md#ki-002) - `diameterLabelling` uses the selected
  grid to find boundary pixels and group them by component. `measureLabelling`
  and `partitionLabel` accept an optional trailing `grid` argument. All three
  functions use the current default when the argument is omitted.
- [KI-003](KNOWN-ISSUES.md#ki-003) - The standard 2D viewer checks both
  dimensions at the next zoom-out step. It keeps the current scale and
  warns if either dimension would round down to zero. A 256 × 8 strip
  stops at 32 × 1 pixels (12.5%) and can zoom back in.
- [KI-004](KNOWN-ISSUES.md#ki-004) - `dynamicThreshold`, `interactiveSegment`,
  and `superpose` check both dimensions when choosing the initial zoom.
  A 64 × 256 frame opens at 128 × 512 pixels with the default bounds.
  Very narrow frames retain at least one display pixel on each side.
- [KI-008](KNOWN-ISSUES.md#ki-008) - `imageMb.save()` writes depth-32 labels
  from 0 to 65,535 exactly as 16-bit grayscale PNG. Larger labels raise
  `ValueError` before writing. The 2D viewer shows the error and recommends
  `.tif` or `.tiff` for the full unsigned range.

#### Packaging fixes for issues introduced in Mamba Morphology

- [KI-005](KNOWN-ISSUES.md#ki-005) — the RC2 source archive omitted the
  supplement linked from its README. New source builds include both languages,
  the installation instructions, compatibility notes, changelog, known issues
  and the original manual with its figures and style files. The compatibility
  workflow checks the archive after building it. The published RC2 files
  are unchanged. The extra documents go into the source archive only.

#### Measurement clarification

- [KI-006](KNOWN-ISSUES.md#ki-006) - Documented and tested how
  `feretDiameterLabelling` uses the current default grid to identify particles
  and partition cells. Width and height include both end pixels. The API,
  calculations and published RC2 files are unchanged.

#### Compatibility notes

- [KI-007](KNOWN-ISSUES.md#ki-007) - Documented an import limitation for
  big-endian unsigned 32-bit TIFFs. On the tested files, Pillow rejected
  the image at open time, before Mamba received any pixels. Verified a
  lossless conversion of the label values to little-endian TIFF. The
  loader, dependencies and published RC2 packages are unchanged.

- [KI-009](KNOWN-ISSUES.md#ki-009) - On tested Deflate-compressed
  big-endian signed 32-bit TIFFs, Pillow silently reversed pixel bytes.
  Both TIFF limitations remain open. See the register for conversion steps.

#### Limitations identified during RC3 technical review (not fixes)

- Documented [KI-010](KNOWN-ISSUES.md#ki-010) through [KI-026](KNOWN-ISSUES.md#ki-026),
  including labelling capacity and memory risks, slice consistency, file
  integrity, termination, and measurement discrepancies. The inherited
  mechanisms are distinguished from external Pillow behavior, the unprotected
  save path, and the unresolved disk-read symptom. These are open findings,
  not changes to algorithms or dependency versions.
- A subsequent check of the Mamba exercises identified
  [KI-027](KNOWN-ISSUES.md#ki-027). On SQUARE, diagonal contacts can
  make the Euler characteristic inconsistent with the component count.
  The measurement algorithm is unchanged.
- Recorded the upstream closure of Pillow reports for KI-007 and KI-009;
  the affected installed versions still require the documented precautions.
- Added matching precautions to both guide supplements, and recorded
  [development and technical review](README.md#development-and-technical-review).

#### Follow-up documentation and tests

- Clarified [background and label effects on distances](KNOWN-ISSUES.md#ki-020)
  and [dodecagonal morphology at the frame edge](KNOWN-ISSUES.md#ki-025)
  with references to the original methods.
- Added [watershed checks](KNOWN-ISSUES.md#touching-markers-and-plateau-symmetry)
  for marker connectivity, reflection, transposition and valued idempotence.
- Recorded [KI-028](KNOWN-ISSUES.md#ki-028) for inherited DOS and mixed
  line endings. This remained open in 2.1.0.

#### Testing infrastructure added in Mamba Morphology

- Corrected the 3D median test to use the upper median on exact half
  splits and added reproducible boundary cases. The calculation is unchanged.

- Added six core and two experimental GitHub Actions jobs for Windows and
  Linux. Each builds a wheel from the source distribution and runs the
  full suite against the installed package. See the [test matrix](doc/compatibility.md).
- Added a separate, manually dispatched Distributions workflow that builds
  one source archive and four wheels (CPython 3.12/3.13 on Windows x64 and
  manylinux_2_28 x86-64), verifies installed-wheel tests and records
  checksums and provenance. [Distributions #3](https://github.com/sliderzzzzz-cyber/mamba-morphology/actions/runs/50533323763)
  verified the release commit. Neither workflow publishes packages.

#### Documentation corrections for issues introduced in Mamba Morphology

- The RC2 changelog overstated the scope of the grid fixes. The list below
  now names each corrected operation. [KI-001](KNOWN-ISSUES.md#ki-001)
  and [KI-002](KNOWN-ISSUES.md#ki-002) affect RC2 and are fixed in 2.1.0
  (first tested in RC3).
- The RC2 guide and changelog described Space as switching every pair of
  inputs in `superpose`. Only two grayscale inputs switch visibly.
  The key binding bug came from Mamba Image. The fork introduced the
  inaccurate description.
- Added a [known issues register](KNOWN-ISSUES.md) with the origin, impact
  and status of each report. These edits leave the RC2 packages unchanged.

## 2.1.0rc2

### Fixes for bugs inherited from Mamba Image 2.0.2

- When the requested grid differed from the default, the final reconstruction
  could propagate a marker across the wrong neighbors. `maxPartialBuild`,
  `minPartialBuild`, `maxPartialBuild3D` and `minPartialBuild3D` now pass
  the requested grid to that step.
- The same fallback affected reconstruction in `hierarchy` and
  `hierarchicalLevel` and endpoint detection in `multiplePoints`.
  These operations now pass the selected grid to those steps.
- Loading a numbered stack of RGB slices with `image3DMb(path, depth,
  rgbfilter=...)` now uses the supplied grayscale weights. The explicit-depth
  constructor previously ignored them.
- `copyBitPlane` now writes bit plane 31 of a 32-bit image using an unsigned
  mask, so setting and clearing the high bit no longer depends on a signed
  shift with undefined behavior in C. The other bit planes retain their values.
- The Windows mouse wheel now zooms in both directions in `dynamicThreshold`,
  `interactiveSegment`, and `superpose`. The original callbacks passed a
  floating-point step count to `range()` under Python 3.
- Zooming out in those three windows now stops at the last scale that keeps
  both dimensions at least one pixel. This prevents a resize error on narrow
  images and lets the user zoom back in. In RC2, the standard viewer has a
  [separate zoom issue](KNOWN-ISSUES.md#ki-003).
- In `superpose` on Windows, pressing `a` could trigger the switch intended
  for Space. Lowercase `a` now zooms out. Space switches between two
  grayscale images. Binary overlays keep their combined view.
- `image.show(at=(x, y))` now divides the vertical position by the image
  height, which fixes scrolling to the requested point on rectangular images.
- `mambaShell.Demo1()` used `raw_input`, which failed on Python 3.
  The prompts now accept Enter and `q`.
  The first Enter loads the bundled `demo.bmp` on Windows with the path
  preserved verbatim. The original command could interpret backslashes as
  escape sequences.

### Additions in Mamba Morphology

- `imageMb.save()` exports a depth-32 image to `.tif` or `.tiff` as a
  single-channel, unsigned 32-bit TIFF. External readers can now recover the
  full range from 0 to 4,294,967,295. The tested legacy Mamba TIFFs retained
  their pixel bits. See [KI-009](KNOWN-ISSUES.md#ki-009) for other signed TIFFs. `Mamba2PIL()` retains Pillow mode `I`
  and its signed interpretation.
- Added a Russian user-guide supplement with examples of the corrected grid
  propagation, RGB stack loading, bit-plane insertion, TIFF export and Windows
  interface behavior.
- Added regression coverage for grid propagation, RGB stack loading,
  bit plane 31, the demo and display controls, and TIFF compatibility,
  including independent decoding with `tifffile`.
