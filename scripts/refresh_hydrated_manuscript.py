#!/usr/bin/env python3
"""Refresh docs/manuscript/hydrated/ from tokenized sources and the token map."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
MANUSCRIPT = ROOT / "docs" / "manuscript"
TOKENS = ROOT / "output" / "data" / "manuscript_variables.json"
PLACEHOLDER = re.compile(r"\{\{([^{}]+)\}\}")


def main() -> int:
    config = yaml.safe_load((MANUSCRIPT / "config.yaml").read_text(encoding="utf-8"))
    files = [f.removeprefix("hydrated/") for f in config.get("files", []) if f.startswith("hydrated/")]
    if not files:
        print("config.yaml has no hydrated/ entries", file=sys.stderr)
        return 2
    if not TOKENS.is_file():
        print(f"missing token map {TOKENS}; run scripts/z_generate_manuscript_variables.py first", file=sys.stderr)
        return 1
    variables = json.loads(TOKENS.read_text(encoding="utf-8"))
    for name in files:
        source = MANUSCRIPT / name
        text = source.read_text(encoding="utf-8")
        def substitute(match: re.Match[str]) -> str:
            key = match.group(1).strip()
            if key not in variables:
                raise KeyError(key)
            return str(variables[key])
        resolved = PLACEHOLDER.sub(substitute, text)
        resolved = resolved.replace("](../../output/figures/", "](../../../output/figures/")
        if "{{" in resolved:
            print(f"unresolved placeholder in {source}", file=sys.stderr)
            return 1
        target = MANUSCRIPT / "hydrated" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(resolved, encoding="utf-8")
        print(f"refreshed hydrated/{name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
