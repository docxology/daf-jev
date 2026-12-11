# Operations and Failure Modes {#sec:operations}

A decision client must distinguish a request that never reached a provider from one that reached it and failed validation, a retryable rate limit from a permanent authentication error, a cancelled task from a completed one, and a reported charge from a reserved liability. The package exposes these distinctions through typed exceptions, pure retry policy, explicit accounting, and thin interfaces that do not own policy.

## Interfaces

The `daf-jev` console script exposes `ask`, `evaluate`, `models`, `docs-verify`, `verification-status`, `serve`, `providers`, `posteriors-load`, `posteriors-reask`, `stack-member`, and `benchmark`. The CLI parses arguments, delegates, and serializes JSON; it owns no retry policy, answer parser beyond the shared one, or thresholds. `serve` launches the MCP server over stdio only; the `mcp` package is optional and never imported by core modules. The skill and examples are documentation surfaces; model-backed examples skip without a key, and `providers_example.py` uses an injected transport. The benchmark CLI is the only surface that performs explicit preparation, catalog snapshots, planning, execution, resume, and reporting. Planning and reporting are inference-free.

## Failure taxonomy

[@tbl:errors] maps the implemented failure classes to their representations and retry behavior. The taxonomy mirrors the documented SDK status classes while keeping connection, timeout, and decoding failures distinct from HTTP status errors.

| Condition | Representation | Retried? | Retained evidence |
|---|---|---|---|
| No HTTP response | `APIConnectionError` | No | Error text; no status |
| Timeout | `APITimeoutError` | No | Timeout value |
| 400 / 401 / 403 / 404 / 422 | Corresponding `APIStatusError` subclass | No | Status, body, request ID |
| 429 rate limit | `RateLimitError` | Yes | Status, body, retry hint |
| 529 overloaded | `OverloadedError` | Yes | Status, body, retry hint |
| Other 5xx | `InternalServerError` | No | Status, body, request ID |
| Malformed successful body | `ValueError` from strict decoding | No | Raw text or `None` |
| Cancelled task | `CancelledError` or task chain | No | Cancellation evidence only |
| Open breaker | `CircuitOpenError` | No | Remaining seconds |
| Budget or gate rejection | `DecisionEvent` reason | No | Reason and receipt |
: Implemented failure classes, default retry treatment, and retained evidence. Retryable statuses are configurable; the default retries only 429 and 529. {#tbl:errors}

A successful HTTP status with a malformed body is a decoding failure, not a model answer. Strict decoder failures propagate as `ValueError`; malformed error bodies retain raw text, or `None` when empty, with the status exception. The client does not substitute a default prediction.

## Retry, timeout, and cancellation

`RetryPolicy` is a pure delay calculator: `max_attempts` counts the initial request plus retries (default three), the default retryable statuses are 429 and 529, and the delay is exponential with a cap plus jitter. A respected `Retry-After` wins verbatim after clamping to `[0, 300]` seconds, and an unsupported header is treated as absent. The result is never negative; sleeping happens in the client, so the policy is testable without sleeping and `jitter=0` makes timing deterministic. Timeout and cancellation are separate: a timed-out request is an `APITimeoutError`, not a retryable status, and cancellation propagates as a `BaseException` that the breaker records and re-raises. The private cancellation helper recovers only explicitly owned cancellation evidence, stops at the current owned origin, and rejects unrelated handled context. It does not change cancellation state, infer usage, or claim that a charge did not occur.


## Accounting and admission

[@fig:attempt-lifecycle] shows the hosted accounting sequence. A frozen manifest binds an existing shared allocation. Every transport attempt, including a retry or cascade child, requires a durable shared reservation before its run intent. A run receipt precedes shared reconciliation. Unknown billing or an abandoned intent stops further hosted admission across bound runs. An exclusive allocation lease coordinates separate executors, while requests within a run retain declared concurrency.

::: {#fig:attempt-lifecycle}

```mermaid
flowchart TB
  Plan["Frozen plan and allocation"] --> Admit{"Admission"}
  Admit -->|unknown or unreviewed billing| Stop["Stop hosted admission"]
  Admit -->|approved liability| Reserve["Reserve shared liability"]
  Reserve --> Transport["Transport attempt"]
  Transport --> Receipt["Attempt receipt"]
  Receipt --> Reconcile{"Reconcile charge"}
  Reconcile -->|known charge| Next["Next planned cell"]
  Reconcile -->|unknown charge| Stop
```
<!-- alt: A vertical accounting flow. A frozen plan and allocation reach an admission decision. Unknown or unreviewed billing stops hosted admission; an approved liability is reserved before transport. Each transport attempt produces an attempt receipt, which is reconciled. A known charge proceeds to the next planned cell; an unknown charge stops admission. -->

*Hosted attempt lifecycle. Reservation precedes transport; a run receipt precedes reconciliation; unknown billing stops further admission. The schematic carries no measured cost or timing.*

:::

[@fig:attempt-lifecycle] is a control-flow diagram, not a billing model. Reported charges, reserved liability, and local economic cost are different measurements. Known API charges are summed exactly; an unknown charge remains unknown. A nominally free model does not reconcile a response with missing billing metadata. A separately reviewed continuation may retain a finished historical unknown charge under an exact request-specific upper bound; the held bound consumes the existing allowance and remains distinct from reported charges. Unfinished transport, malformed accounting, overcharges, and new unreviewed uncertainty still stop admission.

[@tbl:statuses] fixes the cell vocabulary. A started request without a terminal outcome is not evidence that the cell never ran, and a never-started cell is not a failed prediction.

| Status | Meaning | Denominator treatment |
|---|---|---|
| Completed | Terminal outcome retained | Attempted coverage |
| Unsupported | Task/backend inapplicable | Planned obligation |
| Failed | Terminal failure retained | Attempted coverage |
| Unresolved | Started without terminal outcome | Planned obligation |
| Unattempted | Never started | Planned obligation |
: Benchmark cell statuses and denominator treatment. The statuses partition the frozen planned obligation under [@prop:status-partition]. {#tbl:statuses}
