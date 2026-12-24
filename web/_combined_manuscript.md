# Abstract {#sec:abstract}

Software decisions require more than valid model output: a declared task, a complete answer vocabulary, an interpretable uncertainty claim, an evaluated policy, and reliable execution. daf-jev supplies typed native decision clients, pure composition, provider adapters, and a frozen benchmarking protocol for local models, hosted decision endpoints, constrained generation, and supervised references. It retains output provenance and probability meaning rather than treating a generated label as a belief distribution.

The report separates four questions that can share one JSON shape: whether a row is numerically admissible, what its probabilities mean, how it scores against an independent target, and whether a policy built on it has acceptable coverage and cost. It states the decision contract as numbered definitions, describes the layered implementation, catalogues failure modes, and reports selected evidence under explicit planned denominators.

Selected historical API receipts show batching speedups of 3.98x, 8.77x, and 18.55x; their reliability diagram is a repeat-agreement proxy, not ground-truth calibration. CPU comparator studies retain 68894 completed cells out of 93046 planned. A halted hosted pilot made 1 attempt and left 18045 cells unattempted. Native hosted capability probes completed 12 validation requests.

Current software coverage is 93.20%, bound to retained verification inputs. Generated variables, figures, and prose share exact selected evidence, including documentation snapshot 708902db9820d9d8. The contribution is a reusable decision-evaluation framework and an explicit account of what the selected experiments establish, not a provider ranking or deployment guarantee.

**Keywords:** decision models, decision-model APIs, probability calibration, batching, confidence-gated routing, Python client, reproducible research


# Scope, Definitions, and Threat Model {#sec:scope_definitions}

Applications need bounded judgments: classify an intent, decide whether a condition holds, or assign a rubric score. Constrained generation can make output parseable [@willard2023guided; @openrouter2026structured], but a valid output must still refer to the right task, preserve the complete answer vocabulary, communicate only the uncertainty it supports, and enter an evaluable policy.

daf-jev is a Python client and evaluation toolkit for that problem. It began as a typed adapter to TypeSafe's System One surface and now includes pure composition, provider dispatch, a batch evaluator, a decision loop, a frozen benchmark protocol, and exact inference over finite discrete Bayes nets. This report describes version 2026.12.12 (Python 3.14 or newer) and the evidence selected for this edition. It does not report a new training method, a provider ranking, or a deployment guarantee. Terms are collected in [@sec:glossary].

## Definitions

::: {.definition #def:question-set title="Question set"}
A *question set* is a state $x$ and a finite mapping from caller-chosen identifiers to questions. Each question declares `noul`, `choice`, or `score` with instructions and criteria. A response is *admissible* for that set when every requested identifier is present exactly once and each answer has the shape declared for its primitive. Builders validate the request; the parser validates the response. Neither establishes that the selected value is correct.
:::

::: {.definition #def:admissible-row title="Admissible probability row"}
Let $p=(p_1,\dots,p_K)$ be a reported row over $K$ outcomes and $d$ an optional declared decimal precision. The row is *admissible* when every $p_k$ is finite and lies in $[0,1]$ and
$$
\left|\sum_{k=1}^{K} p_k - 1\right| \le 0.000001 + K\cdot\frac{1}{2}10^{-d},
$$ {#eq:mass}
where the first term is the implemented row-mass tolerance and the second term applies only when every entry matches $d$ decimal places. The parser retains the reported values; it never renormalizes a row or replaces an out-of-range value. A row that fails the allowance raises.
:::

[The admissible-row definition](#def:admissible-row) separates numerical validity from meaning. A row can be valid and concentrated, valid and poorly calibrated, or invalid because its mass exceeds the allowance. [@eq:mass] is the implemented budget, not a claim that the latent distribution is exactly normalized.

::: {.definition #def:selective-policy title="Selective policy"}
A *selective policy* is a rule $a_\tau(x)\in\{0,1\}$ that accepts or rejects a decision at threshold $\tau$. Its coverage and accepted risk are
$$
C(\tau)=\mathbb{E}[a_\tau(X)],\qquad
R(\tau)=\frac{\mathbb{E}[a_\tau(X)\,\ell(\hat Y,Y)]}{C(\tau)}
$$ {#eq:selective}
when coverage is positive, where $\ell$ is the declared loss. Rejection without a fallback is not a correct decision. The package supplies gate and routing mechanics; the threshold, loss, and fallback remain application policy.
:::

The quantities in [@eq:selective] are narrower than a distribution-free risk guarantee. The benchmark scans thresholds on validation groups, records a Wilson upper bound, and freezes the policy before test evaluation. Scanning the same validation data makes the bound descriptive rather than simultaneous.

::: {.definition #def:attempt-receipt title="Attempt receipt"}
An *attempt receipt* is an immutable record binding a run, cell, and physical attempt identity to the request identity, terminal status, retained usage fields, reported or reserved charge, and any error text. A started attempt without a terminal outcome is *unresolved*, not completed. Missing billing metadata remains unknown; a successful HTTP status does not supply a charge.
:::

[The attempt-receipt definition](#def:attempt-receipt) is the accounting unit for [@sec:operations]. It prevents treating a planned cell as executed, a token count as a dollar charge, or a missing observation as zero.

## Threat model

The design addresses seven threats. **Ambiguous decoding** covers duplicate JSON keys, nonstandard `NaN` or `Infinity`, overflowing numbers, duplicate YAML keys, aliases, and unsafe tags; `_json.py` and `_yaml.py` reject them before planning or answer interpretation. **Semantic substitution** covers a label, compatibility distribution, training-label frequency, and analytical conditional probability sharing one JSON shape; the package records declared meaning and leaves undocumented meaning unknown. **Silent repair** covers renormalizing a row, clipping a zero before log loss, or inferring a missing charge; the implementation retains the deviation, infinite loss, or unknown charge. **Unsupported capacity** covers a task, vocabulary, input length, or primitive that does not fit a backend; the benchmark retains the cell as unsupported instead of shortening the state or substituting another model. **Accounting ambiguity** covers catalog price, reported charge, reserved liability, and local compute cost; admission requires a sourced conservative liability, and unknown billing stops hosted admission unless a reviewed bound is accepted for an identified finished attempt. **Policy overconfidence** covers confidence that need not estimate the probability a decision is correct [@typesafe2026confidence; @guo2017calibration]; gate thresholds remain caller-owned and frozen policies are evaluated on data not used for selection. **Evidence drift** covers a moving website, newest-file heuristic, or rebuilt figure; selected inputs are SHA-256-bound, the documentation snapshot has a manifest, and figures and variables consume the same selection.


# Architecture and Contract: Interfaces and Probability Meaning {#sec:contract}

The package is a strict layering: CLI commands, MCP tools, scripts, and benchmarks sit over pure composition, which sits over typed primitives and wire records, which sit over explicit transport and backend boundaries. [@fig:architecture] shows the module graph. Composition and primitives import no I/O machinery, so decision patterns are testable against constructed answers without a network stand-in.

![Module layering in `src/daf_jev/`. The pure-logic layer has no network access; the CLI and MCP server are thin adapters over the client and composition functions.](../output/figures/architecture-inline.png){#fig:architecture width=92% alt="A layered module graph. CLI, MCP, and scripts sit at the top; compose, primitives, and wire types form a pure-logic middle; client, transport, benchmark backends, and graphical inference form an explicit I/O boundary at the bottom. Arrows point downward from surfaces to logic and from logic to I/O."}

## Wire contract

The native request carries a state and caller-keyed questions [@typesafe2026apidocs; @typesafe2026primitives]. [@tbl:primitives] summarizes the implemented shapes.

| Primitive | Request criteria | Answer fields |
|---|---|---|
| `noul` | Instructions and optional true/false criteria | Declared probability for the binary condition |
| `choice` | Instructions and a non-empty option vocabulary | Selected label, distribution over the vocabulary, scalar confidence |
| `score` | Instructions and at least two ordered levels | Probability-weighted score, level legend, level distribution, scalar confidence |
: The three native question primitives and the answer fields the parser requires. Builders validate requests eagerly; the parser validates responses before composition. {#tbl:primitives}

[@tbl:primitives] is a shape contract, not a correctness contract. The parser for [the question set](#def:question-set) rejects unknown answer types, malformed required fields, non-finite numbers, and rows outside the allowance of [the admissible-row definition](#def:admissible-row). It does not check that the label is right, that confidence is meaningful, or that the provider used the assumed tokenization. Strict decoding rejects duplicate keys, nonstandard `NaN` and `Infinity`, overflowing numbers, and ambiguous YAML constructs rather than choosing one of two purported values.

## Probability meaning

Validity, concentration, and calibration are distinct. A distribution is valid when it satisfies [the admissible-row definition](#def:admissible-row); it is concentrated when it favors few outcomes; it is calibrated when its stated probabilities match observed frequencies. A concentrated but systematically wrong forecast can be valid and poorly calibrated. Forecasting theory separates calibration from sharpness and motivates proper scoring rules [@gneiting2007proper].

For a genuine distribution $p$ and hard label $y$, multiclass Brier loss is

$$
B(p,y)=\sum_{k=1}^{K}\left(p_k-\mathbf{1}\{y=k\}\right)^2.
$$ {#eq:brier}

[@eq:brier] descends from probabilistic forecast verification [@brier1950verification]. The binary Brier loss is separately named and equals half the multiclass expression on an exact two-class simplex; the convention must be declared when scores are compared. Strict propriety incentivizes reporting the true distribution in expectation, not guaranteeing that a model has learned it. A rounded row can pass its allowance while its mass differs from one; the report retains that deviation, so scores describe the supplied approximation. A rounded zero can give infinite reported log loss without identifying the latent probability as zero. Provider confidence and entropy statistics do not automatically estimate the probability that a decision is correct [@typesafe2026confidence; @guo2017calibration].


## Composition

The composition layer implements the documented patterns as pure functions [@typesafe2026patterns]. The central scalar is the expected level index under a supplied distribution, optionally reweighted by finite caller weights:

$$
q_i=\frac{p_i w_i}{\sum_{j=1}^{K}p_j w_j},
\qquad
S=\sum_{i=1}^{K} q_i\, i.
$$ {#eq:composite}

[@eq:composite] is scale-invariant: only weight ratios matter. The implementation accumulates duplicate integer spellings of one level, validates probabilities on both paths, rejects a non-positive weight sum or zero weighted mass, and requires a finite result.

::: {.proposition #prop:composite-invariance}
For nonnegative finite weights with positive total weight, the composite score of [@eq:composite] lies within the range of the sorted level indices, and multiplying every weight by a positive constant leaves the score unchanged.
:::

[The composite-invariance proposition](#prop:composite-invariance) follows from $q$ being a probability distribution on the level indices. Negative weights are accepted for scale-invariant reweighting but void the range guarantee. The weighted score is a caller-owned aggregation, not a learned utility model. `confidence_gate` returns the answer's primary value when confidence meets the caller's threshold and the `below` verdict otherwise. `route` dispatches a `choice` label to a registered handler, gated on confidence, with an optional fallback; `pick` applies the same dispatch across a mapping and skips answers without a `choice` field. These are policy mechanics, not recommendations; [the selective-policy definition](#def:selective-policy) states what must be measured before a gate is useful.

## Graphical contract

The graphical layer represents finite discrete variables, a directed acyclic graph, and complete conditional probability tables. Exact variable elimination computes

$$
P(q\mid e)=\frac{\sum_z\prod_i P(x_i\mid \mathrm{pa}_i)}{P(e)},
$$ {#eq:posterior}

where the numerator fixes query and evidence assignments and sums hidden variables. Zero-probability evidence has no conditional distribution and raises. Exactness concerns the calculation under the supplied factorization, not whether the factors describe the world. Elimination order and induced width can make computation expensive even for modest networks [@dechter1999bucket]. The `dafjev.bayesnet/1` GraphSpec JSON is a cross-repo contract; changing its row or shape semantics requires both repositories to land in the same wave.


# Architecture and Contract: Composition and Evaluation Protocol {#sec:architecture}

The layers of [@fig:architecture] support two execution styles. The batch evaluator holds a fixed question set and varies the state; the decision loop holds a decision point and varies time. Both treat failure as data: a failed state or rejected decision is retained in the receipt rather than aborting the surrounding work. The benchmark protocol then freezes task, backend profile, and accounting terms so a report can distinguish what ran from what was planned.

## Batch evaluation

`Evaluator` runs one question set over many states. The synchronous path uses a thread pool; the asynchronous path uses `asyncio.Semaphore` on the caller's loop. Each state receives an evaluation record with answers, measured latency, and an optional error. A malformed state or transport failure is captured in that record and never aborts the batch. The summary reports the failure count, aggregates token totals and per-question statistics over successful responses, and computes latency over every record, including failed ones. The asynchronous entry point closes its client at batch end, including cancellation; this single-use lifecycle is intentional for the legacy harness.

## Decision loop

`Decider` implements observe, compose, ask, gate, fail-open, act. [@fig:decision-loop] shows the control flow. The loop renders a state, builds a question set, asks the client, applies an optional confidence gate, maps answers to a typed action, and falls back to a deterministic floor action whenever anything is missing or wrong. `decide()` never raises; the fallback hook is the floor and must not raise.

![The `Decider` loop in `decider.py`. Every fallback is classified into a closed reason taxonomy and emitted as a JSON-safe `DecisionEvent`.](../output/figures/decision-loop.png){#fig:decision-loop width=92% alt="A left-to-right decision loop. The state is observed, questions are composed, the client is asked, and a gate either accepts the answers for mapping to an action or sends control to a deterministic fallback. Ask and mapping errors also reach the fallback. Both the mapped action and the fallback terminate in the act step."}

The reasons are `not_asked`, `no_key`, `client_error`, `latched`, `budget`, `breaker`, `compose_error`, `ask_error`, `gate`, `mapping_error`, and `error`. A client factory that raises or returns `None` latches `client_error`; `max_consecutive_failures` latches `latched`. A cache hit and a `should_ask` veto retain precedence. Paid usage and request identifiers survive gate and mapping fallbacks, so a fallback action does not erase the fact that a request was made.

## Benchmark protocol

A backend receives a state and frozen typed questions and returns predictions plus an attempt receipt. A profile declares primitive support, option and input limits, authentication scope, output provenance, and probability meaning. A dataset view binds prepared bytes, a split, and a target convention. A protocol binds question and option order, model or comparator settings, seed, and cell order. The runner combines these into immutable cells. A cell is the scheduling unit; it can contain several question-level decisions and several physical requests.

Planning and reporting perform no inference. Catalog retrieval is a separate public metadata operation. Execution requires actual capability, financial, and resource admission; a saved plan does not grant those conditions. Reports retain dataset identifiers, prepared-input hashes, planned counts, probability-meaning availability, and attempt outcomes. Markdown, JSON, and PDF summaries can be regenerated from selected records without a new model request.

::: {.proposition #prop:status-partition}
Every planned benchmark cell has exactly one reported terminal status: completed, unsupported, failed, unresolved, or unattempted. A started cell without a terminal outcome is unresolved; a cell that never started is unattempted; an inapplicable task/backend pair is unsupported. The statuses are disjoint and their union is the frozen planned obligation.
:::

[The status-partition proposition](#prop:status-partition) is the reporting invariant behind the coverage figures and tables. It prevents a difficult or unsupported arm from disappearing from the denominator. Attempted-outcome coverage and planned-decision coverage are separate: the first describes the observed subset, the second the entire obligation.

## Graphical inference and elicitation

The graphical module implements finite discrete Bayes nets with exact variable elimination under [@eq:posterior], plus topological order, validation, most-probable explanation, sampling, and conditional scenarios. `decompose_single_parent` preserves the joint while introducing auxiliary chains; it is scoped to original nodes and mitigates a multi-parent transition stall observed in the RxInfer bridge. Model-injected elicitation asks for every conditional row in one batched `choice` request and can propose edges under a bounded search objective; rows are retained as answered and must satisfy mass validation. A structure proposal remains a graph proposal without causal identification. Evidence acquisition reveals the unobserved variable with maximum current marginal entropy and records the assignment and fixed observation cost; that heuristic does not optimize expected information gain or downstream decision value [@mackay1992active].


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

![Hosted attempt lifecycle. Reservation precedes transport; a run receipt precedes reconciliation; unknown billing stops further admission. The schematic carries no measured cost or timing.](../output/figures/attempt-lifecycle.png){#fig:attempt-lifecycle width=92% alt="A vertical accounting flow. A frozen plan and allocation reach an admission decision. Unknown or unreviewed billing stops hosted admission; an approved liability is reserved before transport. Each transport attempt produces an attempt receipt, which is reconciled. A known charge proceeds to the next planned cell; an unknown charge stops admission."}

[@fig:attempt-lifecycle] is a control-flow diagram, not a billing model. Reported charges, reserved liability, and local economic cost are different measurements. Known API charges are summed exactly; an unknown charge remains unknown. A nominally free model does not reconcile a response with missing billing metadata. A separately reviewed continuation may retain a finished historical unknown charge under an exact request-specific upper bound; the held bound consumes the existing allowance and remains distinct from reported charges. Unfinished transport, malformed accounting, overcharges, and new unreviewed uncertainty still stop admission.

[@tbl:statuses] fixes the cell vocabulary. A started request without a terminal outcome is not evidence that the cell never ran, and a never-started cell is not a failed prediction.

| Status | Meaning | Denominator treatment |
|---|---|---|
| Completed | Terminal outcome retained | Attempted coverage |
| Unsupported | Task/backend inapplicable | Planned obligation |
| Failed | Terminal failure retained | Attempted coverage |
| Unresolved | Started without terminal outcome | Planned obligation |
| Unattempted | Never started | Planned obligation |
: Benchmark cell statuses and denominator treatment. The statuses partition the frozen planned obligation under [the status-partition proposition](#prop:status-partition). {#tbl:statuses}


# Evidence: Selected Measurements and Execution Coverage {#sec:evidence}

The selected evidence is heterogeneous: historical hosted API receipts, completed offline CPU comparators, a partial native sensitivity study, a halted hosted pilot, and a later native hosted capability cut. [@fig:evidence-tiers] shows how they enter the manuscript. Each tier remains separate; software verification cannot upgrade an older inference receipt, and a capability probe cannot fill a missing quality observation.

![Evidence tiers and the shared selection. Prose, figures, and generated variables consume the same SHA-256-bound inputs; the verification record is a separate tier from model execution.](../output/figures/evidence-tiers.png){#fig:evidence-tiers width=92% alt="An evidence flow. Source and dataset identity feeds unit verification, historical benchmark receipts, and study summaries. Verification and the selected receipts and studies meet in the evidence.json selection, which feeds both the manuscript variable map and the selected figures; those two feed the rendered report."}

## Historical API receipts

The batching benchmark compares one batched call with one sequential single-question call per question at widths of 5, 10, and 20. It measures wall time and token usage but retains no paired answers, so it does not establish decision equivalence. The sequential strategy re-sends the state once per question; batching shares a round trip and state transmission. [@tbl:benchmarks] summarizes the selected values. At the widest width the sequential strategy consumes 4.22 times the tokens of the batched call; this is total tokens, not reported USD.

| Measurement | Setting | Selected value |
|---|---|---|
| Batching wall-time speedup | 5 questions | 3.98x |
| Batching wall-time speedup | 10 questions | 8.77x |
| Batching wall-time speedup | 20 questions | 18.55x |
| Sequential/batched total-token ratio | 20 questions | 4.22 |
| Composite-score pipeline wall time | p50 / p95, 6 runs | 0.133 s / 0.242 s |
| Intent-routing pipeline wall time | p50 / p95, 6 runs | 0.129 s / 0.152 s |
| Proxy-agreement ECE | 6 states x 5 repeats | 0.0730 |
| Proxy-agreement Brier score | same run | 0.0252 |
| Mean pairwise noul gap | same run | 0.0050 |
: Selected historical API measurements recorded on 2026-09-16 against the jev-latest model, with calibration on 2026-09-16 against jev-latest. Values are injected from the selected JSON. Calibration uses modal repeat agreement as the correctness target, not independent ground truth. {#tbl:benchmarks}

The pipeline benchmark measures the network call plus local composition; no isolated transport or composition baseline was recorded. The calibration benchmark runs 6 states 5 times each and scores choice answers under a self-consistency proxy: a sample is correct when it agrees with the modal choice across repeats. Noul answers are scored for repeat stability. No external ground truth is consulted, so the ECE of 0.0730 and Brier score of 0.0252 describe confidence against modal self-agreement, not independent accuracy.

## CPU comparator studies

The selected offline comparison comprises 9 serial jobs with 93046 planned cells: 68894 completed and 24152 unsupported, with 68870 completed quality cells retained separately. Fixed training-frequency references, TF-IDF logistic regression, and histogram gradient boosting provide reproducible comparators; unsupported text/numeric combinations remain visible. These jobs made no model-provider HTTP requests, and absence of API billing does not quantify local compute expense.

On the canonical final-train test views, fixed TF-IDF logistic regression achieves 87.69% accuracy on BANKING77 and 79.84% on CLINC150/OOS. These are supervised comparator results, not measurements of Jev, Kev, Jeff, or a hosted chat model. Official tests had prior exposure; fixed settings and retained provenance make the evaluation auditable but do not create a new untouched holdout. On Wine, the numeric comparator's raw bin-index MAE is 0.2770, versus 0.3319 for the training-frequency reference; classification accuracy and scalar error need not rank models identically, and the bins change the original grade target [@cortez2009wine].

The leakage-clean sensitivity removes view-specific overlaps and conflicting labels before a separate fit, so canonical and cleaned metrics describe distinct treatments. BANKING77 training-fold rotations evaluate every original training example once as validation, and the pooled out-of-fold interval resamples retained groups with predictions fixed; shared training examples make errors dependent [@bengio2004variance]. Validation gates expose a quality/coverage tradeoff under [the selective-policy definition](#def:selective-policy): adaptive threshold scanning and limited group counts prevent reading the recorded Wilson bounds as simultaneous deployment guarantees [@geifman2017selective].

## Partial and hosted evidence

The later native sensitivity study retains 2005 completed cells, alongside unsupported, failed, unresolved, and future unattempted work. Its compact cohort and source differ from the CPU comparison; resource interruptions, inherited wall allowances, and unknown operational windows prevented full execution. Completed predictions remain descriptive for their actual questions and settings.

The earlier frozen hosted pilot has 18065 planned cells and made 1 actual HTTP attempt. It retains 1 failed, 19 unsupported, and 18045 unattempted cells. The native Decisions capability probe returned a not-found response, with no resolved model or provider, usable prediction, tokens, or charge. No hosted quality, warm-repeat, or graphical experiment ran. The shared allocation is USD 25. At that cut, 1 unknown-billing attempt stopped further admission; a later reviewed exact-request bound permits continuation while retaining the original unknown charge and the unchanged allowance.

The independently selected native hosted capability study freezes 25077 cells across real datasets, synthetic controls, and graphical tasks. Its capability phase records 12 successful probes and 12 physical requests, with USD 0.000556920 reported billing. Requests resolve to the pinned TypeSafe Jev revision through the documented Decisions endpoint; complete BANKING77 and CLINC option sets, the ordinal Wine task, and synthetic native primitives are exercised without changing vocabulary. Each capability row is an actual selected validation fixture, and repeated BANKING77 rows belong to distinct declared folds. The probes demonstrate that the particular complete requests succeeded, not a maximum option or context limit, full-test quality, or a ranking. The cut retains 25065 future cells and no primary quality or warm-repeat result.

## Interpretation

Batching reduced wall time and total-token use for this workload and requested model alias; paired answer equivalence and monetary savings remain unmeasured. Pattern latency includes transport and composition, so composition overhead cannot be isolated. Reported confidence and noul stability describe repeated self-agreement, which can coexist with incorrect decisions. The CPU comparators establish reproducible supervised baselines on their declared views, not model-family rankings. The native and hosted studies establish execution coverage, capability, and accounting behavior at their cuts, not completed quality matrices. Under [the status-partition proposition](#prop:status-partition), missing and unsupported cells remain part of the reported obligation.


# Evidence: Protocols, Datasets, and Measurement Units {#sec:protocols}

The results in [@sec:evidence] combine separately selected receipts, CPU studies, and partial execution reports. This section distinguishes their protocols, data roles, and identities from the current software and render environment. Reproduction preserves intent and provenance; it does not promise identical responses from a changing remote service.

## Datasets and evaluation roles

BANKING77 supplies fine-grained banking intents [@casanueva2020intent]; CLINC supplies intent classification with explicit out-of-scope examples [@larson2019oos]. Their official test splits are retained. Wine combines red and white physicochemical observations with an explicit wine-type feature [@cortez2009wine]. The benchmark projects original quality grades into ordered bins and reports the source-grade distribution and information loss separately. This projection is a new evaluation target, not a reproduction of the original regression results.

Train fits baselines; validation selects policy thresholds; test evaluates the frozen rule. Prior test exposure remains disclosed and is not undone by this role assignment. Frozen fold packs bind original row inventories, grouping, assignments, algorithm, seed, and preparation dependencies. Selection views omit the designated test split. Final-train views refit on non-test training and validation data, retain test scoring, and contain no validation pool for transferring an earlier-fitted policy.

Canonical and leakage-clean views remain distinct. Input-group overlap and conflicting-label exclusion are view-specific, applied before a new fit. The exclusion rule can use labels; it is disclosed as a sensitivity analysis rather than a label-blind procedure. It addresses overlap within these prepared splits, not possible overlap with a pretrained model's undisclosed corpus. Within-corpus cleaning and pretrained-model contamination are different problems; the latter requires training-exposure information or a valid detection method [@oren2024contamination].

## Source and custody identity

The benchmark format records exact prepared dataset bytes, source and configuration hashes, model profiles, probability and confidence provenance, seed, cell order, limits, and every attempted request. Its append-only journal and independent saved head retain all attempts, failures, and unresolved starts. Input and source identity are checked before and after execution; report reduction rechecks inputs. Resume avoids automatic replay of uncertain paid attempts. Reported spend, unresolved liability, and unknown local cost remain distinct.

The current package and render edition is daf-jev 2026.12.12, generated under 3.15.2 on `macOS-27.2.1-arm64-arm-64bit-Mach-O`. Those values describe variable generation, not the historical benchmark environment. Old receipts lack a complete source, Python, hardware, and dependency identity; those fields remain unknown. Documentation claims are grounded in a retained hash-manifested TypeSafe snapshot (708902db9820d9d8, 111 pages), which identifies documentation bytes, not model weights or current hosted behavior. The build timestamp 2026-12-23T03:21:57Z is neither the render time nor a benchmark execution date.


# Verification: Tests, Evidence Selection, and Render Gates {#sec:verification}

Verification concerns the software and reporting chain, not the truth of a model's predictions. The repository separates four observations: unit and integration tests, collection of live tests without executing them, SHA-256-bound selection of historical and study evidence, and render gates for citations, references, images, and layout. None upgrades a historical inference receipt into a new model run.

## Tests

The suite follows a no-mock convention. The network stand-in is a real local HTTP server on an ephemeral loopback port with programmable queued responses and per-request hit recording. Tests drive the real `HttpxTransport` and `JevClient` through it, including retry after a 429 with a retry hint, error mapping for 401, 422, and 529, timeout handling, persistent connections, and cancellation. Relocating an input path is not treated as patching behavior; tests point parameterized seams at fixture paths rather than replacing module globals.

The selected record binds 72 test files, 2520 unit tests, and 2 live tests. Coverage is 93.20% under the configured branch-coverage gate on `src/`. Live tests skip without an explicitly supplied process-environment key; skipped live tests do not establish live acceptance. Collection counts and completed runtime coverage are different observations. The record also checks that source, test, script, config, and documentation inventories agree before and after capture.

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


# Limitations and Discussion {#sec:limitations}

The report's claims are bounded by its evidence. The implementation is tested software at a specific revision; the historical API measurements describe one workload and a requested model alias; the CPU studies describe fixed supervised comparators on disclosed views; the native and hosted studies describe execution coverage at selected cuts. No common all-provider quality, latency, or cost-per-correct-decision ranking follows from these records.

## Relation to prior work

Formal constraints can remove many syntactic failure modes from generated output [@willard2023guided]. Provider JSON-schema interfaces bring these methods to ordinary calls, subject to endpoint-specific support [@openrouter2026structured]. Native decision interfaces instead expose typed judgments and often distributions directly. Neither route makes semantics correct by construction. A controlled comparison must hold task, state, vocabulary, output interpretation, and execution treatment fixed before attributing differences to the model interface. TypeSafe's RLCD description supplies a training motivation [@typesafe2026systemoneconcept], without establishing a reproducible recipe or an independently verified guarantee for all domains. Launch coverage and commentary are historical context [@register2026jev; @orcarouter2026jev; @elsolitario2026jev], not evidence for the architecture or present capability.

Proper scoring rules evaluate probability forecasts through their relationship to outcomes [@brier1950verification; @gneiting2007proper]. Sharpness alone is not calibration. Neural-network calibration research shows why fitting and evaluating an uncertainty transformation requires held-out data [@guo2017calibration]. The present comparators record class estimates and training frequencies; they do not demonstrate post-hoc temperature calibration or a general calibrated-posterior interpretation. Selective classification studies how a predictor can abstain while controlling accepted error [@geifman2017selective]. Its guarantees depend on stated assumptions and threshold construction; the validation Wilson rule is auditable, but adaptive scanning does not inherit those guarantees, as [the selective-policy definition](#def:selective-policy) states.

FrugalGPT studies learned cascades of differently priced language models [@chen2024frugalgpt]; its cost/quality motivation applies here, but a cascade must include weak-call cost, invoked strong calls, failures, and retries, and validate the router on data separate from test evaluation. HELM argues for broad evaluation across scenarios and metrics rather than one aggregate score [@liang2023helm]; the framework follows that direction without claiming every HELM dimension or fairness across protected groups. BANKING77 and CLINC were designed for intent recognition [@casanueva2020intent; @larson2019oos], and the fixed bag-of-words comparator is not a reproduction of their architectures. Wine supplies a different modality and target geometry [@cortez2009wine]. Exact variable elimination gives exact inference for a specified factorization, with complexity governed by graph structure and elimination order [@dechter1999bucket]; model-supplied factors introduce a separate identification problem. Active data selection asks which observation is expected to be informative [@mackay1992active]; the maximum-marginal-entropy policy does not optimize expected information gain or downstream utility per cost.

## Limits of the selected evidence

The historical API workload lacks complete weight, environment, and paired-answer identity. Its batching result does not establish decision equivalence, and its calibration result uses a self-consistency proxy rather than an independent label. The CPU studies use fixed settings and disclose prior official-test exposure; grouped intervals concern fixed predictions rather than refit uncertainty. The native study is partial and uses a different compact cohort. The earlier hosted study halted after an unsuccessful probe with unresolved billing; a reviewed request-specific bound permits continuation without changing that missing charge into a measurement. The native Jev capability cut establishes successful complete validation requests, while subsequent quality work remains outside that cut.

The validation rules also have limits. [The admissible-row definition](#def:admissible-row) accepts a row within a precision allowance; it does not prove the latent distribution. Strict decoding rejects ambiguity; it does not detect a semantically wrong but well-formed answer. The circuit breaker, budget, and decider latches improve operational resilience, not model quality, and a fail-open floor action can be wrong. A confidence gate can rank answers without accurately estimating their probability of correctness. Deployment additionally needs the costs of rejected decisions, escalation capacity, and shift monitoring; high accepted accuracy at negligible coverage can be operationally unhelpful.

## Design choices

The package never renormalizes a reported distribution, because silent repair would erase the distinction between a provider's output and the evaluator's arithmetic. Unknown billing remains unknown, because a guessed charge would corrupt admission and reconciliation. The decider fails open with a classified reason, because a long-running loop needs a deterministic floor and a receipt rather than an exception that stops the application. Gates are selected on validation and frozen before test, because selecting on evaluation data would make coverage and risk optimistic. Exact graphical inference is conditioned on supplied factors, because the implementation can check the calculation but not the world.


# Glossary {#sec:glossary}

**Admissible row.** A reported probability row that is finite, bounded entrywise between zero and one, and within the declared mass allowance of [the admissible-row definition](#def:admissible-row); admissibility does not establish meaning or correctness.

**Attempt receipt.** The immutable record of one physical attempt, including request identity, terminal status, usage, charge fields, and error text [the attempt-receipt definition](#def:attempt-receipt).

**Cell.** The benchmark scheduling unit. A cell can contain several question-level decisions and several physical requests.

**Coverage.** The fraction of decisions or cells for which a policy or execution produced the required outcome. Planned coverage uses the full frozen obligation; attempted coverage uses the observed subset.

**Evidence selection.** The explicit path and SHA-256 binding in `docs/manuscript/evidence.json` that fixes which historical and study inputs feed the manuscript and figures.

**Planned denominator.** The complete frozen set of cells or decisions in a study, including unsupported, failed, unresolved, and unattempted members.

**Probability meaning.** The declared interpretation of a distribution, such as a training-label frequency, an estimated class probability, an analytical conditional probability, or an undocumented provider score.

**Proxy agreement.** Agreement with the modal answer across repeated calls on the same state. It measures repeat stability, not correctness against an independent label.

**Selective policy.** An acceptance rule with a threshold, a decision loss, and a fallback, evaluated through coverage and accepted risk [the selective-policy definition](#def:selective-policy).

**Unresolved.** A started cell or attempt without a terminal outcome. It is not completed and not equivalent to a never-started cell.

**Unsupported.** A planned task/backend combination that the declared profile cannot execute. It remains in the planned obligation.

# References {#sec:references}

The bibliography distinguishes primary methodological papers and dataset publications from provider documentation and historical launch coverage. Proper scoring, calibration, selective prediction, cascades, exact inference, and benchmark-overlap claims are attributed to their primary research sources. Documentation citations describe the recorded interface, not empirical acceptance of a present service. All citation keys resolve through `docs/manuscript/references.bib` using the repository's bibliography pipeline.
