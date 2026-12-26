# DAF-JEV API and integration index

Use the [architecture contract](../ARCHITECTURE.md) for detailed signatures,
wire behavior, configuration, and failure semantics. The
[package export declaration](../../src/daf_jev/__init__.py) lists the symbols
available directly from `daf_jev`.

| Surface | Contract and source |
| --- | --- |
| Python clients | [`JevClient` and `AsyncJevClient`](../../src/daf_jev/client.py) provide synchronous and asynchronous request paths, model discovery, and client ownership. Use the architecture's [wire](../ARCHITECTURE.md#wire-facts-verified), [environment](../ARCHITECTURE.md#environment) and [provider](../ARCHITECTURE.md#provider-dispatch) contracts for authentication, lifecycle, retry and provider behavior. |
| Questions and results | [`primitives.py`](../../src/daf_jev/primitives.py) exposes the `choice`, `score` and `noul` builders and `QuestionSet`. [`questions.py`](../../src/daf_jev/questions.py) is the question construction layer. [Wire dataclasses and parsing](../../src/daf_jev/_types.py) define request and answer shapes and usage. |
| CLI | [`cli.py`](../../src/daf_jev/cli.py) owns the installed `daf-jev` entry point. It contains hosted queries, model listing and evaluation, plus local roster, snapshot and posterior commands. The [benchmark commands](../decision_benchmarking.md) document the separate benchmark workflow. |
| MCP over stdio | [`mcp_server.py`](../../src/daf_jev/mcp_server.py) registers nine tools and the `jev://docs/snapshot` resource. `daf-jev serve` requires the MCP extra. API-calling tools are disabled by default until `DAF_JEV_MCP_ALLOW_PAID_EGRESS=1`; hosted queries require provider authorization and are bounded in states, payload, concurrency and billed calls ([MCP safeguards](../../README.md#mcp-server)). Snapshot inspection and posterior file checks are local and path-confined to the repository root (or `DAF_JEV_MCP_ALLOWED_ROOTS`). |
| Decision and evaluation code | [Composition](../../src/daf_jev/compose.py), [evaluation](../../src/daf_jev/evaluate.py), [decision orchestration](../../src/daf_jev/decider.py) and [backend protocols](../../src/daf_jev/decision_backends.py) have distinct responsibilities. The [benchmark contract](../ARCHITECTURE.md#decision-backends-and-benchmark-contracts) covers adapters, metrics and persistence. |
| Graphical and calibration inputs | The [graphical model contract](../ARCHITECTURE.md#graphical-models) and [posterior sidecar contract](../ARCHITECTURE.md#posteriors-sidecar-ingest-srcdaf_jevbayesnet_posteriorspy) describe graph specifications, posterior ingest, interchange and re-ask planning. [Calibration helpers](../../src/daf_jev/calibration.py) define local measurement functions. |
| Upstream SDKs and documentation | The [TypeSafe reference map](../reference-index.md) navigates the public captured Python and JavaScript SDK pages, provider concepts and examples. The [manifest](../reference/MANIFEST.json) records capture provenance. |

Use the [provider guide](../providers.md) to distinguish local, synthetic, and
hosted operations. For benchmark runs with financial effects, consult the
[allocation and accounting contract](../shared_allocations.md) before running
any request. Examples in the [example index](../../examples/README.md) explain
their own prerequisites.
