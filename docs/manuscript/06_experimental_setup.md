# Evidence: Protocols, Datasets, and Measurement Units {#sec:protocols}

The results in [@sec:evidence] combine separately selected receipts, CPU studies, and partial execution reports. This section distinguishes their protocols, data roles, and identities from the current software and render environment. Reproduction preserves intent and provenance; it does not promise identical responses from a changing remote service.

## Datasets and evaluation roles

BANKING77 supplies fine-grained banking intents [@casanueva2020intent]; CLINC supplies intent classification with explicit out-of-scope examples [@larson2019oos]. Their official test splits are retained. Wine combines red and white physicochemical observations with an explicit wine-type feature [@cortez2009wine]. The benchmark projects original quality grades into ordered bins and reports the source-grade distribution and information loss separately. This projection is a new evaluation target, not a reproduction of the original regression results.

Train fits baselines; validation selects policy thresholds; test evaluates the frozen rule. Prior test exposure remains disclosed and is not undone by this role assignment. Frozen fold packs bind original row inventories, grouping, assignments, algorithm, seed, and preparation dependencies. Selection views omit the designated test split. Final-train views refit on non-test training and validation data, retain test scoring, and contain no validation pool for transferring an earlier-fitted policy.

Canonical and leakage-clean views remain distinct. Input-group overlap and conflicting-label exclusion are view-specific, applied before a new fit. The exclusion rule can use labels; it is disclosed as a sensitivity analysis rather than a label-blind procedure. It addresses overlap within these prepared splits, not possible overlap with a pretrained model's undisclosed corpus. Within-corpus cleaning and pretrained-model contamination are different problems; the latter requires training-exposure information or a valid detection method [@oren2024contamination].

## Source and custody identity

The benchmark format records exact prepared dataset bytes, source and configuration hashes, model profiles, probability and confidence provenance, seed, cell order, limits, and every attempted request. Its append-only journal and independent saved head retain all attempts, failures, and unresolved starts. Input and source identity are checked before and after execution; report reduction rechecks inputs. Resume avoids automatic replay of uncertain paid attempts. Reported spend, unresolved liability, and unknown local cost remain distinct.

The current package and render edition is {{PACKAGE_NAME}} {{PACKAGE_VERSION}}, generated under {{PYTHON_VERSION}} on `{{PLATFORM}}`. Those values describe variable generation, not the historical benchmark environment. Old receipts lack a complete source, Python, hardware, and dependency identity; those fields remain unknown. Documentation claims are grounded in a retained hash-manifested TypeSafe snapshot ({{DOCS_SNAPSHOT_ID}}, {{DOCS_SNAPSHOT_PAGES}} pages), which identifies documentation bytes, not model weights or current hosted behavior. The build timestamp {{GENERATION_TIMESTAMP}} is neither the render time nor a benchmark execution date.
