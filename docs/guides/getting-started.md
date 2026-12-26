# Getting started

Typed binary, categorical, and ordinal decision interfaces with provider adapters, pure composition, exact discrete Bayes inference, and a reproducible benchmark protocol separating native decisions from generated labels.

## Setup

```bash
uv sync --locked --extra dev --extra figures --extra benchmark
```

## First checks

```bash
uv run --locked --extra dev python -m pytest tests/unit -q
```

Read [../verification.md](../verification.md) for every gate and what it proves, [../repository-standard.md](../repository-standard.md) for the repository contract, and the [documentation index](../documentation-index.md) for all documents.
