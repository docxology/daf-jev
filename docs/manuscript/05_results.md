# Evidence: Selected Measurements and Execution Coverage {#sec:evidence}

The selected evidence is heterogeneous: historical hosted API receipts, completed offline CPU comparators, a partial native sensitivity study, a halted hosted pilot, and a later native hosted capability cut. [@fig:evidence-tiers] shows how they enter the manuscript. Each tier remains separate; software verification cannot upgrade an older inference receipt, and a capability probe cannot fill a missing quality observation.

::: {#fig:evidence-tiers}

```mermaid
flowchart LR
  Source["Source and dataset identity"] --> Tests["Unit and live-collection verification"]
  Source --> Bench["Historical benchmark receipts"]
  Source --> Studies["CPU, native, hosted study summaries"]
  Tests --> Verification["Retained verification record"]
  Bench --> Selection["evidence.json selection"]
  Studies --> Selection
  Verification --> Selection
  Selection --> Variables["Manuscript variable map"]
  Selection --> Figures["Selected figures"]
  Variables --> Render["Rendered report"]
  Figures --> Render
```
<!-- alt: An evidence flow. Source and dataset identity feeds unit verification, historical benchmark receipts, and study summaries. Verification and the selected receipts and studies meet in the evidence.json selection, which feeds both the manuscript variable map and the selected figures; those two feed the rendered report. -->

*Evidence tiers and the shared selection. Prose, figures, and generated variables consume the same SHA-256-bound inputs; the verification record is a separate tier from model execution.*

:::

## Historical API receipts

The batching benchmark compares one batched call with one sequential single-question call per question at widths of {{CONFIG_BATCHING_N5}}, {{CONFIG_BATCHING_N10}}, and {{CONFIG_BATCHING_N20}}. It measures wall time and token usage but retains no paired answers, so it does not establish decision equivalence. The sequential strategy re-sends the state once per question; batching shares a round trip and state transmission. [@tbl:benchmarks] summarizes the selected values. At the widest width the sequential strategy consumes {{BENCH_BATCHING_TOKEN_RATIO_N20}} times the tokens of the batched call; this is total tokens, not reported USD.

| Measurement | Setting | Selected value |
|---|---|---|
| Batching wall-time speedup | {{CONFIG_BATCHING_N5}} questions | {{BENCH_BATCHING_SPEEDUP_N5}}x |
| Batching wall-time speedup | {{CONFIG_BATCHING_N10}} questions | {{BENCH_BATCHING_SPEEDUP_N10}}x |
| Batching wall-time speedup | {{CONFIG_BATCHING_N20}} questions | {{BENCH_BATCHING_SPEEDUP_N20}}x |
| Sequential/batched total-token ratio | {{CONFIG_BATCHING_N20}} questions | {{BENCH_BATCHING_TOKEN_RATIO_N20}} |
| Composite-score pipeline wall time | p50 / p95, {{BENCH_PATTERNS_RUNS}} runs | {{BENCH_PATTERNS_COMPOSITE_P50_S}} s / {{BENCH_PATTERNS_COMPOSITE_P95_S}} s |
| Intent-routing pipeline wall time | p50 / p95, {{BENCH_PATTERNS_RUNS}} runs | {{BENCH_PATTERNS_ROUTING_P50_S}} s / {{BENCH_PATTERNS_ROUTING_P95_S}} s |
| Proxy-agreement ECE | {{BENCH_CALIB_STATES}} states x {{BENCH_CALIB_REPEATS}} repeats | {{BENCH_CALIB_ECE}} |
| Proxy-agreement Brier score | same run | {{BENCH_CALIB_BRIER}} |
| Mean pairwise noul gap | same run | {{BENCH_CALIB_MEAN_GAP}} |

: Selected historical API measurements recorded on {{BENCH_DATE}} against the {{BENCH_MODEL}} model, with calibration on {{BENCH_CALIB_DATE}} against {{BENCH_CALIB_MODEL}}. Values are injected from the selected JSON. Calibration uses modal repeat agreement as the correctness target, not independent ground truth. {#tbl:benchmarks}

The pipeline benchmark measures the network call plus local composition; no isolated transport or composition baseline was recorded. The calibration benchmark runs {{BENCH_CALIB_STATES}} states {{BENCH_CALIB_REPEATS}} times each and scores choice answers under a self-consistency proxy: a sample is correct when it agrees with the modal choice across repeats. Noul answers are scored for repeat stability. No external ground truth is consulted, so the ECE of {{BENCH_CALIB_ECE}} and Brier score of {{BENCH_CALIB_BRIER}} describe confidence against modal self-agreement, not independent accuracy.

## CPU comparator studies

The selected offline comparison comprises {{STUDY_CPU_JOBS}} serial jobs with {{STUDY_CPU_PLANNED}} planned cells: {{STUDY_CPU_COMPLETED}} completed and {{STUDY_CPU_UNSUPPORTED}} unsupported, with {{STUDY_CPU_QUALITY}} completed quality cells retained separately. Fixed training-frequency references, TF-IDF logistic regression, and histogram gradient boosting provide reproducible comparators; unsupported text/numeric combinations remain visible. These jobs made no model-provider HTTP requests, and absence of API billing does not quantify local compute expense.

On the canonical final-train test views, fixed TF-IDF logistic regression achieves {{STUDY_BANK_ACCURACY_PCT}}% accuracy on BANKING77 and {{STUDY_CLINC_ACCURACY_PCT}}% on CLINC150/OOS. These are supervised comparator results, not measurements of Jev, Kev, Jeff, or a hosted chat model. Official tests had prior exposure; fixed settings and retained provenance make the evaluation auditable but do not create a new untouched holdout. On Wine, the numeric comparator's raw bin-index MAE is {{STUDY_WINE_MAE}}, versus {{STUDY_WINE_PRIOR_MAE}} for the training-frequency reference; classification accuracy and scalar error need not rank models identically, and the bins change the original grade target [@cortez2009wine].

The leakage-clean sensitivity removes view-specific overlaps and conflicting labels before a separate fit, so canonical and cleaned metrics describe distinct treatments. BANKING77 training-fold rotations evaluate every original training example once as validation, and the pooled out-of-fold interval resamples retained groups with predictions fixed; shared training examples make errors dependent [@bengio2004variance]. Validation gates expose a quality/coverage tradeoff under [@def:selective-policy]: adaptive threshold scanning and limited group counts prevent reading the recorded Wilson bounds as simultaneous deployment guarantees [@geifman2017selective].

## Partial and hosted evidence

The later native sensitivity study retains {{STUDY_NATIVE_COMPLETED}} completed cells, alongside unsupported, failed, unresolved, and future unattempted work. Its compact cohort and source differ from the CPU comparison; resource interruptions, inherited wall allowances, and unknown operational windows prevented full execution. Completed predictions remain descriptive for their actual questions and settings.

The earlier frozen hosted pilot has {{STUDY_HOSTED_PLANNED}} planned cells and made {{STUDY_HOSTED_ATTEMPTS}} actual HTTP attempt. It retains {{STUDY_HOSTED_FAILED}} failed, {{STUDY_HOSTED_UNSUPPORTED}} unsupported, and {{STUDY_HOSTED_UNATTEMPTED}} unattempted cells. The native Decisions capability probe returned a not-found response, with no resolved model or provider, usable prediction, tokens, or charge. No hosted quality, warm-repeat, or graphical experiment ran. The shared allocation is USD {{STUDY_HOSTED_LIMIT_USD}}. At that cut, {{STUDY_HOSTED_UNRESOLVED_BILLING}} unknown-billing attempt stopped further admission; a later reviewed exact-request bound permits continuation while retaining the original unknown charge and the unchanged allowance.

The independently selected native hosted capability study freezes {{NATIVE_HOSTED_PLANNED}} cells across real datasets, synthetic controls, and graphical tasks. Its capability phase records {{NATIVE_HOSTED_PROBES_COMPLETED}} successful probes and {{NATIVE_HOSTED_ATTEMPTS}} physical requests, with USD {{NATIVE_HOSTED_REPORTED_COST_USD}} reported billing. Requests resolve to the pinned TypeSafe Jev revision through the documented Decisions endpoint; complete BANKING77 and CLINC option sets, the ordinal Wine task, and synthetic native primitives are exercised without changing vocabulary. Each capability row is an actual selected validation fixture, and repeated BANKING77 rows belong to distinct declared folds. The probes demonstrate that the particular complete requests succeeded, not a maximum option or context limit, full-test quality, or a ranking. The cut retains {{NATIVE_HOSTED_UNATTEMPTED}} future cells and no primary quality or warm-repeat result.

## Interpretation

Batching reduced wall time and total-token use for this workload and requested model alias; paired answer equivalence and monetary savings remain unmeasured. Pattern latency includes transport and composition, so composition overhead cannot be isolated. Reported confidence and noul stability describe repeated self-agreement, which can coexist with incorrect decisions. The CPU comparators establish reproducible supervised baselines on their declared views, not model-family rankings. The native and hosted studies establish execution coverage, capability, and accounting behavior at their cuts, not completed quality matrices. Under [@prop:status-partition], missing and unsupported cells remain part of the reported obligation.
