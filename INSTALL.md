# Installing Mamba Morphology 2.1.0rc3 on Windows x64

RC3 is a local review build for standard CPython 3.13. Use the exact wheel
and its SHA-256 from the same review manifest. If you have only the source
archive, see [Building from source](#building-from-source). A rebuild has
its own checksum.

## Miniconda

Open Anaconda PowerShell Prompt in the wheel directory. Select a new environment name if `mm-rc3` already exists. This installation needs network access to the configured conda channels.

```powershell
$wheel = '.\mamba_morphology-2.1.0rc3-cp313-cp313-win_amd64.whl'
$expected = (Read-Host 'Paste the SHA-256 for the RC3 wheel from the manifest').Trim()
if ($expected -notmatch '^[0-9a-fA-F]{64}$' -or (Get-FileHash $wheel -Algorithm SHA256).Hash -ne $expected) { throw 'Wrong wheel or checksum' }
conda create -n mm-rc3 python=3.13 pip tk pillow -y
conda activate mm-rc3
python -I -c "import sys, struct, tkinter; assert sys.version_info[:2] == (3,13) and struct.calcsize('P') == 8; print(sys.executable)"
python -I -m pip install --no-index $wheel
python -I -m pip check
python -I -c "import mamba, mamba3D, mamba._core; from importlib.metadata import version; assert mamba.VERSION == version('mamba-morphology') == '2.1.0rc3'; print(mamba.VERSION, mamba._core.__file__)"
```

Run each command only after the previous one succeeds. Verify the interpreter path points to `mm-rc3` before installing. Expect `No broken requirements found.`, version `2.1.0rc3` and a native module path inside that environment. If the DLL loader fails, check the x64 Microsoft Visual C++ runtime. The wheel includes 2D and 3D operators, display tools and Mamba Shell. The realtime extension is separate.

For the full test suite, use the matching source checkout with its `test`
and `.github/scripts` directories. Install the recorded Pillow, NumPy and
tifffile versions in the test environment. From the checkout root run
`python -I -m pip check` and `python -I .github/scripts/test_wheel.py`.
The automated display tests use test doubles.

## Quick input check

With an English keyboard layout, run the following in a fresh interactive Python session. Enter the calls one at a time, closing each dialog before the next call.

```python
import mamba
from mambaDisplay import extra
left = mamba.imageMb(256, 8, 8)
right = mamba.imageMb(left)
labels = mamba.imageMb(left, 32)
mamba.drawSquare(left, (0, 0, 111, 7), 220)
mamba.drawSquare(right, (144, 0, 255, 7), 220)
left.show()
# Test the zoom limit below before continuing.
left.hide()
extra.dynamicThreshold(left)
extra.interactiveSegment(left, labels)
extra.superpose(left, right)
```

In the standard viewer, test the strip before opening the dialogs. Focus each dialog and keep the pointer over the image. Press `a` until the title shows 12%. Another `a` should leave the strip visible. Press `z` to reach 25%. Scroll down one notch twice to reach and hold the limit, then up once to return to 25%. In `superpose` press Space twice. The bright side should change and then return. No Tk callback traceback should appear.

For the initial scale check, repeat the three `extra` calls with a 64 × 256
image and matching outputs. Each should open at 200% (128 × 512 pixels)
with the default bounds. Use two different grayscale images for the Space test.

## Building from source

From the unpacked directory containing `pyproject.toml`, run
`python -m pip wheel --no-deps . -w dist`. The build downloads its Python
build requirements unless they are already available locally.

The source distribution requires a suitable compiler and build tools. On Windows, use MSVC with the x64 C++ tools and Windows SDK. The isolated build installs setuptools and SWIG. To build a wheel, run `python -m pip wheel --no-deps .\mamba_morphology-2.1.0rc3.tar.gz -w .\dist`. A local rebuild can have a different hash. Use the supplied wheel to reproduce the review checks.

See the [user guide](doc/mamba-morphology-guide-en.md) and [known issues](KNOWN-ISSUES.md).
