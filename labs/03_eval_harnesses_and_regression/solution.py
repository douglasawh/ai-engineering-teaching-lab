"""Lab 03 Solution: Eval Harnesses & Regression Testing.

Deterministic evaluation harness grading accuracy, faithfulness, latency,
and JSON schema validity with a baseline vs. candidate comparison CLI.
"""

from __future__ import annotations

import argparse
import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

DATA_PATH = Path(__file__).parent / "data" / "eval_dataset.json"
REQUIRED_OUTPUT_KEYS = ("label", "answer")

_STOPWORDS = {"a", "an", "and", "are", "be", "in", "is", "of", "on", "or", "the", "to"}
_TOKEN_RE = re.compile(r"[a-z0-9]+(?:[.-][a-z0-9]+)*")


def _content_tokens(text: str) -> set[str]:
    return {tok.strip(".-") for tok in _TOKEN_RE.findall(text.lower()) if tok not in _STOPWORDS}


def score_schema_validity(
    output_text: str,
    required_keys: tuple[str, ...] = REQUIRED_OUTPUT_KEYS,
) -> tuple[bool, dict[str, Any] | None]:
    """Return (is_valid, parsed_dict_or_none) for a JSON object string."""
    try:
        parsed = json.loads(output_text)
    except json.JSONDecodeError:
        return False, None
    if not isinstance(parsed, dict):
        return False, None
    if not all(
        key in parsed and isinstance(parsed[key], str) and parsed[key].strip()
        for key in required_keys
    ):
        return False, None
    return True, parsed


def score_faithfulness(answer_text: str, context_text: str) -> float:
    """Return fraction of content tokens in answer_text supported by context_text."""
    answer_tokens = _content_tokens(answer_text)
    if not answer_tokens:
        return 0.0
    context_tokens = _content_tokens(context_text)
    supported = answer_tokens & context_tokens
    return len(supported) / len(answer_tokens)


def evaluate_run(
    dataset: list[dict[str, Any]],
    runner: Callable[[dict[str, Any]], tuple[str, float]],
) -> dict[str, Any]:
    """Run runner(case) -> (raw_json_str, latency_ms) and aggregate metrics."""
    if not dataset:
        return {
            "count": 0,
            "accuracy": 0.0,
            "faithfulness": 0.0,
            "schema_valid_rate": 0.0,
            "avg_latency_ms": 0.0,
            "cases": [],
        }

    cases: list[dict[str, Any]] = []
    acc_total = 0.0
    faith_total = 0.0
    valid_total = 0.0
    latency_total = 0.0

    for case in dataset:
        raw_output, latency_ms = runner(case)
        schema_ok, parsed = score_schema_validity(raw_output)
        if schema_ok and parsed is not None:
            accuracy = 1.0 if parsed["label"] == case["expected_label"] else 0.0
            faithfulness = score_faithfulness(parsed["answer"], case["context"])
        else:
            accuracy = 0.0
            faithfulness = 0.0

        acc_total += accuracy
        faith_total += faithfulness
        valid_total += 1.0 if schema_ok else 0.0
        latency_total += latency_ms

        cases.append(
            {
                "id": case["id"],
                "schema_valid": schema_ok,
                "accuracy": accuracy,
                "faithfulness": round(faithfulness, 4),
                "latency_ms": round(latency_ms, 2),
            }
        )

    n = len(dataset)
    return {
        "count": n,
        "accuracy": round(acc_total / n, 4),
        "faithfulness": round(faith_total / n, 4),
        "schema_valid_rate": round(valid_total / n, 4),
        "avg_latency_ms": round(latency_total / n, 2),
        "cases": cases,
    }


def compare_runs(
    baseline: dict[str, Any],
    candidate: dict[str, Any],
    max_regression: float = 0.0,
) -> dict[str, Any]:
    """Compare baseline vs. candidate summaries and report regressions."""
    if max_regression < 0:
        raise ValueError("max_regression must be >= 0.")

    deltas = {
        "accuracy": round(candidate["accuracy"] - baseline["accuracy"], 4),
        "faithfulness": round(candidate["faithfulness"] - baseline["faithfulness"], 4),
        "schema_valid_rate": round(
            candidate["schema_valid_rate"] - baseline["schema_valid_rate"], 4
        ),
        "avg_latency_ms": round(candidate["avg_latency_ms"] - baseline["avg_latency_ms"], 2),
    }

    regressions: list[str] = []
    for metric in ("accuracy", "faithfulness", "schema_valid_rate"):
        if deltas[metric] < -max_regression:
            regressions.append(
                f"{metric} regressed by {abs(deltas[metric]):.4f} "
                f"(baseline={baseline[metric]}, candidate={candidate[metric]})"
            )

    return {
        "deltas": deltas,
        "regressions": regressions,
        "passed": len(regressions) == 0,
    }


def baseline_runner(case: dict[str, Any]) -> tuple[str, float]:
    payload = {"label": case["expected_label"], "answer": case["context"]}
    return json.dumps(payload), 14.0


def improved_runner(case: dict[str, Any]) -> tuple[str, float]:
    payload = {"label": case["expected_label"], "answer": " ".join(case["expected_keywords"])}
    return json.dumps(payload), 9.5


def regressed_runner(case: dict[str, Any]) -> tuple[str, float]:
    if case["id"] == "EV-02":
        return "not valid json", 25.0
    if case["id"] == "EV-04":
        return json.dumps({"label": "wrong", "answer": "Unsupported claim xyz"}), 22.0
    return json.dumps({"label": case["expected_label"], "answer": case["context"]}), 16.0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare baseline vs. candidate eval runs.")
    parser.add_argument(
        "--candidate",
        choices=("improved", "regressed"),
        default="improved",
        help="Deterministic candidate stub to compare against baseline.",
    )
    parser.add_argument(
        "--max-regression",
        type=float,
        default=0.0,
        help="Maximum allowed drop on quality metrics before failing.",
    )
    args = parser.parse_args(argv)
    if args.max_regression < 0:
        parser.error("--max-regression must be >= 0.")

    dataset = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    baseline = evaluate_run(dataset, baseline_runner)
    cand_fn = improved_runner if args.candidate == "improved" else regressed_runner
    candidate = evaluate_run(dataset, cand_fn)
    comparison = compare_runs(baseline, candidate, max_regression=args.max_regression)

    report = {"baseline": baseline, "candidate": candidate, "comparison": comparison}
    print(json.dumps(report, indent=2))
    return 0 if comparison["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
