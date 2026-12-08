# Single-step build of Mamba Image for modern Python 3 (pip install .).
# The C core is compiled directly into the extension module mamba._core
# (no separate libmamba / mamba.dll), SWIG is taken from PyPI at build time.
import glob, os, platform, re, shutil, struct, subprocess, sys
from setuptools import setup, Extension

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join("src")
INC = os.path.join(SRC, "include")
PKG = os.path.join(SRC, "python", "packages")

def run_swig():
    swig = shutil.which("swig")
    if swig is None:
        try:
            import swig as _swig  # PyPI 'swig' package
            swig = os.path.join(_swig.BIN_DIR, "swig")
        except Exception:
            sys.exit("SWIG not found: pip install swig")
    subprocess.check_call([swig, "-python", "-threads", "-I" + INC,
                           "-outdir", os.path.join(PKG, "mamba"),
                           "-o", os.path.join(SRC, "python", "swig", "mambaApi_wrap.c"),
                           os.path.join(SRC, "python", "swig", "mambaApi.i")])

if any(cmd in sys.argv for cmd in ("build_ext", "build", "bdist_wheel", "install", "develop", "editable_wheel")):
    run_swig()

macros = [("MB_BUILD", None)]
if struct.calcsize("P") == 4:
    macros.append(("VECTOR_32BIT", None))
if platform.machine().lower() in ("amd64", "x86_64", "x64") and os.name == "nt":
    macros.append(("__SSE2__", None))   # MSVC does not define it; always present on x64

core = Extension("mamba._core",
                 sources=[os.path.join(SRC, "python", "swig", "mambaApi_wrap.c")]
                         + sorted(glob.glob(os.path.join(SRC, "c-std", "*.c"))),
                 include_dirs=[INC],
                 define_macros=macros)

def version():
    for line in open(os.path.join(PKG, "mamba", "__init__.py")):
        m = re.search(r'VERSION\s*=\s*"([^"]+)"', line)
        if m:
            return m.group(1)

setup(name="mamba-morphology",
      version=version(),
      description="Mathematical morphology library (N. & S. Beucher), Python 3 revival",
      license="X11",
      python_requires=">=3.8",
      install_requires=["pillow"],
      ext_modules=[core],
      packages=["mamba", "mamba3D", "mambaShell", "mambaDisplay"],
      package_dir={"": PKG},
      package_data={"mambaShell": ["*.ico", "*.bmp"]})
