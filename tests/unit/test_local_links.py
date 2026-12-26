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


def test_local_markdown_links_resolve() -> None:
    assert LINKS.markdown_link_issues(ROOT) == []


def test_root_relative_upstream_links_are_scoped_to_reference_mirror(tmp_path: Path) -> None:
    (tmp_path / "docs" / "reference").mkdir(parents=True)
    (tmp_path / "docs" / "reference" / "cookbooks.md").write_text("[primitives](/primitives)\n", encoding="utf-8")
    (tmp_path / "docs" / "guide.md").write_text("[bad](/outside-mirror)\n", encoding="utf-8")
    issues = LINKS.markdown_link_issues(tmp_path)
    assert issues == ["docs/guide.md -> /outside-mirror (root-relative link outside upstream mirror)"]
