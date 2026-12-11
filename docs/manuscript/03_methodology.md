# Architecture and Contract: Composition and Evaluation Protocol {#sec:architecture}

The layers of [@fig:architecture] support two execution styles. The batch evaluator holds a fixed question set and varies the state; the decision loop holds a decision point and varies time. Both treat failure as data: a failed state or rejected decision is retained in the receipt rather than aborting the surrounding work. The benchmark protocol then freezes task, backend profile, and accounting terms so a report can distinguish what ran from what was planned.

## Batch evaluation

`Evaluator` runs one question set over many states. The synchronous path uses a thread pool; the asynchronous path uses `asyncio.Semaphore` on the caller's loop. Each state receives an evaluation record with answers, measured latency, and an optional error. A malformed state or transport failure is captured in that record and never aborts the batch. The summary reports the failure count, aggregates token totals and per-question statistics over successful responses, and computes latency over every record, including failed ones. The asynchronous entry point closes its client at batch end, including cancellation; this single-use lifecycle is intentional for the legacy harness.

## Decision loop

`Decider` implements observe, compose, ask, gate, fail-open, act. [@fig:decision-loop] shows the control flow. The loop renders a state, builds a question set, asks the client, applies an optional confidence gate, maps answers to a typed action, and falls back to a deterministic floor action whenever anything is missing or wrong. `decide()` never raises; the fallback hook is the floor and must not raise.

::: {#fig:decision-loop}

```mermaid
flowchart LR
  Observe["Observe state"] --> Compose["Compose questions"]
  Compose --> Ask["Ask client"]
  Ask --> Gate{"Gate"}
  Gate -->|accept| Map["Map answers to action"]
  Gate -->|reject| Fallback["Fail-open floor"]
  Ask -->|error| Fallback
  Map -->|error| Fallback
  Map --> Act["Act"]
  Fallback --> Act
```
<!-- alt: A left-to-right decision loop. The state is observed, questions are composed, the client is asked, and a gate either accepts the answers for mapping to an action or sends control to a deterministic fallback. Ask and mapping errors also reach the fallback. Both the mapped action and the fallback terminate in the act step. -->

*The `Decider` loop in `decider.py`. Every fallback is classified into a closed reason taxonomy and emitted as a JSON-safe `DecisionEvent`.*

:::

The reasons are `not_asked`, `no_key`, `client_error`, `latched`, `budget`, `breaker`, `compose_error`, `ask_error`, `gate`, `mapping_error`, and `error`. A client factory that raises or returns `None` latches `client_error`; `max_consecutive_failures` latches `latched`. A cache hit and a `should_ask` veto retain precedence. Paid usage and request identifiers survive gate and mapping fallbacks, so a fallback action does not erase the fact that a request was made.

## Benchmark protocol

A backend receives a state and frozen typed questions and returns predictions plus an attempt receipt. A profile declares primitive support, option and input limits, authentication scope, output provenance, and probability meaning. A dataset view binds prepared bytes, a split, and a target convention. A protocol binds question and option order, model or comparator settings, seed, and cell order. The runner combines these into immutable cells. A cell is the scheduling unit; it can contain several question-level decisions and several physical requests.

Planning and reporting perform no inference. Catalog retrieval is a separate public metadata operation. Execution requires actual capability, financial, and resource admission; a saved plan does not grant those conditions. Reports retain dataset identifiers, prepared-input hashes, planned counts, probability-meaning availability, and attempt outcomes. Markdown, JSON, and PDF summaries can be regenerated from selected records without a new model request.

::: {.proposition #prop:status-partition}
Every planned benchmark cell has exactly one reported terminal status: completed, unsupported, failed, unresolved, or unattempted. A started cell without a terminal outcome is unresolved; a cell that never started is unattempted; an inapplicable task/backend pair is unsupported. The statuses are disjoint and their union is the frozen planned obligation.
:::

[@prop:status-partition] is the reporting invariant behind the coverage figures and tables. It prevents a difficult or unsupported arm from disappearing from the denominator. Attempted-outcome coverage and planned-decision coverage are separate: the first describes the observed subset, the second the entire obligation.

## Graphical inference and elicitation

The graphical module implements finite discrete Bayes nets with exact variable elimination under [@eq:posterior], plus topological order, validation, most-probable explanation, sampling, and conditional scenarios. `decompose_single_parent` preserves the joint while introducing auxiliary chains; it is scoped to original nodes and mitigates a multi-parent transition stall observed in the RxInfer bridge. Model-injected elicitation asks for every conditional row in one batched `choice` request and can propose edges under a bounded search objective; rows are retained as answered and must satisfy mass validation. A structure proposal remains a graph proposal without causal identification. Evidence acquisition reveals the unobserved variable with maximum current marginal entropy and records the assignment and fixed observation cost; that heuristic does not optimize expected information gain or downstream decision value [@mackay1992active].
