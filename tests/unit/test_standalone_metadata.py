"""Standalone metadata and documentation checks."""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_codemeta_matches_project_and_citation_versions() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    codemeta = json.loads((ROOT / "codemeta.json").read_text(encoding="utf-8"))
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    assert codemeta["version"] == project["version"]
    assert codemeta["name"] == project["name"]
    assert codemeta["codeRepository"] == "https://github.com/docxology/daf-jev"
    assert re.search(rf'^version:\s*"?{re.escape(project["version"])}"?$', citation, re.MULTILINE)


def test_standalone_guide_is_present_and_linked() -> None:
    guide = ROOT / "STANDALONE.md"
    assert guide.is_file()
    text = guide.read_text(encoding="utf-8")
    for command in (
        "uv sync --locked --extra dev --extra figures --extra benchmark",
        "bash scripts/gate.sh",
        "daf-jev serve --help",
        "scripts/render_pdf.py",
        "scripts/check_manuscript.py --root . --render",
    ):
        assert command in text
    docs_readme = (ROOT / "docs" / "README.md").read_text(encoding="utf-8")
    assert "[Standalone guide](../STANDALONE.md)" in docs_readme


def test_standalone_mentions_no_sibling_checkout_requirement() -> None:
    text = (ROOT / "STANDALONE.md").read_text(encoding="utf-8")
    assert "without a sibling checkout" in text
    assert not any(line.startswith("../../") for line in text.splitlines())
