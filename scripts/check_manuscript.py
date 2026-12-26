#!/usr/bin/env python3
"""Validate and deterministically render docs/manuscript/ offline.

Usage:
  python scripts/check_manuscript.py --root .
  python scripts/check_manuscript.py --root . --render
  python scripts/check_manuscript.py --root . --check-render
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - actionable message for bare environments
    yaml = None

MANUSCRIPT_DIR = Path("docs/manuscript")
DEFAULT_OUTPUT_DIR = Path("output/manuscript")
RENDER_SCHEMA = "docxology-manuscript-render/2"
_PLACEHOLDER = re.compile(r"\{\{[^{}]+\}\}|<<[A-Z][A-Z0-9_]+>>")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _check(name: str, level: str, ok: bool, detail: str) -> dict[str, str]:
    return {
        "check": name,
        "level": level,
        "status": "pass" if ok else ("fail" if level == "required" else "warn"),
        "detail": detail,
    }


def validate(root: Path) -> list[dict[str, str]]:
    root = root.resolve()
    base = root / MANUSCRIPT_DIR
    checks = [_check("manuscript.dir", "required", base.is_dir(), str(MANUSCRIPT_DIR))]
    config_path = base / "config.yaml"
    checks.append(
        _check(
            "manuscript.config",
            "required",
            config_path.is_file(),
            str(MANUSCRIPT_DIR / "config.yaml"),
        )
    )
    checks.append(
        _check(
            "manuscript.readme",
            "required",
            (base / "README.md").is_file(),
            str(MANUSCRIPT_DIR / "README.md"),
        )
    )
    bib = base / "references.bib"
    checks.append(
        _check(
            "manuscript.references",
            "required",
            bib.is_file() and bib.stat().st_size > 0,
            str(MANUSCRIPT_DIR / "references.bib"),
        )
    )
    if not config_path.is_file():
        return checks
    if yaml is None:
        checks.append(
            _check(
                "manuscript.config.parse",
                "required",
                False,
                "PyYAML is required to parse config.yaml",
            )
        )
        return checks
    try:
        config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as error:
        checks.append(
            _check(
                "manuscript.config.parse",
                "required",
                False,
                f"cannot parse config.yaml: {error}",
            )
        )
        return checks
    if not isinstance(config, dict):
        checks.append(
            _check(
                "manuscript.config.parse",
                "required",
                False,
                "config.yaml must contain a mapping",
            )
        )
        return checks
    paper = config.get("paper") if isinstance(config.get("paper"), dict) else {}
    title = paper.get("title")
    paper_version = paper.get("version")
    checks.append(
        _check(
            "manuscript.title",
            "required",
            isinstance(title, str) and bool(title.strip()),
            repr(title),
        )
    )
    checks.append(
        _check(
            "manuscript.version",
            "required",
            isinstance(paper_version, str) and bool(paper_version.strip()),
            repr(paper_version),
        )
    )
    authors = config.get("authors")
    authors_ok = (
        isinstance(authors, list)
        and len(authors) > 0
        and all(
            isinstance(a, dict)
            and (a.get("name") or a.get("family-names") or a.get("family"))
            for a in authors
        )
    )
    checks.append(
        _check(
            "manuscript.authors",
            "required",
            authors_ok,
            f"{len(authors) if isinstance(authors, list) else 0} author(s)",
        )
    )
    publication = config.get("publication")
    checks.append(
        _check(
            "manuscript.publication",
            "recommended",
            isinstance(publication, dict) and bool(publication),
            "config.yaml publication block",
        )
    )
    names: list[str] = []
    errors: list[str] = []
    files_value = config.get("files")
    if not isinstance(files_value, list) or not files_value:
        errors.append("config.yaml: files must be a non-empty list")
    else:
        base_resolved = base.resolve()
        for item in files_value:
            if not isinstance(item, str) or not item.strip():
                errors.append(f"config.yaml: invalid file entry {item!r}")
                continue
            candidate = (base_resolved / item).resolve()
            if not candidate.is_relative_to(base_resolved):
                errors.append(f"config.yaml: file escapes docs/manuscript/: {item}")
                continue
            names.append(item)
    checks.append(
        _check(
            "manuscript.files",
            "required",
            not errors and bool(names),
            "; ".join(errors) or f"{len(names)} sections",
        )
    )
    missing: list[str] = []
    placeholders: list[str] = []
    for name in names:
        candidate = base / name
        if not candidate.is_file() or candidate.stat().st_size == 0:
            missing.append(name)
            continue
        text = candidate.read_text(encoding="utf-8", errors="replace")
        if _PLACEHOLDER.search(text):
            placeholders.append(name)
    checks.append(
        _check(
            "manuscript.files.exist",
            "required",
            not missing,
            ", ".join(missing) or "all present and non-empty",
        )
    )
    checks.append(
        _check(
            "manuscript.placeholders",
            "required",
            not placeholders,
            ", ".join(placeholders) or "no unresolved placeholders",
        )
    )
    checks.append(
        _check(
            "manuscript.figures",
            "recommended",
            (base / "figures").is_dir(),
            str(MANUSCRIPT_DIR / "figures"),
        )
    )
    return checks


def _fallback_html(markdown: str, title: str) -> str:
    body: list[str] = []
    for block in re.split(r"\n\s*\n", markdown.strip()):
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue
        heading = re.match(r"^(#{1,6})\s+(.*)$", lines[0])
        if heading and len(lines) == 1:
            level = len(heading.group(1))
            body.append(f"<h{level}>{html.escape(heading.group(2))}</h{level}>")
        else:
            body.append("<p>" + html.escape(" ".join(lines)) + "</p>")
    return (
        '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        f"<title>{html.escape(title)}</title>\n</head>\n<body>\n"
        + "\n".join(body)
        + "\n</body>\n</html>\n"
    )


def _print(checks: list[dict[str, str]]) -> int:
    failed = 0
    for item in checks:
        mark = (
            "PASS"
            if item["status"] == "pass"
            else ("FAIL" if item["status"] == "fail" else "WARN")
        )
        if item["status"] == "fail":
            failed += 1
        print(f"[{mark}] {item['check']}: {item['detail']}")
    return 1 if failed else 0


def render(root: Path, output_dir: Path | None = None) -> dict[str, object]:
    root = root.resolve()
    checks = validate(root)
    failures = [c for c in checks if c["status"] == "fail"]
    if failures:
        raise ValueError(
            "manuscript validation failed: " + "; ".join(c["check"] for c in failures)
        )
    if yaml is None:
        raise RuntimeError("PyYAML is required to render the manuscript")
    base = root / MANUSCRIPT_DIR
    config = yaml.safe_load((base / "config.yaml").read_text(encoding="utf-8"))
    names = list(config["files"])
    paper = config["paper"]
    title = str(paper["title"])
    version = str(paper["version"])
    out = (output_dir or root / DEFAULT_OUTPUT_DIR).resolve()
    out.mkdir(parents=True, exist_ok=True)
    combined = (
        "\n\n".join((base / name).read_text(encoding="utf-8").strip() for name in names)
        + "\n"
    )
    combined_path = out / "_combined_manuscript.md"
    combined_path.write_text(combined, encoding="utf-8")
    html_path = out / "manuscript.html"
    html_path.write_text(_fallback_html(combined, title), encoding="utf-8")
    outputs = {
        "_combined_manuscript.md": _sha256(combined_path),
        "manuscript.html": _sha256(html_path),
    }
    manifest: dict[str, object] = {
        "schema": RENDER_SCHEMA,
        "title": title,
        "version": version,
        "sources": {name: _sha256(base / name) for name in names},
        "bibliography": _sha256(base / "references.bib"),
        "config": _sha256(base / "config.yaml"),
        "outputs": outputs,
        "formats": ["md", "html"],
        "renderers": {"md": "builtin-concat", "html": "builtin-html"},
        "skipped": ["pdf"],
    }
    (out / "render_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return manifest


def check_render(root: Path, output_dir: Path | None = None) -> list[dict[str, str]]:
    root = root.resolve()
    checks = validate(root)
    out = (output_dir or root / DEFAULT_OUTPUT_DIR).resolve()
    manifest_path = out / "render_manifest.json"
    if not manifest_path.is_file():
        checks.append(
            _check(
                "manuscript.render.manifest",
                "required",
                False,
                f"missing {manifest_path} (run --render first)",
            )
        )
        return checks
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        checks.append(
            _check(
                "manuscript.render.manifest",
                "required",
                False,
                f"invalid manifest: {error}",
            )
        )
        return checks
    base = root / MANUSCRIPT_DIR
    sources = manifest.get("sources") or {}
    stale = [
        name
        for name, digest in sources.items()
        if not (base / name).is_file() or _sha256(base / name) != digest
    ]
    checks.append(
        _check(
            "manuscript.render.sources",
            "required",
            not stale,
            ", ".join(stale) or "sources match manifest",
        )
    )
    outputs = manifest.get("outputs") or {}
    bad = [
        name
        for name, digest in outputs.items()
        if not (out / name).is_file() or _sha256(out / name) != digest
    ]
    checks.append(
        _check(
            "manuscript.render.outputs",
            "required",
            not bad,
            ", ".join(bad) or "outputs match manifest",
        )
    )
    return checks


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[1]
    )
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--check-render", action="store_true")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    if args.render:
        try:
            manifest = render(root, args.output_dir)
        except (ValueError, RuntimeError) as error:
            print(f"manuscript render failed: {error}", file=sys.stderr)
            return 2
        print(
            f"rendered {manifest['title']} v{manifest['version']} -> {root / DEFAULT_OUTPUT_DIR}"
        )
        return 0
    if args.check_render:
        return _print(check_render(root, args.output_dir))
    return _print(validate(root))


if __name__ == "__main__":
    raise SystemExit(main())
