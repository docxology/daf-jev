# Standalone guide

`daf-jev` is a `uv`-managed Python 3.14+ package (`src/daf_jev/`) with CLI, MCP server, benchmark harness, and manuscript pipeline.

```bash
uv sync --locked --extra dev --extra figures --extra benchmark
bash scripts/gate.sh
uv run --locked --no-sync daf-jev serve --help
```

See [docs/README.md](docs/README.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), and [docs/manuscript/README.md](docs/manuscript/README.md).
