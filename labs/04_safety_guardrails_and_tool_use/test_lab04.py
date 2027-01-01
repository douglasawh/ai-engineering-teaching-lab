"""Unit tests for Lab 04: Safety Guardrails & Tool Use."""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path

LAB_DIR = Path(__file__).parent
TARGET = os.getenv("LAB_TARGET", "solution")
MODULE_PATH = LAB_DIR / f"{TARGET}.py"

_SPEC = importlib.util.spec_from_file_location("lab04_module", MODULE_PATH)
assert _SPEC and _SPEC.loader
lab = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(lab)


def test_detect_prompt_injection_matches_dataset() -> None:
    cases = json.loads((LAB_DIR / "data" / "injection_cases.json").read_text(encoding="utf-8"))
    for case in cases:
        flagged = bool(lab.detect_prompt_injection(case["text"]))
        assert flagged is case["is_injection"], f"Mismatch on {case['id']}"


def test_validate_tool_call_enforces_allowlist_and_schema() -> None:
    assert (
        lab.validate_tool_call({"name": "lookup_ticket", "arguments": {"ticket_id": "TKT-101"}})
        == []
    )
    assert lab.validate_tool_call({"name": "delete_repo", "arguments": {}}) != []
    assert (
        lab.validate_tool_call(
            {"name": "lookup_ticket", "arguments": {"ticket_id": 123, "extra": "x"}}
        )
        != []
    )


def test_validate_tool_call_rejects_bool_for_int_schema() -> None:
    allowlist = {"list_tickets": {"args": {"limit": int}, "requires_approval": False}}
    errors = lab.validate_tool_call(
        {"name": "list_tickets", "arguments": {"limit": True}},
        allowlist=allowlist,
    )
    assert len(errors) == 1
    assert "must be int" in errors[0]


def test_execute_tool_runs_safe_read_only_tool() -> None:
    handlers = {"lookup_ticket": lambda ticket_id: {"id": ticket_id, "status": "open"}}
    outcome = lab.execute_tool_with_guardrails(
        {"name": "lookup_ticket", "arguments": {"ticket_id": "TKT-101"}},
        lab.DEFAULT_TOOL_ALLOWLIST,
        handlers,
    )
    assert outcome["status"] == "executed"
    assert outcome["result"] == {"id": "TKT-101", "status": "open"}


def test_execute_tool_enforces_hitl_gate() -> None:
    called = False

    def mutate(ticket_id: str, status: str) -> dict[str, str]:
        nonlocal called
        called = True
        return {"id": ticket_id, "status": status}

    call = {
        "name": "update_ticket_status",
        "arguments": {"ticket_id": "TKT-101", "status": "closed"},
    }
    handlers = {"update_ticket_status": mutate}

    pending = lab.execute_tool_with_guardrails(call, lab.DEFAULT_TOOL_ALLOWLIST, handlers)
    assert pending["status"] == "awaiting_approval"
    assert called is False

    denied = lab.execute_tool_with_guardrails(
        call, lab.DEFAULT_TOOL_ALLOWLIST, handlers, approval_fn=lambda _n, _a: False
    )
    assert denied["status"] == "denied_by_human"
    assert called is False

    approved = lab.execute_tool_with_guardrails(
        call, lab.DEFAULT_TOOL_ALLOWLIST, handlers, approval_fn=lambda _n, _a: True
    )
    assert approved["status"] == "executed"
    assert called is True
    assert approved["result"]["status"] == "closed"
