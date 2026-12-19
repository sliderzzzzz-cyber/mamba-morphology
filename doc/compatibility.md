# Compatibility checks

The [Compatibility workflow](https://github.com/sliderzzzzz-cyber/mamba-morphology/blob/master/.github/workflows/compatibility.yml) tests the
current source on standard 64-bit CPython. These are test targets. A published
wheel still requires the Python ABI and platform named in its filename. For
[2.1.0rc2](https://github.com/sliderzzzzz-cyber/mamba-morphology/releases/tag/v2.1.0rc2)
that is CPython 3.13 on Windows x64. The internal RC3 trial built four
planned 2.1.0 targets: CPython 3.12 and 3.13 on Windows x64 and
manylinux_2_28 x86-64. The [Distributions workflow](https://github.com/sliderzzzzz-cyber/mamba-morphology/actions/workflows/distributions.yml)
requires the full SHA on master and tests each final wheel from one source
archive. Check the manifest and report of the separate 2.1.0 run; neither
workflow publishes binary files. Successful jobs on RC3 do not verify 2.1.0.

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
   isolated mode. The RC2 baseline is 817 tests. A missing suite, a smaller
   total below the runner baseline, a skipped test or an unsuccessful run
   fails the test step. The RC3 distribution trial discovered 831 tests;
   five watershed geometry tests added afterwards bring the expected 2.1.0
   total to 836 (645 2D, 171 3D, 20 display). Check the actual counts, not
   just the workflow conclusion.
4. Open the job summary for exact versions and counts. On failure, record
   the commit, job name, first failed step and traceback. A build or
   dependency failure can occur before any Mamba test runs.

Before a release, check the exact distribution files separately. The display
suite uses test doubles. Continue to verify real Tk windows, keyboard focus
and mouse-wheel behavior on Windows with Miniconda.
