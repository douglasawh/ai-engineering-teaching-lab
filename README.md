# AI Engineering Teaching Lab Pack

**Pull requests are welcome!** I’d love to see new exercises, clearer explanations, and fixes that help students run the labs offline. [See how to contribute](#contributing).

A classroom-ready, offline-first curriculum for teaching practical AI engineering at Perforce. Every lab runs 100% locally with Python 3.11+ and the standard library using deterministic mock providers—no GPU, no external API keys, and no cloud spend required for classroom delivery.

## Syllabus Overview

| Lab | Topic | Session Pacing | Core Engineering Skills |
| --- | --- | --- | --- |
| [Lab 01](labs/01_prompt_engineering_and_structured_outputs/README.md) | Prompt Engineering & Structured Outputs | 60–90 min | Prompt templates, deterministic JSON extraction, schema validation, retry/repair |
| [Lab 02](labs/02_rag_and_grounding/README.md) | RAG & Grounding | 75–90 min | Pure-Python BM25 retrieval, citation formatting, grounding & fabrication checks |
| [Lab 03](labs/03_eval_harnesses_and_regression/README.md) | Eval Harnesses & Regression Testing | 75–90 min | Accuracy, faithfulness, latency, schema validity, baseline vs. candidate CLI diff |
| [Lab 04](labs/04_safety_guardrails_and_tool_use/README.md) | Safety Guardrails & Tool Use | 75–90 min | Prompt-injection defense, tool allowlists, schema validation, HITL confirmation gate |

## Prerequisites

- Python **3.11** or newer
- Git and a terminal
- Optional dev tools for verification: `pytest` and `ruff`
- No external API keys or GPUs required for default offline runs

## Quickstart

```bash
git clone https://github.com/douglasawh/ai-engineering-teaching-lab.git
cd ai-engineering-teaching-lab

python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip pytest ruff

# Run full compliance, lint, syntax, and test suite
python3 scripts/policy_check.py
ruff check .
python3 -m compileall -q .
pytest -v
```

Each lab folder contains:
- `README.md` — learning objectives, pacing, instructions, and discussion prompts
- `data/` — curated offline sample datasets
- `starter.py` — student workspace with clear `TODO` stubs and docstrings
- `solution.py` — complete instructor reference implementation
- `test_labXX.py` — unit tests validating both contract and edge cases (defaulting to `solution.py`; instructors/students can point tests at `starter.py` via `LAB_TARGET=starter pytest -v`)

## Instructor Notes

- **Offline-first delivery:** Default classroom runs use deterministic stub providers so 30 students never hit rate limits, network hiccups, or variable grading results.
- **Starter vs. solution workflow:** Have students run `LAB_TARGET=starter pytest labs/01_prompt_engineering_and_structured_outputs -v` during the lab to see failing tests turn green as they implement each TODO. Keep `solution.py` for debriefs and live walkthroughs.
- **Suggested 4-session pacing (or 2 half-day workshops):**
  1. **Session 1 (Lab 01):** 15 min framing -> 35 min hands-on coding -> 15 min debrief on schema repair and prompt drift.
  2. **Session 2 (Lab 02):** 15 min retrieval intuition (BM25) -> 45 min hands-on coding -> 20 min debrief on citation verification and ungrounded answers.
  3. **Session 3 (Lab 03):** 15 min eval metrics & regression culture -> 45 min harness & CLI exercise -> 20 min debrief on setting release gates.
  4. **Session 4 (Lab 04):** 15 min threat modeling -> 45 min injection defenses & HITL gates -> 20 min debrief on defense-in-depth.

## Optional Live Provider Configuration

All labs work offline out of the box. When demonstrating live model behavior after students finish the offline core, configure an OpenAI-compatible loopback or enterprise-approved endpoint via environment variables—never hardcode keys in source files:

```bash
export LAB_LLM_BASE_URL="http://127.0.0.1:8080/v1"
export LAB_LLM_API_KEY="local-dev-placeholder"
export LAB_LLM_MODEL="your-approved-model"
```

### Reference Pattern: `duckai-harness` (Optional)

This repository has **zero dependency** on `duckai-harness`, but uses the same loopback OpenAI-compatible interface pattern (`http://127.0.0.1:<port>/v1`). Instructors who want a compliant, single-flight loopback wrapper for classroom demos can optionally pair these labs with [`douglasawh/duckai-harnass`](https://github.com/douglasawh/duckai-harnass) (or any local OpenAI-compatible runtime such as vLLM or Ollama) without modifying lab code.

## Compliance & Policy

- **MIT Licensed** (`LICENSE`, Copyright 2026 Douglas Whitfield).
- **Automated policy gate:** `scripts/policy_check.py` runs in CI on every push and pull request to `main`, enforcing zero prohibited tooling references (via hex-encoded matching) and zero hardcoded API keys or secrets.
- **No hardcoded credentials:** Never commit `.env` files, tokens, or private keys.

## Contributing

Run the same checks CI runs before opening a pull request:

```bash
python3 scripts/policy_check.py && ruff check . && python3 -m compileall -q . && pytest -v
```
