"""Check manuscript links, images and retained working-edition identities."""
from __future__ import annotations

import hashlib
import importlib.util
import json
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


def test_report_and_combined_web_links_are_checked(tmp_path: Path) -> None:
    report = tmp_path / "output/reports/pilot/summary.md"
    web = tmp_path / "output/web/_combined_manuscript.md"
    report.parent.mkdir(parents=True)
    web.parent.mkdir(parents=True)
    report.write_text("[paper](../../retained/paper.pdf)", encoding="utf-8")
    web.write_text("[bibliography](references.bib)", encoding="utf-8")
    assert LINKS.markdown_link_issues(tmp_path) == [
        "output/reports/pilot/summary.md -> ../../retained/paper.pdf",
        "output/web/_combined_manuscript.md -> references.bib",
    ]


def test_working_pdf_links_match_their_reproduction_records() -> None:
    reports = ROOT / "output/reports"
    for edition in ("billing-recovery-scholarship-20261009", "manuscript-scholarship-20261008"):
        directory = reports / edition
        record = json.loads((directory / "reproduction.json").read_text(encoding="utf-8"))
        pdf = record.get("pdf", record)
        filename = Path(pdf.get("path") or pdf["public_pdf"]).name
        target = ROOT / "output/retained" / filename
        summary = (directory / "summary.md").read_bytes()
        link = f"](../../retained/{filename})".encode()
        assert summary.count(link) == 1
        assert target.stat().st_size == pdf["bytes"]
        assert hashlib.sha256(target.read_bytes()).hexdigest() == pdf["sha256"]

        if edition == "billing-recovery-scholarship-20261009":
            # The review pins the exact summary before the PDF was relocated.
            # Reversing only the link change must recover those reviewed bytes.
            review = json.loads((directory / "manuscript-independent-review.json").read_text())
            original = summary.replace(link, f"](../../pdf/{filename})".encode())
            bound = review["public_report_input_hashes"]["summary.md"]
            assert len(original) == bound["bytes"]
            assert hashlib.sha256(original).hexdigest() == bound["sha256"]


def test_combined_web_manuscript_keeps_its_edition_bibliography() -> None:
    manifest = ROOT / "output/reports/artifact_manifest.json"
    entries = json.loads(manifest.read_text(encoding="utf-8"))["entries"]
    by_path = {entry["path"]: entry for entry in entries}
    web = ROOT / "output/web"
    combined = (web / "_combined_manuscript.md").read_bytes()
    assert b"](references.bib)" in combined
    assert hashlib.sha256(combined).hexdigest() == by_path["output/web/_combined_manuscript.md"]["sha256"]
    bibliography = (web / "references.bib").read_bytes()
    assert hashlib.sha256(bibliography).hexdigest() == by_path["output/manuscript/references.bib"]["sha256"]
