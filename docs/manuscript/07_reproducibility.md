# Verification: Tests, Evidence Selection, and Render Gates {#sec:verification}

Verification concerns the software and reporting chain, not the truth of a model's predictions. The repository separates four observations: unit and integration tests, collection of live tests without executing them, SHA-256-bound selection of historical and study evidence, and render gates for citations, references, images, and layout. None upgrades a historical inference receipt into a new model run.

## Tests

The suite follows a no-mock convention. The network stand-in is a real local HTTP server on an ephemeral loopback port with programmable queued responses and per-request hit recording. Tests drive the real `HttpxTransport` and `JevClient` through it, including retry after a 429 with a retry hint, error mapping for 401, 422, and 529, timeout handling, persistent connections, and cancellation. Relocating an input path is not treated as patching behavior; tests point parameterized seams at fixture paths rather than replacing module globals.

The selected record binds {{TEST_FILES_COUNT}} test files, {{TEST_UNIT_COUNT}} unit tests, and {{TEST_LIVE_COUNT}} live tests. Coverage is {{TEST_COVERAGE_PCT}}% under the configured branch-coverage gate on `src/`. Live tests skip without an explicitly supplied process-environment key; skipped live tests do not establish live acceptance. Collection counts and completed runtime coverage are different observations. The record also checks that source, test, script, config, and documentation inventories agree before and after capture.

| Check | Scope | Required outcome |
|---|---|---|
| `ruff check .` | Lint and import hygiene | No findings |
| `mypy src/daf_jev` | Static types | No errors |
| `daf-jev docs-verify` | Snapshot hashes, sizes, paths | No missing or drifted pages |
| Offline scraper manifest check | Local manifest, no network | No drift |
| `pytest tests/ -m 'not live'` | Unit and integration suite with branch coverage | Zero failures; coverage at or above 90% |
| `scripts/render_pdf.py` | Bibliography, references, images, vertical boxes | Zero unresolved entries and failed gates |
: Required offline checks and acceptance conditions. The test and coverage values come from the selected verification record, not from a new run during prose editing. {#tbl:checks}

[@tbl:checks] lists the offline gate. The first five rows are the steps of
`bash scripts/gate.sh`; the render row is a separate publication build. It runs
the same extras as continuous integration because the suite asserts benchmark
runtime and figure paths. It does not execute live tests; those require a separate explicit command and a key. The render gate requires a successful warning-free native BibTeX run and checks zero unresolved bibliography entries, undefined references, unloadable images, and overfull vertical boxes. A successful render is artifact evidence, not scientific acceptance or permission to publish.

## Evidence selection

Measured values enter through double-brace placeholders. Selected receipts, documentation snapshot, source identities, variable map, and figure registry form the reproducibility chain. `docs/manuscript/evidence.json` binds each selected input by relative path and SHA-256. Figure and variable generators consume the same bytes; they do not choose the newest file independently, and adding a newer benchmark file does not change the selection.

Strict variable generation rejects missing required inputs; `--allow-draft` substitutes draft sentinels and is not final evidence. The retained verification record selected for this edition was captured before the prose edits in this branch. Because the inventory includes documentation files, its documentation hashes no longer describe the edited prose; its source, test, script, and benchmark inputs are unchanged. Numeric tokens and figures remain bound to their original inputs, while a new prose edit requires a fresh capture before the record is current for the edited tree.
