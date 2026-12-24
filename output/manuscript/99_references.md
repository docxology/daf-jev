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
