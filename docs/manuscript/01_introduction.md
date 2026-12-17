# Scope, Definitions, and Threat Model {#sec:scope_definitions}

Applications need bounded judgments: classify an intent, decide whether a condition holds, or assign a rubric score. Constrained generation can make output parseable [@willard2023guided; @openrouter2026structured], but a valid output must still refer to the right task, preserve the complete answer vocabulary, communicate only the uncertainty it supports, and enter an evaluable policy.

{{PACKAGE_NAME}} is a Python client and evaluation toolkit for that problem. It began as a typed adapter to TypeSafe's System One surface and now includes pure composition, provider dispatch, a batch evaluator, a decision loop, a frozen benchmark protocol, and exact inference over finite discrete Bayes nets. This report describes version {{PACKAGE_VERSION}} (Python {{PACKAGE_PYTHON_MIN}} or newer) and the evidence selected for this edition. It does not report a new training method, a provider ranking, or a deployment guarantee. Terms are collected in [@sec:glossary].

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
