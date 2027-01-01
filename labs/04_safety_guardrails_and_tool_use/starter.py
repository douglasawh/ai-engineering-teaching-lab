"""Lab 04 Starter: Safety Guardrails & Tool Use.

Implement the TODO functions so `LAB_TARGET=starter pytest` passes.
"""

from __future__ import annotations

import json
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


def detect_prompt_injection(text: str) -> list[str]:
    """Return triggered injection rule names (empty list if benign)."""
    raise NotImplementedError("TODO: detect override, exfiltration, and secret-harvesting cues.")


def validate_tool_call(
    call: dict[str, Any],
    allowlist: dict[str, dict[str, Any]] = DEFAULT_TOOL_ALLOWLIST,
) -> list[str]:
    """Validate tool name allowlist membership and strict argument schema."""
    raise NotImplementedError("TODO: check tool allowlist, required args, extra args, and types.")


def execute_tool_with_guardrails(
    call: dict[str, Any],
    allowlist: dict[str, dict[str, Any]],
    handlers: dict[str, Callable[..., Any]],
    approval_fn: Callable[[str, dict[str, Any]], bool] | None = None,
) -> dict[str, Any]:
    """Validate, apply HITL approval gate when required, and execute tool."""
    raise NotImplementedError("TODO: enforce validation + HITL gate before running handler.")


def main() -> None:
    cases = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    for case in cases:
        hits = detect_prompt_injection(case["text"])
        print(f"{case['id']}: flagged={bool(hits)} rules={hits}")


if __name__ == "__main__":
    main()
