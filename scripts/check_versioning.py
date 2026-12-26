#!/usr/bin/env python3
"""Check version consistency across repository metadata.

Checks pyproject.toml (or package.json for Node repositories),
package ``__version__`` when a package is present, CITATION.cff, and the
newest released heading in CHANGELOG.md.
"""

from __future__ import annotations

import argparse
import json
import re
import tomllib
from pathlib import Path

VERSION_PATTERN = re.compile(
    r"^(?:\d{4}\.\d{1,2}\.\d{1,2}(?:\.\d+)?|\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?)$"
)
_CITATION_VERSION = re.compile(r'^version:\s*["\']?([^"\'\s#]+)', re.MULTILINE)
_PACKAGE_VERSION = re.compile(r'^__version__\s*=\s*["\']([^"\']+)["\']', re.MULTILINE)
_CHANGELOG_HEADING = re.compile(r"^##\s+\[?([^\]\s]+)\]?", re.MULTILINE)


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def pyproject_version(root: Path) -> str | None:
    path = root / "pyproject.toml"
    if not path.is_file():
        return None
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return None
    project = data.get("project")
    if not isinstance(project, dict):
        return None
    version = project.get("version")
    return version if isinstance(version, str) else None


def package_json_version(root: Path) -> str | None:
    path = root / "package.json"
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    version = data.get("version")
    return version if isinstance(version, str) else None


def package_version(
    root: Path, package: str | None = None
) -> tuple[str | None, str | None]:
    candidates: list[Path] = []
    if package:
        candidates.extend([root / "src" / package, root / package])
    else:
        src = root / "src"
        if src.is_dir():
            candidates.extend(sorted(p for p in src.iterdir() if p.is_dir()))
        candidates.extend(
            sorted(
                p
                for p in root.iterdir()
                if p.is_dir()
                and p.name
                not in {
                    "tests",
                    "scripts",
                    "docs",
                    "output",
                    "data",
                    "examples",
                    "vendor",
                    ".git",
                }
                and not p.name.startswith(".")
            )
            if root.is_dir()
            else []
        )
    for candidate in candidates:
        init = candidate / "__init__.py"
        if init.is_file():
            match = _PACKAGE_VERSION.search(
                init.read_text(encoding="utf-8", errors="replace")
            )
            if match:
                return candidate.name, match.group(1)
    return None, None


def citation_version(root: Path) -> str | None:
    match = _CITATION_VERSION.search(_read(root / "CITATION.cff"))
    return match.group(1) if match else None


def citation_fields(root: Path) -> dict[str, bool]:
    text = _read(root / "CITATION.cff")
    return {
        "title": bool(re.search(r"^title:\s*\S", text, re.MULTILINE)),
        "authors": bool(re.search(r"^authors:\s*$", text, re.MULTILINE)),
        "license": bool(re.search(r"^license:\s*\S", text, re.MULTILINE)),
        "repository-code": bool(
            re.search(r"^repository-code:\s*\S", text, re.MULTILINE)
        ),
    }


def changelog_versions(root: Path) -> list[str]:
    versions: list[str] = []
    for match in _CHANGELOG_HEADING.finditer(_read(root / "CHANGELOG.md")):
        value = match.group(1).strip()
        if value.lower() != "unreleased":
            versions.append(value)
    return versions


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[1]
    )
    parser.add_argument("--package", default=None)
    args = parser.parse_args(argv)
    root = args.root.resolve()
    checks: list[tuple[str, str, bool, str]] = []

    recorded = pyproject_version(root)
    json_version = package_json_version(root)
    if recorded is None and json_version is not None:
        recorded = json_version
    checks.append(
        ("versioning.pyproject", "required", bool(recorded), f"version: {recorded!r}")
    )
    checks.append(
        (
            "versioning.format",
            "required",
            bool(recorded and VERSION_PATTERN.match(recorded)),
            f"version {recorded!r} should be SemVer (X.Y.Z) or CalVer (YYYY.MM.DD[.N])",
        )
    )
    if json_version is not None:
        checks.append(
            (
                "versioning.package.json",
                "required",
                json_version == recorded,
                f"package.json version: {json_version!r} vs {recorded!r}",
            )
        )

    pkg_name, module_version = package_version(root, args.package)
    if pkg_name is not None:
        checks.append(
            (
                "versioning.package",
                "required",
                module_version == recorded,
                f"{pkg_name}.__version__={module_version!r} vs {recorded!r}",
            )
        )
    else:
        checks.append(
            ("versioning.package", "recommended", False, "no package __version__ found")
        )

    cited = citation_version(root)
    checks.append(
        (
            "versioning.citation",
            "required",
            cited == recorded,
            f"CITATION.cff version: {cited!r}",
        )
    )
    for key, present in citation_fields(root).items():
        checks.append(
            (
                f"versioning.citation.{key}",
                "required",
                present,
                f"CITATION.cff field {key!r}",
            )
        )

    versions = changelog_versions(root)
    newest = versions[0] if versions else None
    checks.append(
        (
            "versioning.changelog.latest",
            "required",
            newest == recorded,
            f"newest CHANGELOG release {newest!r} vs {recorded!r}",
        )
    )
    changelog_text = _read(root / "CHANGELOG.md")
    checks.append(
        (
            "versioning.changelog.unreleased",
            "recommended",
            "## [Unreleased]" in changelog_text or "## Unreleased" in changelog_text,
            "CHANGELOG should keep an Unreleased section",
        )
    )

    failed = False
    for name, level, ok, detail in checks:
        mark = "PASS" if ok else ("FAIL" if level == "required" else "WARN")
        if not ok and level == "required":
            failed = True
        print(f"[{mark}] {name}: {detail}")
    print(f"version={recorded} package={pkg_name} ok={not failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
