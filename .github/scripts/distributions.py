"""Checks for the manual Distributions workflow. Run with python -I."""
from email.parser import BytesParser
import hashlib
from importlib import metadata
import json
import os
from pathlib import Path
import platform
import re
import runpy
import shutil
import struct
import subprocess
import sys
import sysconfig
import tarfile
import tempfile
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2]
INIT = Path("src/python/packages/mamba/__init__.py")
WINDOWS = "win_amd64"
LINUX = "manylinux_2_28_x86_64"
TARGETS = [(cp, plat) for cp in ("cp312", "cp313") for plat in (WINDOWS, LINUX)]
SUITES = {"testmamba", "testmamba3D", "testmambaDisplay"}
BASELINE = 831  # RC3


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def exact(directory, expected):
    found = {item.name for item in directory.iterdir()}
    require(found == expected, f"{directory}: expected {expected}, found {found}")


def version(text):
    value, = re.findall(r'^VERSION\s*=\s*"([^"]+)"', text, re.M)
    return value


VERSION = version((ROOT / INIT).read_text(encoding="utf-8"))
STEM = f"mamba_morphology-{VERSION}"


def check_metadata(data):
    info = BytesParser().parsebytes(data)
    require(info.get_all("Name") == ["mamba-morphology"], "Wrong project")
    require(info.get_all("Version") == [VERSION], f"Expected {VERSION}")


def source(directory, create=False):
    path = directory / (STEM + ".tar.gz")
    exact(directory, {path.name})
    digest = sha(path)
    if not create:
        require(digest == os.environ["SOURCE_SHA256"], "Source digest mismatch")
    with tarfile.open(path, "r:gz") as archive:
        check_metadata(archive.extractfile(f"{STEM}/PKG-INFO").read())
        init = archive.extractfile(f"{STEM}/{INIT.as_posix()}").read()
        require(version(init.decode()) == VERSION, "Wrong sdist VERSION")
    print(digest, path.name)
    if create:
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
            print(f"sha256={digest}", file=out)
    return path


def dependencies(binary, cp, plat):
    data = binary.read_bytes()
    if plat == WINDOWS:
        offset = struct.unpack_from("<I", data, 60)[0]
        require(data[offset:offset+6] == b"PE\0\0\x64\x86", "Expected AMD64 PE")
        vswhere = Path(os.environ["ProgramFiles(x86)"]) / "Microsoft Visual Studio/Installer/vswhere.exe"
        tools = subprocess.check_output([
            vswhere, "-latest", "-products", "*", "-requires",
            "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
            "-find", r"VC\Tools\MSVC\*\bin\Hostx64\x64\dumpbin.exe",
        ], text=True).splitlines()
        output = subprocess.check_output([tools[0], "/DEPENDENTS", binary], text=True)
        deps = set(re.findall(r"^\s*([\w.-]+\.dll)\s*$", output.lower(), re.M))
        runtime = f"python{cp[2:]}.dll"
        allowed = {runtime, "kernel32.dll", "vcruntime140.dll", "vcruntime140_1.dll", "ucrtbase.dll"}
        require(runtime in deps and all(x in allowed or x.startswith("api-ms-win-crt-")
                                        for x in deps), f"Unexpected DLLs: {deps}")
    else:
        require(data[:6] == b"\x7fELF\x02\x01" and data[18:20] == b"\x3e\0",
                "Expected x86-64 ELF")
        output = subprocess.check_output(["readelf", "-d", binary], text=True)
        deps = set(re.findall(r"\(NEEDED\).*?\[(.*?)\]", output))
        allowed = {"libc.so.6", "libm.so.6", "libpthread.so.0", "libgcc_s.so.1", "libdl.so.2"}
        require(deps and deps <= allowed, f"Unexpected shared libraries: {deps}")
    print(output)
    return sorted(deps)


def wheel(directory, cp, plat, inspect=False):
    tag = f"{cp}-{cp}-{plat}"
    path = directory / f"{STEM}-{tag}.whl"
    exact(directory, {path.name} if inspect else {path.name, "report.json"})
    with ZipFile(path) as z:
        names = z.namelist()
        require(len(names) == len(set(names)) and not z.testzip(), f"Invalid ZIP: {path}")
        check_metadata(z.read(f"{STEM}.dist-info/METADATA"))
        info = BytesParser().parsebytes(z.read(f"{STEM}.dist-info/WHEEL"))
        require(info.get_all("Tag") == [tag] and info["Root-Is-Purelib"] == "false", tag)
        require(version(z.read("mamba/__init__.py").decode()) == VERSION, path)
        require("mamba/core.py" in names, "Missing SWIG wrapper")
        suffix = (f".{cp}-win_amd64.pyd" if plat == WINDOWS
                  else f".cpython-{cp[2:]}-x86_64-linux-gnu.so")
        native = [n for n in names if re.search(r"\.(pyd|dll|so)(\.|$)", n)]
        require(native == ["mamba/_core" + suffix], f"Unexpected native files: {native}")
        if inspect:
            with tempfile.TemporaryDirectory() as tmp:
                return path, dependencies(Path(z.extract(native[0], tmp)), cp, plat)
    return path


def identity():
    return dict(commit=os.environ["GITHUB_SHA"], run=os.environ["GITHUB_RUN_ID"],
                attempt=os.environ["GITHUB_RUN_ATTEMPT"], version=VERSION,
                source_sha256=os.environ["SOURCE_SHA256"])


def installed():
    """Executed by the consumer interpreter, with neither checkout nor cwd on sys.path."""
    require(sys.prefix != sys.base_prefix and not Path.cwd().is_relative_to(ROOT),
            "Expected an external virtual environment")
    dist = metadata.distribution("mamba-morphology")
    require(dist.version == VERSION, "Wrong installed version")
    origin = json.loads(dist.read_text("direct_url.json"))
    require(origin["archive_info"]["hashes"]["sha256"] == sys.argv[2], "Wrong wheel installed")
    suite = runpy.run_path(str(Path(__file__).with_name("test_wheel.py")))
    # Windows may spell the venv path with an 8.3 alias in sys.prefix.
    prefix = Path(sys.prefix).resolve()
    for name in ("mamba", "mamba.core", "mamba3D", "mambaDisplay", "mamba._core"):
        path = Path(sys.modules[name].__file__).resolve()
        require(path.is_relative_to(prefix), f"Foreign import: {path}")
        print(name, path.relative_to(prefix))
    # Includes the repository's RECORD, extension and VERSION checks.
    sys.exit(suite["main"]())


def test():
    cp, plat = os.environ["ABI"], os.environ["PLATFORM"]
    require((cp, plat) in TARGETS and platform.python_implementation() == "CPython"
            and cp == f"cp{sys.version_info.major}{sys.version_info.minor}"
            and not sysconfig.get_config_var("Py_GIL_DISABLED")
            and struct.calcsize("P") == 8 and platform.machine().lower() in ("amd64", "x86_64")
            and sys.platform == ("win32" if plat == WINDOWS else "linux"), "Wrong interpreter")
    path, deps = wheel(Path("final"), cp, plat, inspect=True)
    digest = sha(path)
    with tempfile.TemporaryDirectory() as work:
        env = Path(work) / "consumer"
        subprocess.run([sys.executable, "-I", "-m", "venv", env], cwd=work, check=True)
        python = env / ("Scripts/python.exe" if plat == WINDOWS else "bin/python")
        pip = [python, "-I", "-m", "pip"]
        subprocess.run([*pip, "install", "--only-binary=:all:", path.resolve(), "tifffile"],
                       cwd=work, check=True)
        subprocess.run([*pip, "check"], cwd=work, check=True)
        packages = subprocess.check_output([*pip, "list", "--format=json"], cwd=work)
        result = subprocess.run([python, "-I", "-X", "utf8", Path(__file__).resolve(), "installed", digest],
                                cwd=work, stdout=subprocess.PIPE, encoding="utf-8")
        print(result.stdout)
        result.check_returncode()

    counts = {k: int(v) for k, v in re.findall(r"^(\w+): (\d+) tests$", result.stdout, re.M)}
    total, skipped = re.search(r"\*\*(\d+) tests\*\*.*?(\d+) skipped", result.stdout).groups()
    require(set(counts) == SUITES and min(counts.values()) > 0 and
            sum(counts.values()) == int(total) >= BASELINE and int(skipped) == 0,
            f"Unexpected test coverage: {counts}, {total} run, {skipped} skipped")
    require(sha(path) == digest, "Wheel changed during tests")
    report = dict(**identity(), file=path.name, sha256=digest, dependencies=deps,
                  python=sys.version, system=platform.platform(), packages=json.loads(packages),
                  tests=counts, total=int(total), skipped=int(skipped), pip_check="passed")
    if plat == LINUX:
        report["image"] = os.environ["BUILD_IMAGE"]
    path.with_name("report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def collect():
    root = Path("inputs")
    prefix = f"input-{os.environ['GITHUB_RUN_ATTEMPT']}-"
    exact(root, {prefix + "source"} | {f"{prefix}{cp}-{p}" for cp, p in TARGETS})
    files = [source(root / (prefix + "source"))]
    reports = []
    for cp, plat in TARGETS:
        directory = root / f"{prefix}{cp}-{plat}"
        path = wheel(directory, cp, plat)
        report = json.loads((directory / "report.json").read_text(encoding="utf-8"))
        expected = dict(**identity(), file=path.name, sha256=sha(path), skipped=0, pip_check="passed")
        require(all(report[k] == v for k, v in expected.items()), f"Report mismatch: {path}")
        require(set(report["tests"]) == SUITES and min(report["tests"].values()) > 0 and
                sum(report["tests"].values()) == report["total"] >= BASELINE, path)
        reports.append(report)
        files.append(path)

    require(len({sha(p) for p in files}) == 5, "Duplicate distribution")
    dest = Path("bundle")
    dest.mkdir()
    for path in files:
        shutil.copyfile(path, dest / path.name)
    (dest / "report.json").write_text(
        json.dumps(dict(**identity(), source=files[0].name, wheels=reports), indent=2) + "\n",
        encoding="utf-8")
    manifest = "".join(f"{sha(p)}  {p.name}\n" for p in sorted(files))
    (dest / "SHA256SUMS.txt").write_text(manifest, encoding="ascii", newline="\n")
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
        print(f"## {VERSION} at {identity()['commit']}\n", file=out)
        print(f"Run {identity()['run']}, attempt {identity()['attempt']}\n", file=out)
        for report in reports:
            print(f"- {report['file']} ({report['total']} tests, {report['skipped']} skipped)", file=out)
        print("\n### SHA256SUMS.txt\n", file=out)


if __name__ == "__main__":
    commands = {"source": lambda: source(Path("source"), create=True),
                "verify": lambda: source(Path("source")),
                "test": test, "installed": installed, "collect": collect}
    commands[sys.argv[1]]()
