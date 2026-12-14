"""KI-005: check documentation inside the sdist without extracting it."""
import argparse
import posixpath
import re
import tarfile
from urllib.parse import unquote, urlsplit


GUIDES = {
    "INSTALL.md",
    "CHANGELOG.md",
    "KNOWN-ISSUES.md",
    "doc/compatibility.md",
    "doc/mamba-morphology-guide.md",
    "doc/mamba-morphology-guide-en.md",
}
MANUAL = "doc/mamba-um/mamba-um.tex"
STYLE = "doc/style/mamba.sty"


def local_files(document, text):
    # The project uses inline Markdown links. External sites and fragment-only
    # references do not require a separate file in the distribution.
    for href in re.findall(r"\]\(([^)]+)\)", text):
        url = urlsplit(href)
        if not url.scheme and not url.netloc and url.path:
            yield posixpath.normpath(
                posixpath.join(posixpath.dirname(document), unquote(url.path))
            )


def check(archive):
    with tarfile.open(archive, "r:gz") as tar:
        # Ignore the versioned top-level directory, but never mix roots.
        members = [entry for entry in tar if entry.isfile() and entry.size]
        roots = {entry.name.partition("/")[0] for entry in members}
        if len(roots) != 1:
            raise ValueError(f"Expected one sdist root, found {roots}")
        files = {entry.name.partition("/")[2]: entry for entry in members}
        required = GUIDES | {"README.md", "LICENSE", MANUAL, STYLE}
        missing = required - files.keys()
        if missing:
            raise ValueError(f"Missing or empty documentation: {sorted(missing)}")

        def read(name):
            with tar.extractfile(files[name]) as stream:
                return stream.read().decode("utf-8")

        for name in sorted(GUIDES | {"README.md"}):
            links = set(local_files(name, read(name)))
            if name == "README.md" and GUIDES - links:
                raise ValueError(f"Missing local README links: {sorted(GUIDES - links)}")
            if links - files.keys():
                raise ValueError(f"{name} has missing targets: {sorted(links - files.keys())}")

        for name in (MANUAL, STYLE):
            graphics = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", read(name))
            for graphic in graphics:
                path = posixpath.join(posixpath.dirname(name), graphic)
                if path not in files:
                    raise ValueError(f"{name} refers to missing graphic: {path}")

    print("KI-005 OK: both supplements, local documentation links and manual graphics")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="Path to one .tar.gz source distribution")
    check(parser.parse_args().archive)
