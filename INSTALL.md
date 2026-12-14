# Installing Mamba Morphology 2.1.0rc2 on Windows x64

Download the [CPython 3.13 wheel](https://github.com/sliderzzzzz-cyber/mamba-morphology/releases/download/v2.1.0rc2/mamba_morphology-2.1.0rc2-cp313-cp313-win_amd64.whl) and [checksums](https://github.com/sliderzzzzz-cyber/mamba-morphology/releases/download/v2.1.0rc2/SHA256SUMS.txt) into the same folder. Use a new environment to avoid conflicts with older packages that also provide `import mamba`.

These instructions refer to the published RC2 files. If you have unpacked a
source archive, see [Building from source](#building-from-source) below.

## Miniconda

Open Anaconda PowerShell Prompt in the download folder. Select a new environment name if `mm-rc2` already exists. This installation needs network access to the configured conda channels.

```powershell
$wheel = '.\mamba_morphology-2.1.0rc2-cp313-cp313-win_amd64.whl'
if ((Get-FileHash $wheel -Algorithm SHA256).Hash -ne 'ea9fd9210db280df830a900a284130669aa40374dd35ae824a9baa8c15fea560') { throw 'Wrong wheel' }
conda create -n mm-rc2 python=3.13 pip tk pillow -y
conda activate mm-rc2
python -I -c "import sys, struct, tkinter; assert sys.version_info[:2] == (3,13) and struct.calcsize('P') == 8; print(sys.executable)"
python -I -m pip install --no-index $wheel
python -I -m pip check
python -I -c "import mamba, mamba3D, mamba._core; from importlib.metadata import version; assert mamba.VERSION == version('mamba-morphology') == '2.1.0rc2'; print(mamba.VERSION, mamba._core.__file__)"
```

Run each command only after the previous one succeeds. Verify the interpreter path points to `mm-rc2` before installing. Expect `No broken requirements found.`, version `2.1.0rc2` and a native module path inside that environment. If the DLL loader fails, check the x64 Microsoft Visual C++ runtime. The wheel includes 2D and 3D operators, display tools and Mamba Shell. The realtime extension is separate.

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
extra.dynamicThreshold(left)
extra.interactiveSegment(left, labels)
extra.superpose(left, right)
```

Focus each dialog and keep the pointer over the image. Press `a` until the title shows 12%. Another `a` should leave the strip visible. Press `z` to reach 25%. Scroll down one notch twice to reach and hold the limit, then up once to return to 25%. In `superpose` press Space twice. The bright side should change and then return. No Tk callback traceback should appear.

## Building from source

From the unpacked directory containing `pyproject.toml`, run
`python -m pip wheel --no-deps . -w dist`. The build downloads its Python
build requirements unless they are already available locally.

The [source distribution](https://github.com/sliderzzzzz-cyber/mamba-morphology/releases/download/v2.1.0rc2/mamba_morphology-2.1.0rc2.tar.gz) requires a suitable compiler and build tools. On Windows, use MSVC with the x64 C++ tools and Windows SDK. The isolated build installs setuptools and SWIG. To build a wheel, run `python -m pip wheel --no-deps .\mamba_morphology-2.1.0rc2.tar.gz -w .\dist`. A local rebuild can have a different hash. Use the supplied wheel to reproduce the release checks.

See the [user guide](doc/mamba-morphology-guide-en.md) and [known issues](KNOWN-ISSUES.md).
