# Abstract {#sec:abstract}

Software decisions require more than valid model output: a declared task, a complete answer vocabulary, an interpretable uncertainty claim, an evaluated policy, and reliable execution. daf-jev supplies typed native decision clients, pure composition, provider adapters, and a frozen benchmarking protocol for local models, hosted decision endpoints, constrained generation, and supervised references. It retains output provenance and probability meaning rather than treating a generated label as a belief distribution.

The report separates four questions that can share one JSON shape: whether a row is numerically admissible, what its probabilities mean, how it scores against an independent target, and whether a policy built on it has acceptable coverage and cost. It states the decision contract as numbered definitions, describes the layered implementation, catalogues failure modes, and reports selected evidence under explicit planned denominators.

Selected historical API receipts show batching speedups of 3.98x, 8.77x, and 18.55x; their reliability diagram is a repeat-agreement proxy, not ground-truth calibration. CPU comparator studies retain 68894 completed cells out of 93046 planned. A halted hosted pilot made 1 attempt and left 18045 cells unattempted. Native hosted capability probes completed 12 validation requests.

Current software coverage is 93.20%, bound to retained verification inputs. Generated variables, figures, and prose share exact selected evidence, including documentation snapshot 708902db9820d9d8. The contribution is a reusable decision-evaluation framework and an explicit account of what the selected experiments establish, not a provider ranking or deployment guarantee.

**Keywords:** decision models, decision-model APIs, probability calibration, batching, confidence-gated routing, Python client, reproducible research
