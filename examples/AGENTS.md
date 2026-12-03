# Working on DAF-JEV examples

Use the [example index](README.md) for each script's purpose and setup. For
changes to question construction or calibration prose, use the
[question-builder fixtures](../tests/unit/test_questions.py) and
[calibration fixtures](../tests/unit/test_calibration.py). They cover local
inputs and expected outputs. The calibration walkthrough uses canned
confidence values and measures agreement with its acceptance threshold.

From the repository root after `uv sync --locked --extra dev`, check the
walkthrough's arguments and run the focused fixture tests.

```bash
uv run --locked --no-sync python examples/calibration_walkthrough.py --help
uv run --locked --no-sync python -m pytest -q tests/unit/test_questions.py tests/unit/test_calibration.py
```

Report results from those commands as a focused check. See the
[test guide](../tests/README.md) for the full offline gate.
