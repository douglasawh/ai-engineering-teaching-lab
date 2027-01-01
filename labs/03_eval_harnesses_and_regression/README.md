# Lab 03: Eval Harnesses & Regression Testing

**Pacing:** 75–90 minutes  
**Dependencies:** Python 3.11+ standard library only (runs 100% offline)

## Learning Objectives

1. Grade AI outputs deterministically across four production dimensions: **accuracy**, **faithfulness**, **latency**, and **JSON schema validity**.
2. Compare a **baseline** system against a **candidate** system using delta metrics and explicit regression thresholds.
3. Run the evaluation harness as a CLI tool that exits non-zero when a candidate introduces a regression (ready for CI gating).

## Files in This Lab

- `data/eval_dataset.json` — labeled golden evaluation dataset with ground-truth context and expected JSON answers
- `starter.py` — student workspace (`TODO` stubs)
- `solution.py` — instructor reference solution + CLI
- `test_lab03.py` — unit tests (supports `LAB_TARGET=starter` or default `solution`)

## Exercises

1. **`score_schema_validity(output_text: str, required_keys: tuple[str, ...]) -> tuple[bool, dict[str, Any] | None]`**  
   Verify `output_text` parses as a JSON object containing all required keys.
2. **`score_faithfulness(answer_text: str, context_text: str) -> float`**  
   Compute deterministic token-overlap faithfulness between content words in `answer_text` and `context_text` (`0.0` to `1.0`).
3. **`evaluate_run(dataset, runner) -> dict[str, Any]`**  
   Execute a runner across every eval case, collecting per-case metrics and aggregate averages (`accuracy`, `faithfulness`, `schema_valid_rate`, `avg_latency_ms`).
4. **`compare_runs(baseline, candidate, max_regression: float = 0.0) -> dict[str, Any]`**  
   Compute metric deltas and return `passed: bool` plus a list of any regressions exceeding `max_regression`.

## Running the CLI & Tests

```bash
# Run baseline vs candidate comparison CLI
python3 labs/03_eval_harnesses_and_regression/solution.py --candidate improved
python3 labs/03_eval_harnesses_and_regression/solution.py --candidate regressed

# Verify reference solution tests
pytest labs/03_eval_harnesses_and_regression -v

# Student mode (against starter.py)
LAB_TARGET=starter pytest labs/03_eval_harnesses_and_regression -v
```

## Debrief Prompts

- Why is a fast, deterministic regression harness often more useful on every PR than a slow LLM-as-a-judge suite?
- How would you choose `max_regression` thresholds for latency versus accuracy?
