"""Unit tests for Lab 03: Eval Harnesses & Regression Testing."""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path

import pytest

LAB_DIR = Path(__file__).parent
TARGET = os.getenv("LAB_TARGET", "solution")
MODULE_PATH = LAB_DIR / f"{TARGET}.py"

_SPEC = importlib.util.spec_from_file_location("lab03_module", MODULE_PATH)
assert _SPEC and _SPEC.loader
lab = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(lab)


def _load_dataset() -> list[dict]:
    return json.loads((LAB_DIR / "data" / "eval_dataset.json").read_text(encoding="utf-8"))


def test_score_schema_validity_accepts_valid_and_rejects_bad() -> None:
    ok, parsed = lab.score_schema_validity('{"label": "a", "answer": "b"}')
    assert ok is True
    assert parsed == {"label": "a", "answer": "b"}

    ok_bad, parsed_bad = lab.score_schema_validity('{"label": "a"}')
    assert ok_bad is False
    assert parsed_bad is None

    ok_raw, _ = lab.score_schema_validity("not json")
    assert ok_raw is False

    ok_blank, parsed_blank = lab.score_schema_validity('{"label": "a", "answer": "   "}')
    assert ok_blank is False
    assert parsed_blank is None


def test_score_faithfulness_measures_overlap() -> None:
    context = "Must bind strictly to 127.0.0.1 loopback"
    high = lab.score_faithfulness("Bind to loopback 127.0.0.1", context)
    low = lab.score_faithfulness("Deploy to mars cluster", context)
    assert high == 1.0
    assert low < 0.25


def test_evaluate_run_and_compare_detect_improvement() -> None:
    dataset = _load_dataset()
    baseline = lab.evaluate_run(dataset, lab.baseline_runner)
    assert baseline["accuracy"] == 1.0
    assert baseline["schema_valid_rate"] == 1.0

    if hasattr(lab, "improved_runner"):
        candidate = lab.evaluate_run(dataset, lab.improved_runner)
        diff = lab.compare_runs(baseline, candidate)
        assert diff["passed"] is True
        assert diff["deltas"]["avg_latency_ms"] < 0


def test_compare_runs_flags_regression() -> None:
    baseline = {
        "accuracy": 1.0,
        "faithfulness": 1.0,
        "schema_valid_rate": 1.0,
        "avg_latency_ms": 10.0,
    }
    candidate = {
        "accuracy": 0.75,
        "faithfulness": 0.80,
        "schema_valid_rate": 0.75,
        "avg_latency_ms": 15.0,
    }
    diff = lab.compare_runs(baseline, candidate, max_regression=0.0)
    assert diff["passed"] is False
    assert len(diff["regressions"]) == 3


def test_compare_runs_rejects_negative_max_regression() -> None:
    summary = {
        "accuracy": 1.0,
        "faithfulness": 1.0,
        "schema_valid_rate": 1.0,
        "avg_latency_ms": 5.0,
    }
    with pytest.raises(ValueError, match=">= 0"):
        lab.compare_runs(summary, summary, max_regression=-0.1)


def test_cli_exit_codes() -> None:
    if hasattr(lab, "main"):
        assert lab.main(["--candidate", "improved"]) == 0
        assert lab.main(["--candidate", "regressed"]) == 1
