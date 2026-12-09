"""Offline dispatch coverage for the benchmark argparse surface."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import daf_jev.benchmark_datasets as benchmark_datasets
import daf_jev.benchmark_runner as benchmark_runner
from daf_jev.benchmark_datasets import make_synthetic_dataset, save_dataset
from daf_jev.benchmark_runner import plan_run
from daf_jev.cli import main


def _config(tmp_path: Path) -> Path:
    data = tmp_path / "dataset.json"
    save_dataset(make_synthetic_dataset("categorical", seed=13, n=6), data)
    config = {
        "format": "dafjev.benchmark-run/1",
        "seed": 13,
        "budget_usd": "0",
        "sampling": "all",
        "timing_samples": 1,
        "timing_repetitions": 1,
        "capability_probes": False,
        "timeout_s": 2,
        "datasets": [{"path": data.name}],
        "backends": [{"id": "uniform", "kind": "uniform", "model": "uniform"}],
    }
    path = tmp_path / "config.json"
    path.write_text(json.dumps(config))
    return path


def test_dataset_fetch_dispatches_to_explicit_fetch(tmp_path, monkeypatch, capsys) -> None:
    source = tmp_path / "downloads" / "banking77"
    source.mkdir(parents=True)
    fetched = source / "banking77.json"

    def fetch(kind, out_dir):
        assert kind == "banking77"
        assert Path(out_dir) == tmp_path / "downloads"
        return fetched

    monkeypatch.setattr(benchmark_datasets, "fetch_dataset", fetch)
    assert main(["benchmark", "dataset", "fetch", "--kind", "banking77",
                 "--out-dir", str(tmp_path / "downloads")]) == 0
    assert json.loads(capsys.readouterr().out) == {"source_directory": str(source)}


def test_catalog_writes_profiles_output(tmp_path, monkeypatch, capsys) -> None:
    output = tmp_path / "catalog.json"
    profiles = tmp_path / "profiles.json"
    document = {"payload": {"data": [{"id": "first"}, {"id": "second"}]}}
    rows = [{"id": "first"}, {"id": "second"}]
    monkeypatch.setattr(benchmark_runner, "snapshot_catalog", lambda path: document)
    monkeypatch.setattr(benchmark_runner, "catalog_profiles", lambda path: rows)
    assert main(["benchmark", "catalog", "--output", str(output),
                 "--profiles-output", str(profiles)]) == 0
    assert json.loads(capsys.readouterr().out) == {
        "catalog": str(output), "models": 2, "evidence": "discovery_only",
    }
    assert json.loads(profiles.read_text()) == rows


def test_report_writes_json_markdown_pdf_and_gates(tmp_path, capsys) -> None:
    pytest.importorskip("matplotlib")
    store = plan_run(_config(tmp_path), tmp_path / "runs")
    output = tmp_path / "report.json"
    markdown = tmp_path / "report.md"
    pdf = tmp_path / "report.pdf"
    gates = tmp_path / "gates.json"
    assert main(["benchmark", "report", str(store.directory), "--output", str(output),
                 "--markdown", str(markdown), "--pdf", str(pdf),
                 "--gates-output", str(gates)]) == 0
    summary = json.loads(capsys.readouterr().out)
    assert summary["report"] == str(output)
    assert json.loads(output.read_text())["status"] == summary["status"]
    assert json.loads(gates.read_text())["source_manifest_hash"] == store.manifest_hash
    assert all(path.stat().st_size for path in (output, markdown, pdf, gates))


def test_report_without_output_paths_prints_the_full_report(tmp_path, capsys) -> None:
    store = plan_run(_config(tmp_path), tmp_path / "runs")
    assert main(["benchmark", "report", str(store.directory)]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["status"] and report["manifest_hash"] == store.manifest_hash
