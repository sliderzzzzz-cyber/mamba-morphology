"""Run the repository suite against an installed Mamba Morphology wheel."""
from importlib import metadata
from importlib.machinery import EXTENSION_SUFFIXES
import os
from pathlib import Path
import platform
import sys
import tempfile
import unittest

import PIL
import numpy
import tifffile

import mamba
import mamba._core
import mamba3D
import mambaDisplay


ROOT = Path(__file__).resolve().parents[2]
TEST_DIR = ROOT / "test"
SUITES = ("testmamba", "testmamba3D", "testmambaDisplay")
BASELINE = 817  # 2.1.0rc2. Review any reduction in discovered coverage.


def report(line):
    print(line, flush=True)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as stream:
            print(line, file=stream)
            print(file=stream)


def check_installation():
    dist = metadata.distribution("mamba-morphology")
    if dist.version != mamba.VERSION:
        raise RuntimeError(f"Metadata {dist.version} differs from module {mamba.VERSION}")
    files = {dist.locate_file(entry).resolve() for entry in dist.files or ()}
    for module in (mamba, mamba3D, mambaDisplay, mamba._core):
        path = Path(module.__file__).resolve()
        print(module.__name__, path, flush=True)
        if path not in files or path.is_relative_to(ROOT / "src"):
            raise RuntimeError(f"Unexpected import path: {path}")
    if not mamba._core.__file__.endswith(tuple(EXTENSION_SUFFIXES)):
        raise RuntimeError("The native extension did not load")
    report(f"**{platform.system()} {platform.machine()}** · "
           f"CPython {platform.python_version()} · Pillow {PIL.__version__} · "
           f"NumPy {numpy.__version__} · tifffile {tifffile.__version__} · "
           f"Mamba Morphology {dist.version}")


def main():
    check_installation()
    loader = unittest.TestLoader()
    tests = unittest.TestSuite()
    for name in SUITES:
        group = loader.discover(str(TEST_DIR / name), pattern="test*.py",
                                top_level_dir=str(TEST_DIR))
        count = group.countTestCases()
        print(f"{name}: {count} tests", flush=True)
        if not count:
            raise RuntimeError(f"No tests discovered in {name}")
        tests.addTests(group)

    result = unittest.TextTestRunner(verbosity=2).run(tests)
    report(f"**{result.testsRun} tests** · {len(result.failures)} failures · "
           f"{len(result.errors)} errors · {len(result.skipped)} skipped · "
           f"{len(result.expectedFailures)} expected failures · "
           f"{len(result.unexpectedSuccesses)} unexpected successes")
    if result.testsRun < BASELINE:
        raise RuntimeError(f"Only {result.testsRun} tests ran, expected at least {BASELINE}")
    return 0 if result.wasSuccessful() and not result.skipped else 1


if __name__ == "__main__":
    previous = Path.cwd()
    with tempfile.TemporaryDirectory() as work:
        try:
            os.chdir(work)
            status = main()
        finally:
            os.chdir(previous)
    sys.exit(status)
