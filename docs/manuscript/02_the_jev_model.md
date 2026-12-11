# Architecture and Contract: Interfaces and Probability Meaning {#sec:contract}

The package is a strict layering: CLI commands, MCP tools, scripts, and benchmarks sit over pure composition, which sits over typed primitives and wire records, which sit over explicit transport and backend boundaries. [@fig:architecture] shows the module graph. Composition and primitives import no I/O machinery, so decision patterns are testable against constructed answers without a network stand-in.

::: {#fig:architecture}

```mermaid
flowchart TB
  subgraph Surface["Ergonomic surface"]
    CLI["CLI: cli.py"]
    MCP["MCP server: mcp_server.py"]
    Scripts["scripts / benchmarks"]
  end
  subgraph Logic["Pure logic"]
    Compose["compose.py"]
    Primitives["primitives.py"]
    Types["_types.py"]
  end
  subgraph Boundary["Explicit I/O boundary"]
    Client["client.py"]
    HTTP["_http.py transport"]
    Backends["benchmark backends"]
    Graphical["graphical.py inference"]
  end
  CLI --> Client
  MCP --> Client
  CLI --> Compose
  MCP --> Compose
  Scripts --> Backends
  Scripts --> Graphical
  Client --> HTTP
  Client --> Types
  Compose --> Types
  Primitives --> Types
  Backends --> Types
```
<!-- alt: A layered module graph. CLI, MCP, and scripts sit at the top; compose, primitives, and wire types form a pure-logic middle; client, transport, benchmark backends, and graphical inference form an explicit I/O boundary at the bottom. Arrows point downward from surfaces to logic and from logic to I/O. -->

*Module layering in `src/daf_jev/`. The pure-logic layer has no network access; the CLI and MCP server are thin adapters over the client and composition functions.*

:::

## Wire contract

The native request carries a state and caller-keyed questions [@typesafe2026apidocs; @typesafe2026primitives]. [@tbl:primitives] summarizes the implemented shapes.

| Primitive | Request criteria | Answer fields |
|---|---|---|
| `noul` | Instructions and optional true/false criteria | Declared probability for the binary condition |
| `choice` | Instructions and a non-empty option vocabulary | Selected label, distribution over the vocabulary, scalar confidence |
| `score` | Instructions and at least two ordered levels | Probability-weighted score, level legend, level distribution, scalar confidence |

: The three native question primitives and the answer fields the parser requires. Builders validate requests eagerly; the parser validates responses before composition. {#tbl:primitives}

[@tbl:primitives] is a shape contract, not a correctness contract. The parser for [@def:question-set] rejects unknown answer types, malformed required fields, non-finite numbers, and rows outside the allowance of [@def:admissible-row]. It does not check that the label is right, that confidence is meaningful, or that the provider used the assumed tokenization. Strict decoding rejects duplicate keys, nonstandard `NaN` and `Infinity`, overflowing numbers, and ambiguous YAML constructs rather than choosing one of two purported values.

## Probability meaning

Validity, concentration, and calibration are distinct. A distribution is valid when it satisfies [@def:admissible-row]; it is concentrated when it favors few outcomes; it is calibrated when its stated probabilities match observed frequencies. A concentrated but systematically wrong forecast can be valid and poorly calibrated. Forecasting theory separates calibration from sharpness and motivates proper scoring rules [@gneiting2007proper].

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

[@prop:composite-invariance] follows from $q$ being a probability distribution on the level indices. Negative weights are accepted for scale-invariant reweighting but void the range guarantee. The weighted score is a caller-owned aggregation, not a learned utility model. `confidence_gate` returns the answer's primary value when confidence meets the caller's threshold and the `below` verdict otherwise. `route` dispatches a `choice` label to a registered handler, gated on confidence, with an optional fallback; `pick` applies the same dispatch across a mapping and skips answers without a `choice` field. These are policy mechanics, not recommendations; [@def:selective-policy] states what must be measured before a gate is useful.

## Graphical contract

The graphical layer represents finite discrete variables, a directed acyclic graph, and complete conditional probability tables. Exact variable elimination computes

$$
P(q\mid e)=\frac{\sum_z\prod_i P(x_i\mid \mathrm{pa}_i)}{P(e)},
$$ {#eq:posterior}

where the numerator fixes query and evidence assignments and sums hidden variables. Zero-probability evidence has no conditional distribution and raises. Exactness concerns the calculation under the supplied factorization, not whether the factors describe the world. Elimination order and induced width can make computation expensive even for modest networks [@dechter1999bucket]. The `dafjev.bayesnet/1` GraphSpec JSON is a cross-repo contract; changing its row or shape semantics requires both repositories to land in the same wave.
