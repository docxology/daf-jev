# DAF-JEV manuscript

The numbered Markdown files are the maintained report. They are ordered as an
abstract; scope, definitions, and threat model; architecture and contract;
operations and failure modes; evidence; verification; limitations and
discussion; glossary; and references. [`config.yaml`](config.yaml) defines paper
metadata, [`references.bib`](references.bib) holds the citations, and
[`evidence.json`](evidence.json) binds each selected result to its SHA-256. See
the [documentation index](../README.md) and
[reproducibility guide](../reproducibility.md) for the project and its evidence
requirements.

## Sections

- [`00_abstract.md`](00_abstract.md) — Abstract
- [`01_introduction.md`](01_introduction.md) — Scope, definitions and threat model
- [`02_the_jev_model.md`](02_the_jev_model.md) — Interfaces and probability meaning
- [`03_methodology.md`](03_methodology.md) — Composition and evaluation protocol
- [`04_integration_surfaces.md`](04_integration_surfaces.md) — Operations and failure modes
- [`05_results.md`](05_results.md) — Selected measurements and execution coverage
- [`06_experimental_setup.md`](06_experimental_setup.md) — Protocols, datasets and measurement units
- [`07_reproducibility.md`](07_reproducibility.md) — Tests, evidence selection and render gates
- [`08_scope_and_related_work.md`](08_scope_and_related_work.md) — Limitations and discussion
- [`99_references.md`](99_references.md) — Glossary and references

## Render

The [filter guide](filters/README.md) and [standalone TeX guide](render/README.md)
describe the source files used by the two rendering paths.

From a clean DAF-JEV checkout, install Pandoc, XeLaTeX, BibTeX, the packages
listed in [`render/preamble.tex`](render/preamble.tex), the Latin Modern Roman
and Math fonts, and DejaVu Sans Mono. Install the Python dependencies with
`uv sync --locked --extra dev --extra figures --extra benchmark`.

When validating the layout, use the checked-in, previously validated token map
and figures. For current source statistics, first capture and select
[verification evidence](../reproducibility.md#retained-verification-for-exact-offline-regeneration)
and regenerate the token map and figures from the selected inputs.

The report links directly to the labeled definition and proposition blocks.
The Template formalism filter numbers those blocks without changing their
anchors. Equations, figures, and tables retain the citation-form cross-references
(`[@eq:...]`, `[@fig:...]`, `[@tbl:...]`) resolved by `pandoc-crossref`.
The standalone renderer converts supported citation-form labels to LaTeX
`\ref` and rejects unrecognized cross-references. It omits the canonical
formalism filter, so it does not number the formalism blocks; labelled display
equations are emitted as numbered LaTeX equations. Use the pinned Template
recipe when an external Template edition is needed; the in-repository
standalone renderer does not reproduce that Template pipeline.

The [claim ledger](claim_ledger.yaml) traces the probability-row mass tolerance
to the [parser constant](../../src/daf_jev/_types.py).

```bash
uv run --locked --no-sync python scripts/render_pdf.py \
  --output output/pdf/reproduction-new.pdf \
  --artifacts-dir .benchmarks/reproduction-build-new
```

Use fresh output paths. Review the renderer's bibliography and LaTeX checks,
then open the PDF and verify its sections, references, figures, and text across
all pages. The saved map used for layout checks retains its original source and
test statistics.

### Canonical fallback

A uniform `pandoc … [0-9][0-9]_*.md` fallback is not available for this
manuscript. The numbered chapters are templates with unhydrated `{{…}}`
variables, and the definitions, propositions, equations and figures are
resolved by the pinned-template hydration and figure-registry path below.
Running the uniform command leaves those variables literal, so it does not
produce a valid edition. `filters/mermaid.lua` and `filters/formalism.lua` are
vendored here for the template path; `scripts/render_pdf.py` does not invoke
them, as noted above.

## Pinned template PDF

The commit pin below identifies the historical Template revision this optional
recipe was written against. It is not a claim that the pin is an ancestor of
Template's current `main`, and this repository retains no Template-rendered PDF
or validation receipt for the current prose; the standalone renderer above is
the retained in-repository path.

The [template exemplar](https://github.com/docxology/template/tree/8b2af45ba858e8419e1d9452610c261344ee8e6c/projects/templates/template_code_project/manuscript)
defines the Markdown, configuration, preamble, and bibliography layout. The
[template source resolver](https://github.com/docxology/template/blob/8b2af45ba858e8419e1d9452610c261344ee8e6c/infrastructure/core/project_paths.py#L59-L75)
reads `docs/manuscript/`. Use a disposable checkout of the same JEV commit as a
[template working project](https://github.com/docxology/template/blob/8b2af45ba858e8419e1d9452610c261344ee8e6c/projects/README.md#L208-L223)
so generated copies stay separate from the retained artifacts in your checkout.
The project preamble sets `\geometry{margin=0.25in,includefoot,footskip=10pt}` so the
page-number footer stays inside the declared physical page bounds.

The [authored diagram assets](assets/diagrams/README.md) include offline
Graphviz projections, alternative text and SHA-256 bindings for the four
schematics. The preparation command below stages their PNGs and merges
the supplemental registry into the disposable checkout.

Install Python 3.14 or newer, Pandoc, `pandoc-crossref` v0.3.25a built for
Pandoc, and the TeX packages and fonts from the standalone instructions.
Run the following from the clean DAF-JEV checkout.

```bash
jev_source="$PWD"
render_workspace="$(mktemp -d)"
git clone https://github.com/docxology/template.git "$render_workspace/template"
cd "$render_workspace/template"
git checkout --detach 8b2af45ba858e8419e1d9452610c261344ee8e6c
uv sync --locked --no-dev
mkdir -p projects/working
git clone --no-local "$jev_source" projects/working/daf-jev
git -C projects/working/daf-jev checkout --detach "$(git -C "$jev_source" rev-parse HEAD)"

uv run --locked --no-sync python - <<'PY'
import json
import shutil
from pathlib import Path

from infrastructure.rendering.manuscript_injection import write_resolved_manuscript_tree

project = Path("projects/working/daf-jev").resolve()
variables = json.loads((project / "output/data/manuscript_variables.json").read_text())
write_resolved_manuscript_tree(project, variables)

# The template resolves rendered LaTeX figure paths under output/figures.
matrix = project / "output/reports/hosted-expansion-20261008/admission-matrix.pdf"
figures = project / "output/figures"
shutil.copyfile(matrix, figures / matrix.name)
registry = figures / "figure_registry.json"
entries = json.loads(registry.read_text())
# Supplement the retained registry with the manuscript's authored diagrams.
from hashlib import sha256

diagrams = project / "docs/manuscript/assets/diagrams"
supplement = json.loads((diagrams / "figure_registry.json").read_text())
for label, entry in supplement.items():
    source = project / entry["source"]
    projection = project / entry["projection"]
    asset = diagrams / entry["filename"]
    for path, digest_field in (
        (source, "source_sha256"),
        (projection, "projection_sha256"),
        (asset, "asset_sha256"),
    ):
        if sha256(path.read_bytes()).hexdigest() != entry[digest_field]:
            raise ValueError(f"Diagram source binding mismatch: {path}")
    shutil.copyfile(asset, figures / asset.name)
    entries[label] = entry
entries["fig:hosted_admission"] = {
    "label": "fig:hosted_admission",
    "filename": matrix.name,
    "generated_by": "daf-jev hosted expansion report",
    "alt_text": "Admission decisions by model, backend, and requested study arm.",
}
registry.write_text(json.dumps(entries, ensure_ascii=False, indent=2) + "\n")
PY

uv run --locked --no-sync python scripts/pipeline/stage_03_render.py \
  --project working/daf-jev --skip-manuscript-hydration
uv run --locked --no-sync python scripts/pipeline/stage_04_validate.py \
  --project working/daf-jev
```

Inspect the combined PDF in `projects/working/daf-jev/output/pdf/` and the
validation reports in `projects/working/daf-jev/output/reports/`. Use the
[template stage guide](https://github.com/docxology/template/blob/8b2af45ba858e8419e1d9452610c261344ee8e6c/docs/RUN_GUIDE.md#L563-L574)
for stage options. Rendering is separate from publication acceptance. The
checked-in `output/manuscript/` and `output/pdf/_combined_manuscript.*` files
are historical Template-path artifacts, not a receipt for this recipe at the
current sources.

## Resolved compliance snapshot

`config.yaml` lists the resolved copies under `hydrated/` so the manuscript can be validated and rendered offline by `scripts/check_manuscript.py` without token placeholders. The tokenized numbered sources in this directory remain canonical for the repository's own pipeline. Run `uv run --locked --extra dev python scripts/z_generate_manuscript_variables.py` to write `output/data/manuscript_variables.json`, then `python scripts/refresh_hydrated_manuscript.py` to refresh the tracked `docs/manuscript/hydrated/` snapshot listed in `config.yaml`.
