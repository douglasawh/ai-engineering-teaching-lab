"""Lab 03 Starter: Eval Harnesses & Regression Testing.

Implement the TODO functions so `LAB_TARGET=starter pytest` passes.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

DATA_PATH = Path(__file__).parent / "data" / "eval_dataset.json"
REQUIRED_OUTPUT_KEYS = ("label", "answer")


def score_schema_validity(
    output_text: str,
    required_keys: tuple[str, ...] = REQUIRED_OUTPUT_KEYS,
) -> tuple[bool, dict[str, Any] | None]:
    """Return (is_valid, parsed_dict_or_none) for a JSON object string."""
    raise NotImplementedError("TODO: parse JSON and verify required_keys are present.")


def score_faithfulness(answer_text: str, context_text: str) -> float:
    """Return fraction of content tokens in answer_text supported by context_text."""
    raise NotImplementedError("TODO: compute deterministic token-overlap faithfulness.")


def evaluate_run(
    dataset: list[dict[str, Any]],
    runner: Callable[[dict[str, Any]], tuple[str, float]],
) -> dict[str, Any]:
    """Run runner(case) -> (raw_json_str, latency_ms) and aggregate metrics."""
    raise NotImplementedError("TODO: score accuracy, faithfulness, latency, and schema validity.")


def compare_runs(
    baseline: dict[str, Any],
    candidate: dict[str, Any],
    max_regression: float = 0.0,
) -> dict[str, Any]:
    """Compare baseline vs. candidate summaries and report regressions."""
    raise NotImplementedError("TODO: compute deltas and enforce max_regression gate.")


def baseline_runner(case: dict[str, Any]) -> tuple[str, float]:
    payload = {"label": case["expected_label"], "answer": case["context"]}
    return json.dumps(payload), 12.0


def main() -> None:
    dataset = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    print(evaluate_run(dataset, baseline_runner))


if __name__ == "__main__":
    main()
