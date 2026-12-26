# Manuscript rendering

Manuscript sources live in `docs/manuscript/`:

- `config.yaml` — paper metadata (`paper.title`, `paper.version`, `authors`, ordered `files`)
- `references.bib` — bibliography
- the Markdown sections listed in `files`
- `figures/` — figure assets or registry

Validate, render, and verify the manuscript offline:

```bash
python scripts/check_manuscript.py --root . --render
python scripts/check_manuscript.py --root . --check-render
```

Rendering writes deterministic Markdown, HTML, and `render_manifest.json` under `output/manuscript/`; that directory is generated and git-ignored. The repository's own manuscript guide is [../manuscript/README.md](../manuscript/README.md).

## Resolved manuscript snapshot

Run `uv run --locked --extra dev python scripts/z_generate_manuscript_variables.py` to write `output/data/manuscript_variables.json`, then `python scripts/refresh_hydrated_manuscript.py` to refresh the tracked `docs/manuscript/hydrated/` snapshot listed in `config.yaml`.
