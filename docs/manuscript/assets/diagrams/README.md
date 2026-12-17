# Authored manuscript diagrams

The Mermaid files retain the original diagram source. The DOT files encode
the same nodes, groups, decision shapes, directed edges and edge labels in a
form Graphviz can render offline. The PNGs are staged for the manuscript.

| Figure | Source | Graphviz projection | Rendered file |
| --- | --- | --- | --- |
| Architecture | [Mermaid](architecture.mmd) | [DOT](architecture.dot) | [PNG](architecture-inline.png) |
| Decision loop | [Mermaid](decision-loop.mmd) | [DOT](decision-loop.dot) | [PNG](decision-loop.png) |
| Attempt lifecycle | [Mermaid](attempt-lifecycle.mmd) | [DOT](attempt-lifecycle.dot) | [PNG](attempt-lifecycle.png) |
| Evidence tiers | [Mermaid](evidence-tiers.mmd) | [DOT](evidence-tiers.dot) | [PNG](evidence-tiers.png) |

The checked-in PNGs were generated with Graphviz 16.1.2 (20261121.0218), using
DejaVu Sans. From this directory, regenerate them with:

```sh
dot -Tpng -Gdpi=180 architecture.dot -o architecture-inline.png
dot -Tpng -Gdpi=180 decision-loop.dot -o decision-loop.png
dot -Tpng -Gdpi=180 attempt-lifecycle.dot -o attempt-lifecycle.png
dot -Tpng -Gdpi=180 evidence-tiers.dot -o evidence-tiers.png
```

Review the four images, then update the SHA-256 values in
[the supplemental registry](figure_registry.json) for changed Mermaid, DOT
or PNG files. Hashes are repository-relative source and output bindings.
Keep captions and alternative text aligned with the numbered sections.
The renderer stages these assets into the working checkout. The historical
`output/figures/architecture.png` keeps its tracked name and bytes.
