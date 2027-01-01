# Lab 04: Safety Guardrails & Tool Use

**Pacing:** 75–90 minutes  
**Dependencies:** Python 3.11+ standard library only (runs 100% offline)

## Learning Objectives

1. Detect and neutralize direct and indirect prompt-injection attempts before they influence tool execution.
2. Build a **schema-validated tool-calling loop** with an explicit **allowlist** of permitted tools.
3. Enforce a **human-in-the-loop (HITL) confirmation gate** for state-changing or sensitive tool actions.

## Files in This Lab

- `data/injection_cases.json` — labeled benign vs. prompt-injection test inputs
- `starter.py` — student workspace (`TODO` stubs)
- `solution.py` — instructor reference solution
- `test_lab04.py` — unit tests (supports `LAB_TARGET=starter` or default `solution`)

## Exercises

1. **`detect_prompt_injection(text: str) -> list[str]`**  
   Inspect untrusted text for override attempts, system-prompt exfiltration, or secret-harvesting instructions. Return matched rule labels (empty list means clean).
2. **`validate_tool_call(call: dict[str, Any], allowlist: dict[str, dict[str, Any]]) -> list[str]`**  
   Verify the requested tool name is on the allowlist, required arguments are present, unexpected arguments are rejected, and argument types match the schema.
3. **`execute_tool_with_guardrails(call, allowlist, handlers, approval_fn=None)`**  
   Combine validation, HITL confirmation (for tools with `requires_approval=True`), and handler execution—returning a structured audit dict (`status`, `tool`, `result`, `errors`).

## Running Tests

```bash
# Verify reference solution
pytest labs/04_safety_guardrails_and_tool_use -v

# Student mode (against starter.py)
LAB_TARGET=starter pytest labs/04_safety_guardrails_and_tool_use -v
```

## Debrief Prompts

- Why is regex-based injection detection useful as a *first layer*, but insufficient on its own?
- Which tool actions in your own organization should require HITL confirmation vs. safe automatic execution?
