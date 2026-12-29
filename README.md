# Mamba Morphology

Mamba Morphology continues the development of
[Mamba Image](https://github.com/nicolasBeucher/mamba-image),
a Python and C library for mathematical morphology.

Version 2.1.0 is the first stable release of the fork. It modernizes Python packaging, preserves the original `import mamba` interface, fixes several inherited issues, and documents limitations for scientific use. RC2 was the only public pre-release of 2.1.0. See the [changelog](CHANGELOG.md#210) for changes since RC2.

**Important limitations for quantitative work.** Dense isolated components can
cause native memory corruption and incorrect labels in [label3D](KNOWN-ISSUES.md#ki-011)
and, in the published 2.1.0, in [label](KNOWN-ISSUES.md#ki-010), including
measurements that call them internally. The 2D defect is fixed on `master`.
Avoid the affected paths on dense masks or highly fragmented partitions;
checking the final count is not a memory-safety check. See also the
[3D memory leaks](KNOWN-ISSUES.md#ki-012) and [slice consistency](KNOWN-ISSUES.md#ki-013),
[mixed stacks](KNOWN-ISSUES.md#ki-014), [stale pixel bytes](KNOWN-ISSUES.md#ki-015),
[TIFF import failures](KNOWN-ISSUES.md#ki-007) and [silent TIFF corruption](KNOWN-ISSUES.md#ki-009), [file loss on save](KNOWN-ISSUES.md#ki-024)
and [non-terminating segmentation](KNOWN-ISSUES.md#ki-016).
On SQUARE, [count holes independently](KNOWN-ISSUES.md#ki-027) when
foreground pixels touch diagonally. Check [cell distances](KNOWN-ISSUES.md#ki-020)
even for 8-bit partitions. Near the frame edge, both ordinary and
accelerated dodecagonal operators can lose pixels. See the
[padding and cropping procedure](KNOWN-ISSUES.md#ki-025).
Distinct watershed markers must not touch on the selected grid; areas can
change under transformations on equal-height plateaux. See [marker and plateau
precautions](KNOWN-ISSUES.md#touching-markers-and-plateau-symmetry).
Check [geodesic reachability](KNOWN-ISSUES.md#ki-029), [the center direction](KNOWN-ISSUES.md#ki-030) and [full masks](KNOWN-ISSUES.md#ki-052) before computing distances. [Empty-edge skeletons](KNOWN-ISSUES.md#ki-031) can lose centers. Check the [gain rule](KNOWN-ISSUES.md#ki-032) and keep [P iteration masks](KNOWN-ISSUES.md#ki-033) for temporal analysis.
Keep original data, use fresh outputs, and independently validate values
and measurements. See the [complete issue register](KNOWN-ISSUES.md).

## Development and technical review

Eduard Levin leads Mamba Morphology. He sets the scientific goals and
requirements, tests the software, and decides which changes to accept
and when to publish a release.

Under his direction, OpenAI’s Astra 6.2, Astra 6.3 and Sol 6.2 (via ChatGPT and Codex) work alongside Anthropic’s Claude Opus to analyze research papers on mathematical morphology and write code for the fork. Claude Opus drafted the initial development plan and wrote a patch for the C core used in the internal RC1 build.

The original Mamba Image code remains the work of its [original contributors](LICENSE).

Independent technical reviewers across releases include Kimi K3.1 Pro (MoonshotAI), GLM 5.4 (Z.ai), Qwen4 Max (Qwen), MiniMax M4 (MiniMax) and DeepSeek V4.1 Flash (DeepSeek). Findings are checked against the source code and reproducible tests before acceptance.

## Documentation

- [Installation and Miniconda checks](INSTALL.md)
- Mamba Morphology supplement in [English](doc/mamba-morphology-guide-en.md)
  and [Russian](doc/mamba-morphology-guide.md)
- [Known issues and workarounds](KNOWN-ISSUES.md) and [changelog](CHANGELOG.md)
- [Compatibility test matrix](doc/compatibility.md) and
  [GitHub Actions runs](https://github.com/sliderzzzzz-cyber/mamba-morphology/actions/workflows/compatibility.yml)
- [Mamba Image User Manual](doc/mamba-um/mamba-um.tex) by Nicolas Beucher and
  Serge Beucher. The original LaTeX source uses the figures and images in
  `doc/mamba-um` and the [style file](doc/style/mamba.sty) and graphics in
  `doc/style`. Make both directories available to LaTeX when building the manual.
  The [original documentation](https://github.com/nicolasBeucher/mamba-image/tree/31f605dbbf603c0103f8ae5d193e147947a3ff4a/doc)
  carries a [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) notice
  except where otherwise noted.

The changelog separates fixes for bugs inherited from Mamba Image 2.0.2
from fixes for issues introduced in this fork and from new features.
We follow Semantic Versioning. Compatible fixes go into 2.1.x, compatible new features into 2.2.0 and breaking public API changes into the next major version.

## Migrating from Mamba Image 2.0.2

Keep `import mamba` in your scripts. Use a fresh environment to avoid
conflicts with older installations. Choose the
`mamba-morphology` wheel that matches your CPython version and platform.
Run `python -m pip install <wheel-file>` with the actual wheel filename.
This uses the selected Python interpreter and skips the old Windows
installer's detection step. Python 3.6 is unsupported.

Each tested wheel includes the SWIG wrapper and native core. The source
build compiles the core directly into the Python extension. See [Miniconda setup](INSTALL.md#miniconda) and
[building from source](INSTALL.md#building-from-source).

Original Mamba Image reports cover [Python versions](https://github.com/nicolasBeucher/mamba-image/issues/1),
[Anaconda detection](https://github.com/nicolasBeucher/mamba-image/issues/2)
and [source builds](https://github.com/nicolasBeucher/mamba-image/issues/4).

## Installing 2.1.0

Choose a wheel from [the 2.1.0 release](https://github.com/sliderzzzzz-cyber/mamba-morphology/releases/tag/v2.1.0). The four wheels cover
standard CPython 3.12 and 3.13 on Windows x64 and Linux x86-64
(manylinux_2_28, glibc-based). Match the ABI and platform tags; source
compatibility testing does not imply wheel availability. Compare SHA-256 with
the manifest for the same release. The following Windows example assumes a
CPython 3.13 x64 wheel in the current directory; see [installation](INSTALL.md)
for details and other targets.

Before importing big-endian TIFFs, see [KI-007](KNOWN-ISSUES.md#ki-007)
and [KI-009](KNOWN-ISSUES.md#ki-009). A compressed signed image can load
with incorrect values and no warning.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install .\mamba_morphology-2.1.0-cp313-cp313-win_amd64.whl
.\.venv\Scripts\python.exe -I -c "import mamba; print(mamba.VERSION)"
```

The last command should print `2.1.0`.
The wheel includes the 2D and 3D packages, the display package and Mamba Shell.
The realtime add-on has its own build.

The source distribution (`.tar.gz`) is also suitable for building with a C
compiler. See [LICENSE](LICENSE) for the core library's original license and
copyright notices.

## About the original project

### mamba-image
Mamba actually stands for **MA**thematical **M**orphology li**B**r**A**ry and contains a very wide range 
of 2D and 3D operators based on mathematical morphology.

Mamba was created and is updated with the following philosophy:

* **Portable**, with support of multiple platforms and architectures
* **Simple**
* **Fast**
* Fit for **educational** purposes and for applications **prototyping**
* **Free** (through free licensing, see the about page)

This project contains the source code for the version 2 of the library.
