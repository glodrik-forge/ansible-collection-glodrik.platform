# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
"""The collection's version, for the release workflow (.github/workflows/release.yml).

    release.py check           galaxy.yml and the roles have the same version
    release.py set VERSION     writes VERSION into all of them; it must be newer than every release
    release.py notes VERSION   VERSION's section of CHANGELOG.md

A release is the git tag 1.0.2 (semantic versioning, as Galaxy wants it).
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VERSION = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
FILES = (
    (ROOT / "galaxy.yml", re.compile(r"(?m)^version: (\S+)$")),
    *((path, re.compile(r"(?m)^version: (\S+)$")) for path in sorted((ROOT / "roles").glob("*/.docsible"))),
)


def versions() -> dict[str, str]:
    out = {}
    for path, pattern in FILES:
        found = pattern.findall(path.read_text())
        if len(found) != 1:
            sys.exit(f"{path.relative_to(ROOT)}: one version expected, {len(found)} found")
        out[str(path.relative_to(ROOT))] = found[0]
    return out


def key(version: str) -> tuple[int, ...]:
    if not VERSION.match(version):
        sys.exit(f"{version!r} isn't a version like 1.0.2")
    return tuple(int(x) for x in version.split("."))


def check() -> None:
    found = versions()
    if len(set(found.values())) != 1:
        sys.exit("the versions differ:\n" + "\n".join(f"  {f}: {v}" for f, v in found.items()))


def set_version(version: str) -> None:
    tags = subprocess.run(["git", "tag", "--list"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    last = max((t for t in tags.split() if VERSION.match(t)), key=key, default=None)
    if last and key(version) <= key(last):
        sys.exit(f"{version} isn't newer than the latest release, {last}")
    check()
    if key(version) < key(next(iter(versions().values()))):
        sys.exit(f"{version} is older than galaxy.yml's version")
    for path, pattern in FILES:
        path.write_text(pattern.sub(lambda m: m[0].replace(m[1], version), path.read_text()))
    if set(versions().values()) != {version}:
        sys.exit("not every file took the version")


def notes(version: str) -> str:
    """antsibull-changelog's section of the version, without its anchors and escapes."""
    heading = "## v" + version.replace(".", r"\.")
    lines = (ROOT / "CHANGELOG.md").read_text().splitlines()
    if heading not in lines:
        sys.exit(f"CHANGELOG.md has no section for {version}")
    body = []
    for line in lines[lines.index(heading) + 1 :]:
        if line.startswith("## "):
            break
        if not line.startswith("<a id="):
            body.append(re.sub(r"\\([.!#()\-_*+{}\[\]>|'])", r"\1", line))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(body)).strip()


def main() -> None:
    command, *args = sys.argv[1:] or [""]
    if command == "check" and not args:
        check()
    elif command == "set" and len(args) == 1:
        set_version(args[0])
    elif command == "notes" and len(args) == 1:
        print(notes(args[0]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
