# Compatibility checks

The [Compatibility workflow](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/master/.github/workflows/compatibility.yml) tests the
current source on standard 64-bit CPython. These are test targets. A published
wheel requires the Python ABI and platform named in its filename.

[Release 2.1.0](https://github.com/sliderzzzzz-cyber/mamba-morphology/releases/tag/v2.1.0) contains a source distribution and four wheels for standard CPython 3.12 and 3.13 on Windows x64 and Linux x86-64 (manylinux_2_28, glibc 2.28 or later). There is no 3.14 wheel. [Distributions #3](https://github.com/sliderzzzzz-cyber/mamba-morphology/actions/runs/50533323763) built and tested the four final wheels from the same source archive at [52d3d2f](https://github.com/sliderzzzzz-cyber/mamba-morphology/commit/52d3d2fe0fd5e034f5d537fb8926fbb543163035). Each passed 836 tests. The additional interactive Tk and scientific checks were local to Windows x64 with CPython 3.13.

[Compatibility #18](https://github.com/sliderzzzzz-cyber/mamba-morphology/actions/runs/50532518907) tested that source commit across the matrix below. Neither workflow publishes packages.

| Runner | CPython | Pillow | Role |
| --- | --- | --- | --- |
| Windows Server 2025 | 3.12 | 11.1.0 | Core |
| Windows Server 2025 | 3.13 | 11.1.0, 12.x, 13.x (separate jobs) | Core |
| Ubuntu 24.04 | 3.12 | 11.1.0 | Core |
| Ubuntu 24.04 | 3.13 | 13.x | Core |
| Windows Server 2025 and Ubuntu 24.04 | 3.14 | 13.x | Experimental |

The six core jobs determine the workflow result. Review both experimental
jobs separately even when the overall check is green. This workflow does
not enforce branch protection, publish builds or change package requirements.
The matrix makes no claim about other Python distributions, architectures
or free-threaded builds.

## How to read a run

Pushes to `master` and pull requests targeting `master` start the workflow.
For a manual run, open [Actions → Compatibility](https://github.com/sliderzzzzz-cyber/mamba-morphology/actions/workflows/compatibility.yml),
select **Run workflow**, choose the branch and start the run.

1. Each job builds a source distribution and then a wheel from that archive.
   A separate step checks that the archive contains the documentation and
   that the local file references resolve before installing the wheel.
2. It installs the wheel, the selected Pillow version and `tifffile` into a
   fresh virtual environment. The installation log contains `pip check`
   and the resolved dependency versions. The 12.x and 13.x jobs follow
   the latest available compatible patch releases in those series.
3. The [test runner](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/master/.github/scripts/test_wheel.py) checks imports against
   the installed distribution, including the native extension. It runs the
   2D, 3D and display suites in a temporary directory, using Python's
   isolated mode. The runner enforces a historical minimum of 817 tests.
   Missing suites, skips and failures also fail the step. Compare the actual
   count with the 2.1.0 result of 836 (645 2D, 171 3D, 20 display).
4. Open the job summary for exact versions and counts. On failure, record
   the commit, job name, first failed step and traceback. A build or
   dependency failure can occur before any Mamba test runs.

Before a release, check the exact distribution files separately. The display
suite uses test doubles. Continue to verify real Tk windows, keyboard focus
and mouse-wheel behavior on Windows with Miniconda.
