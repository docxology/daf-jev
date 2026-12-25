"""Manuscript image references resolve in the checked-out repository."""
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("check_local_links", ROOT / "scripts/check_local_links.py")
assert SPEC is not None and SPEC.loader is not None
LINKS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(LINKS)


def test_manuscript_image_targets_resolve() -> None:
    assert LINKS.missing_targets(ROOT) == []
