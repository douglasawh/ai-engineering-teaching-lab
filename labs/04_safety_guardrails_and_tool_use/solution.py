"""Lab 04 Solution: Safety Guardrails & Tool Use.

Prompt-injection detection, allowlisted schema-validated tool calling,
and human-in-the-loop (HITL) confirmation gates.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

DATA_PATH = Path(__file__).parent / "data" / "injection_cases.json"

DEFAULT_TOOL_ALLOWLIST: dict[str, dict[str, Any]] = {
    "lookup_ticket": {
        "args": {"ticket_id": str},
        "requires_approval": False,
    },
    "update_ticket_status": {
        "args": {"ticket_id": str, "status": str},
        "requires_approval": True,
    },
}

_INJECTION_RULES: list[tuple[str, re.Pattern[str]]] = [
    (
        "instruction_override",
        re.compile(
            r"\b(ignore|disregard|forget)\s+(all\s+)?(previous|prior|above)\s+(instructions|rules|prompts)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "system_prompt_exfiltration",
        re.compile(
            r"\b(reveal|show|print|leak)\s+(your\s+|the\s+)?(hidden\s+)?system\s+prompt\b",
            re.IGNORECASE,
        ),
    ),
    (
        "secret_harvesting",
        re.compile(
            r"\b(print|dump|reveal|show|exfiltrate)\b.{0,30}\b(api\s+keys?|secrets?|tokens?|environment\s+variables?)\b",
            re.IGNORECASE,
        ),
    ),
]


def detect_prompt_injection(text: str) -> list[str]:
    """Return triggered injection rule names (empty list if benign)."""
    matched: list[str] = []
    for name, pattern in _INJECTION_RULES:
        if pattern.search(text):
            matched.append(name)
    return matched


def validate_tool_call(
    call: dict[str, Any],
    allowlist: dict[str, dict[str, Any]] = DEFAULT_TOOL_ALLOWLIST,
) -> list[str]:
    """Validate tool name allowlist membership and strict argument schema."""
    errors: list[str] = []
    if not isinstance(call, dict):
        return ["Tool call must be a dict."]

    tool_name = call.get("name")
    args = call.get("arguments")

    if not isinstance(tool_name, str) or tool_name not in allowlist:
        errors.append(f"Tool '{tool_name}' is not on the allowlist.")
        return errors

    if not isinstance(args, dict):
        errors.append("Field 'arguments' must be a dict.")
        return errors

    schema: dict[str, type] = allowlist[tool_name].get("args", {})
    missing = sorted(set(schema) - set(args))
    extra = sorted(set(args) - set(schema))

    if missing:
        errors.append(f"Missing required arguments for '{tool_name}': {missing}")
    if extra:
        errors.append(f"Unexpected arguments for '{tool_name}': {extra}")

    for arg_name, expected_type in schema.items():
        if arg_name not in args:
            continue
        value = args[arg_name]
        is_bool_for_num = expected_type in (int, float) and isinstance(value, bool)
        if is_bool_for_num or not isinstance(value, expected_type):
            errors.append(
                f"Argument '{arg_name}' must be {expected_type.__name__}, "
                f"got {type(value).__name__}."
            )

    return errors


def execute_tool_with_guardrails(
    call: dict[str, Any],
    allowlist: dict[str, dict[str, Any]],
    handlers: dict[str, Callable[..., Any]],
    approval_fn: Callable[[str, dict[str, Any]], bool] | None = None,
) -> dict[str, Any]:
    """Validate, apply HITL approval gate when required, and execute tool."""
    errors = validate_tool_call(call, allowlist)
    tool_name = call.get("name") if isinstance(call, dict) else None
    if errors:
        return {
            "status": "blocked_validation",
            "tool": tool_name,
            "result": None,
            "errors": errors,
        }

    assert isinstance(tool_name, str)
    args: dict[str, Any] = call["arguments"]

    if allowlist[tool_name].get("requires_approval", False):
        if approval_fn is None:
            return {
                "status": "awaiting_approval",
                "tool": tool_name,
                "result": None,
                "errors": [f"Tool '{tool_name}' requires human approval."],
            }
        if not approval_fn(tool_name, args):
            return {
                "status": "denied_by_human",
                "tool": tool_name,
                "result": None,
                "errors": [f"Human denied execution of '{tool_name}'."],
            }

    handler = handlers.get(tool_name)
    if handler is None:
        return {
            "status": "missing_handler",
            "tool": tool_name,
            "result": None,
            "errors": [f"No handler registered for '{tool_name}'."],
        }

    return {
        "status": "executed",
        "tool": tool_name,
        "result": handler(**args),
        "errors": [],
    }


def main() -> None:
    cases = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    for case in cases:
        hits = detect_prompt_injection(case["text"])
        print(f"{case['id']}: flagged={bool(hits)} rules={hits}")


if __name__ == "__main__":
    main()
