#!/usr/bin/env python3
"""Check local Markdown link and image targets in docs, web, and output/manuscript.

Image references must resolve to files. Relative Markdown links must resolve
inside the checkout. Root-relative links (starting with ``/``) are accepted
only inside the checked-in upstream TypeSafe documentation mirror
(``docs/reference/``), whose targets are defined by
``docs/reference/MANIFEST.json`` and resolve against its ``base_url``
(``https://docs.typesafe.ai``). Any root-relative link outside that documented
mirror is reported as an unresolved local target.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SURFACES = ("docs", "web", "output/manuscript")
IMAGE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)(?:\s+[^)]*)?\)")
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+[^)]*)?\)")
MIRROR = Path("docs/reference")
FENCED_CODE = re.compile(r"^[ \t]*(```|~~~).*?^[ \t]*\1[ \t]*$", re.MULTILINE | re.DOTALL)


def missing_targets(root: Path = ROOT) -> list[str]:
    """Return ``file -> target`` entries for unresolved relative image links."""
    missing: list[str] = []
    for surface in SURFACES:
        directory = root / surface
        if not directory.is_dir():
            continue
        for path in sorted(directory.rglob("*.md")):
            text = FENCED_CODE.sub("", path.read_text(encoding="utf-8"))
            for match in IMAGE.finditer(text):
                target = match.group(1).strip("<>")
                if target.startswith(("http://", "https://", "data:", "mailto:", "#")):
                    continue
                relative = target.split("#", 1)[0]
                if not relative:
                    continue
                if not (path.parent / relative).resolve().is_file():
                    missing.append(f"{path.relative_to(root)} -> {target}")
    return missing


def markdown_link_issues(root: Path = ROOT) -> list[str]:
    """Return ``file -> target`` entries for unresolved local Markdown links."""
    issues: list[str] = []
    directories = [root / "docs", root / "web", root / "output" / "manuscript"]
    for directory in directories:
        if not directory.is_dir():
            continue
        for path in sorted(directory.rglob("*.md")):
            text = FENCED_CODE.sub("", path.read_text(encoding="utf-8"))
            rel_path = path.relative_to(root)
            in_mirror = rel_path.is_relative_to(MIRROR)
            for match in LINK.finditer(text):
                target = match.group(1).strip("<>")
                if target.startswith(("http://", "https://", "data:", "mailto:", "#")):
                    continue
                relative = target.split("#", 1)[0].split("?", 1)[0]
                if not relative:
                    continue
                if relative.startswith("/"):
                    if in_mirror:
                        continue
                    issues.append(f"{rel_path} -> {target} (root-relative link outside upstream mirror)")
                    continue
                if not (path.parent / relative).exists():
                    issues.append(f"{rel_path} -> {target}")
    return issues


def main() -> int:
    missing = missing_targets()
    issues = markdown_link_issues()
    for entry in [*missing, *issues]:
        print(entry)
    return 1 if (missing or issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
