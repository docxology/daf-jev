"""Build output/figures/figure_registry.json for a manuscript candidate."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

FIG_OPEN = re.compile(r"^::: \{#fig:([a-z0-9_-]+)\}\s*$")
ALT = re.compile(r"^<!-- alt: (.+) -->\s*$")
CAPTION = re.compile(r"^(\*.*\*)\s*$")
NUMERIC = re.compile(r"^\d+[a-z]?_.+\.md$")


def main() -> int:
    if len(sys.argv) > 1:
        project = Path(sys.argv[1]).resolve()
    else:
        project = Path(__file__).resolve().parents[3]
    manuscript = project / "docs/manuscript"
    if not manuscript.is_dir():
        manuscript = project / "manuscript"
    output = project / "output" / "figures" / "figure_registry.json"
    registry: dict[str, dict[str, object]] = {}
    label = None
    alt = None
    caption = None
    index = 0
    for path in sorted(manuscript.glob("*.md")):
        if not NUMERIC.match(path.name):
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            opened = FIG_OPEN.match(line)
            if opened:
                label = opened.group(1)
                alt = caption = None
                continue
            if label is None:
                continue
            alt_match = ALT.match(line)
            if alt_match:
                alt = alt_match.group(1).strip()
                continue
            if line.strip().startswith("*") and not caption:
                caption = line.strip().strip("*").strip()
                continue
            if line.strip() == ":::":
                index += 1
                registry[f"fig:{label}"] = {
                    "figure_id": f"figure_{index:03d}",
                    "label": f"fig:{label}",
                    "caption": caption or "",
                    "filename": "",
                    "metadata": {"alt_text": alt or ""},
                }
                label = alt = caption = None
    rendered = sorted((output.parent / "mermaid_inline").glob("inline_mermaid_*.png"))
    if len(rendered) == len(registry):
        for record, path in zip(registry.values(), rendered, strict=True):
            record["filename"] = f"mermaid_inline/{path.name}"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(registry, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"registry={len(registry)} pngs={len(rendered)} -> {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
