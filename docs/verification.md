# Verification — daf-jev

Typed binary, categorical, and ordinal decision interfaces with provider adapters, pure composition, exact discrete Bayes inference, and a reproducible benchmark protocol separating native decisions from generated labels.

Run these commands from a clean checkout. They validate repository tests, metadata, manuscript sources, and API documentation without network access unless a command explicitly says otherwise.

## Setup

```bash
uv sync --locked --extra dev --extra figures --extra benchmark
```

## Primary gate

```bash
uv run --locked --extra dev python -m pytest tests/unit -q
```

## Additional repository gates

| Surface | Command |
| --- | --- |
| Offline package gate | `bash scripts/gate.sh` |
| Check live test collection | `uv run --locked --no-sync python -m pytest --collect-only tests/live` |
| Regenerate manuscript token map | `uv run --locked --extra dev python scripts/z_generate_manuscript_variables.py` |
| Refresh hydrated manuscript snapshot | `python scripts/refresh_hydrated_manuscript.py` |

## Public-repository standard checks

These repository-local scripts check the metadata and documentation surfaces required by [repository-standard.md](repository-standard.md):

```bash
python scripts/check_versioning.py --root .
python scripts/check_manuscript.py --root . --render
python scripts/check_manuscript.py --root . --check-render
```

- API reference freshness: `python scripts/build_api_docs.py --root . --check`

## What each check proves

- `scripts/check_versioning.py` verifies that the version matches across the package metadata, `CITATION.cff`, and the newest released `CHANGELOG.md` heading.
- `scripts/check_manuscript.py` validates `docs/manuscript/config.yaml`, confirms every listed section exists and is non-empty, rejects unresolved `{{token}}`/`<<TOKEN>>` placeholders, and writes or verifies a deterministic SHA-256 render manifest under `output/manuscript/`.
- `scripts/build_api_docs.py --check` (where present) verifies that `docs/api/index.md` matches the generated AST-based source index.
- The repository test gates above cover the domain code and fixtures described in the linked guides.

Record exact command output when changing results, figures, or manuscript claims. Passing these checks establishes the documented structural and test properties; it is not a claim of scientific review.
