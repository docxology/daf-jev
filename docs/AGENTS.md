# Working on DAF-JEV documentation

## Toolkit and reference documentation

Start with the [documentation index](README.md) for repository-authored
guides and the [example maintenance guide](../examples/AGENTS.md) for
local checks. Ground Python toolkit descriptions in the
[question builders](../src/daf_jev/questions.py),
[calibration helpers](../src/daf_jev/calibration.py), and their tests.

The [TypeSafe reference snapshot](reference/MANIFEST.json) records the source
URLs, capture date, and hashes for `reference/`, including the nested SDK
pages. Put repository-authored notes and navigation here, outside that mirror.
The local verifier rejects extra Markdown within the snapshot. Use the capture
date when attributing a reference claim.

The [package metadata](../pyproject.toml) requires Python 3.14 or later,
the [checkout pin](../.python-version) selects Python 3.15, and the
[CI workflow](../.github/workflows/ci.yml) lists Python 3.14 and 3.15.
Check the snapshot from the repository root with its explicit manifest.

```bash
uv run --locked --no-sync python scripts/scrape_docs.py --check --manifest docs/reference/MANIFEST.json
```

## Publication documentation

- Make manuscript metadata and bibliography corrections in the
  [manuscript configuration](manuscript/config.yaml) and
  [bibliography](manuscript/references.bib). Route work on rendered copies and
  archived assets through the publication maintainers.
- Check changes to reported findings against the
  [selected manuscript evidence](manuscript/evidence.json) and the
  [discussion of evidence limits](manuscript/08_scope_and_related_work.md).
  Keep the recorded evidence identities and provenance with each claim.
  Refer missing evidence, selection changes, and custody decisions to the
  maintainers responsible for those records.
- Use the [citation metadata](../CITATION.cff) for attribution. Confirm the
  exact version record before identifying a manuscript or result as published.
  The concept DOI identifies the series of deposits.
