# Testing

The test suite is part of the tracked source and should run offline with real files or deterministic fixtures.

```bash
uv sync --locked --extra dev --extra figures --extra benchmark
uv run --locked --extra dev python -m pytest tests/unit -q
```

## Related gates

```bash
bash scripts/gate.sh
uv run --locked --no-sync python -m pytest --collect-only tests/live
uv run --locked --extra dev python scripts/z_generate_manuscript_variables.py
python scripts/refresh_hydrated_manuscript.py
```

See [../verification.md](../verification.md) for expected scope and
[../manuscript/README.md](../manuscript/README.md) for manuscript checks.
