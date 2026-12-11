# Abstract {#sec:abstract}

Software decisions require more than valid model output: a declared task, a complete answer vocabulary, an interpretable uncertainty claim, an evaluated policy, and reliable execution. {{PACKAGE_NAME}} supplies typed native decision clients, pure composition, provider adapters, and a frozen benchmarking protocol for local models, hosted decision endpoints, constrained generation, and supervised references. It retains output provenance and probability meaning rather than treating a generated label as a belief distribution.

The report separates four questions that can share one JSON shape: whether a row is numerically admissible, what its probabilities mean, how it scores against an independent target, and whether a policy built on it has acceptable coverage and cost. It states the decision contract as numbered definitions, describes the layered implementation, catalogues failure modes, and reports selected evidence under explicit planned denominators.

Selected historical API receipts show batching speedups of {{BENCH_BATCHING_SPEEDUP_N5}}x, {{BENCH_BATCHING_SPEEDUP_N10}}x, and {{BENCH_BATCHING_SPEEDUP_N20}}x; their reliability diagram is a repeat-agreement proxy, not ground-truth calibration. CPU comparator studies retain {{STUDY_CPU_COMPLETED}} completed cells out of {{STUDY_CPU_PLANNED}} planned. A halted hosted pilot made {{STUDY_HOSTED_ATTEMPTS}} attempt and left {{STUDY_HOSTED_UNATTEMPTED}} cells unattempted. Native hosted capability probes completed {{NATIVE_HOSTED_PROBES_COMPLETED}} validation requests.

Current software coverage is {{TEST_COVERAGE_PCT}}%, bound to retained verification inputs. Generated variables, figures, and prose share exact selected evidence, including documentation snapshot {{DOCS_SNAPSHOT_ID}}. The contribution is a reusable decision-evaluation framework and an explicit account of what the selected experiments establish, not a provider ranking or deployment guarantee.

**Keywords:** {{CONFIG_KEYWORDS}}
