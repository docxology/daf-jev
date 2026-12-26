# Versioning and releases

daf-jev uses Semantic Versioning (or calendar versioning where declared). The current version is `2026.12.12`.

The version must agree in `pyproject.toml` (or the package manifest), the package `__version__` when present, `CITATION.cff`, and the newest released `CHANGELOG.md` heading:

```bash
python scripts/check_versioning.py --root .
```

Keep an `Unreleased` section in `CHANGELOG.md`. Before a release, run the checks in [../verification.md](../verification.md), update the release note under `docs/releases/`, and tag only with maintainer authorization. Never move or delete tags or minted DOIs; DOI/Zenodo actions require explicit maintainer approval.
