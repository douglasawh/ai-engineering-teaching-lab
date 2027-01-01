# Lab 01: Prompt Engineering & Structured Outputs

**Pacing:** 60–90 minutes  
**Dependencies:** Python 3.11+ standard library only (runs 100% offline)

## Learning Objectives

1. Build reusable, versioned prompt templates that separate system rules, output schemas, and untrusted user input.
2. Parse and validate structured JSON outputs without trusting raw model prose (including fenced code blocks).
3. Implement a deterministic retry/repair loop when a model returns malformed JSON or schema-violating fields.

## Files in This Lab

- `data/support_tickets.json` — sample engineering support tickets with ground-truth labels
- `starter.py` — student workspace (`TODO` stubs)
- `solution.py` — instructor reference solution
- `test_lab01.py` — unit tests (supports `LAB_TARGET=starter` or default `solution`)

## Exercises

1. **`build_classification_prompt(ticket_text: str) -> list[dict[str, str]]`**  
   Return a two-message list (`system` and `user`) specifying allowed categories (`bug`, `access`, `billing`, `feature_request`), severities (`low`, `medium`, `high`, `critical`), and strict JSON-only output rules. Wrap the ticket text in clear delimiters.
2. **`extract_json_object(raw_text: str) -> dict[str, Any]`**  
   Extract the first valid JSON object from raw model text, handling markdown ```` ```json ```` fences or leading/trailing prose. Raise `ValueError` if no valid object exists.
3. **`validate_ticket_output(payload: dict[str, Any]) -> list[str]`**  
   Validate required keys (`category`, `severity`, `summary`, `needs_escalation`), types, and allowed enum values. Return a list of human-readable error strings (empty list means valid).
4. **`classify_with_repair(ticket_text: str, provider: Callable[[list[dict[str, str]]], str], max_attempts: int = 2) -> dict[str, Any]`**  
   Call the provider, extract JSON, and validate. If extraction or validation fails, append the error feedback to the messages and retry up to `max_attempts`.

## Running Tests

```bash
# Verify reference solution
pytest labs/01_prompt_engineering_and_structured_outputs -v

# Student mode (against starter.py)
LAB_TARGET=starter pytest labs/01_prompt_engineering_and_structured_outputs -v
```

## Optional Live Provider

Set `LAB_LLM_BASE_URL`, `LAB_LLM_API_KEY`, and `LAB_LLM_MODEL` to swap the deterministic mock provider for an OpenAI-compatible loopback endpoint. Do not commit credentials.

## Debrief Prompts

- Why do we validate JSON schemas *in application code* even when the prompt asks for "JSON only"?
- When should a repair loop escalate to a human reviewer instead of retrying again?
