# Mamba Morphology

Mamba Morphology continues the development of
[Mamba Image](https://github.com/nicolasBeucher/mamba-image),
a Python and C library for mathematical morphology.

The first milestone is a reproducible build for modern Python that preserves
the original algorithms and the `import mamba` interface.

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
In RC1 and RC2, before comparing measurements across grids, check the
[grid workaround](KNOWN-ISSUES.md#grid-workaround) for `ultimateBuildOpening`
and `diameterLabelling`.

## Installing the 2.1.0rc3 review build on Windows

RC3 is an unpublished candidate. Use the local wheel for standard CPython
3.13 on Windows x64. Check its SHA-256 against the review manifest using
[the installation instructions](INSTALL.md). Open PowerShell in the wheel
directory with Python 3.13 selected.

Before importing big-endian TIFFs, see [KI-007](KNOWN-ISSUES.md#ki-007)
and [KI-009](KNOWN-ISSUES.md#ki-009). A compressed signed image can load
with incorrect values and no warning.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install .\mamba_morphology-2.1.0rc3-cp313-cp313-win_amd64.whl
.\.venv\Scripts\python.exe -I -c "import mamba; print(mamba.VERSION)"
```

The last command should print `2.1.0rc3`. The distribution is called
`mamba-morphology`; existing scripts can continue to use `import mamba`.
A fresh environment avoids a package-name collision with older Mamba installations.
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
