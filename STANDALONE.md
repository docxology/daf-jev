# Standalone use of daf-jev

This repository builds, tests, serves, and renders its manuscript without a sibling checkout of `docxology/template` or other docxology repositories. `daf-jev` depends only on packages declared in `pyproject.toml` and `uv.lock`.

## Install a locked environment

Requires Python 3.14+ and `uv`.

```bash
uv sync --locked --extra dev --extra figures --extra benchmark
uv run --locked --no-sync daf-jev --help
```

`daf-jev` is the console entry point declared under `[project.scripts]`; the same CLI is available with `uv run --locked --no-sync python -m daf_jev`.

## Run the offline gate

```bash
bash scripts/gate.sh
```

The gate runs `ruff check .`, `mypy src/daf_jev`, `daf-jev docs-verify`, the local-link and docs-manifest checks, and the unit suite with the coverage floor. Live API tests are opt-in under `tests/live` and require `JEV_API_KEY` plus network access; they are not part of the offline gate.

## Serve the MCP interface

```bash
uv run --locked --no-sync daf-jev serve --help
```

The MCP server communicates over stdio; inspect the tool list with `daf-jev mcp tools` as documented in [docs/api/README.md](docs/api/README.md) and [README.md](README.md#mcp-server).

## Regenerate manuscript artifacts and render

The token map and selected figures are generated from tracked evidence:

```bash
uv run --locked --extra dev --extra figures python scripts/z_generate_manuscript_variables.py
python scripts/refresh_hydrated_manuscript.py
```

The standalone PDF renderer uses the in-repository manuscript sources and the pinned token map. It requires Pandoc, XeLaTeX, BibTeX, and the fonts listed in [docs/manuscript/README.md](docs/manuscript/README.md):

```bash
uv run --locked --no-sync python scripts/render_pdf.py \
  --output output/pdf/standalone-build.pdf \
  --artifacts-dir .benchmarks/standalone-build
```

Use fresh output paths and review the renderer's bibliography/LaTeX checks and the resulting PDF. The standard compliance checks also work standalone:

```bash
python scripts/check_versioning.py --root .
python scripts/check_manuscript.py --root . --render
python scripts/check_manuscript.py --root . --check-render
python scripts/build_api_docs.py --root . --check
```

## Metadata

- Version: `2026.12.12` in `pyproject.toml`, `CITATION.cff`, `CHANGELOG.md`, and `codemeta.json`.
- License: MIT (`LICENSE`).
- Repository: <https://github.com/docxology/daf-jev>.
