# Mamba Morphology

Mamba Morphology continues the development of
[Mamba Image](https://github.com/nicolasBeucher/mamba-image),
a Python and C library for mathematical morphology.

The first milestone is a reproducible build for modern Python that preserves
the original algorithms and the `import mamba` interface.

[User guide (Russian): Mamba Morphology supplement](doc/mamba-morphology-guide.md)

## Installing 2.1.0rc1 on Windows

The pre-release wheel targets 64-bit Windows and 64-bit CPython 3.13.
Download `mamba_morphology-2.1.0rc1-cp313-cp313-win_amd64.whl` from the
[GitHub releases page](https://github.com/sliderzzzzz-cyber/mamba-morphology/releases).
Open PowerShell in the folder containing the wheel. With Python 3.13 selected,
create a fresh environment and install the wheel:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install .\mamba_morphology-2.1.0rc1-cp313-cp313-win_amd64.whl
.\.venv\Scripts\python.exe -c "import mamba; print(mamba.VERSION)"
```

The last command should print `2.1.0rc1`. The distribution is called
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
