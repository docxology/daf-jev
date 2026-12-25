#!/usr/bin/env python3
"""Check that relative Markdown image targets resolve in the checkout."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SURFACES = ("docs", "web", "output/manuscript")
IMAGE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)(?:\s+[^)]*)?\)")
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


def main() -> int:
    missing = missing_targets()
    for entry in missing:
        print(entry)
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
