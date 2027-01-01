"""Unit tests for Lab 01: Prompt Engineering & Structured Outputs."""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path

import pytest

LAB_DIR = Path(__file__).parent
TARGET = os.getenv("LAB_TARGET", "solution")
MODULE_PATH = LAB_DIR / f"{TARGET}.py"

_SPEC = importlib.util.spec_from_file_location("lab01_module", MODULE_PATH)
assert _SPEC and _SPEC.loader
lab = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(lab)


def test_build_classification_prompt_delimiters_and_roles() -> None:
    messages = lab.build_classification_prompt("Build broke on main.")
    assert len(messages) == 2
    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"
    assert "<ticket>" in messages[1]["content"]
    assert "Build broke on main." in messages[1]["content"]


def test_extract_json_object_handles_fences_and_prose() -> None:
    raw = (
        "Here is the classification:\n"
        "```json\n"
        '{"category": "bug", "severity": "high", "summary": "Crash", "needs_escalation": true}\n'
        "```\nLet me know if you need more detail."
    )
    parsed = lab.extract_json_object(raw)
    assert parsed["category"] == "bug"
    assert parsed["needs_escalation"] is True


def test_extract_json_object_rejects_invalid_text() -> None:
    with pytest.raises(ValueError):
        lab.extract_json_object("No JSON object here at all.")


def test_validate_ticket_output_catches_errors() -> None:
    bad_payload = {
        "category": "unknown",
        "severity": "urgent",
        "summary": "",
        "needs_escalation": "yes",
    }
    errors = lab.validate_ticket_output(bad_payload)
    assert len(errors) == 4


def test_classify_with_repair_recovers_on_second_attempt() -> None:
    responses = iter(
        [
            json.dumps(
                {
                    "category": "invalid_cat",
                    "severity": "high",
                    "summary": "Bad",
                    "needs_escalation": True,
                }
            ),
            json.dumps(
                {
                    "category": "billing",
                    "severity": "high",
                    "summary": "Double billed",
                    "needs_escalation": True,
                }
            ),
        ]
    )
    seen_calls: list[list[dict[str, str]]] = []

    def flaky_provider(messages: list[dict[str, str]]) -> str:
        seen_calls.append(messages)
        return next(responses)

    result = lab.classify_with_repair("Double billed invoice", flaky_provider, max_attempts=2)
    assert result["category"] == "billing"
    assert len(seen_calls) == 2
    assert "invalid_cat" in seen_calls[1][-1]["content"]


def test_classify_with_repair_exhausts_attempts() -> None:
    def always_bad(_: list[dict[str, str]]) -> str:
        return "not json"

    with pytest.raises(ValueError, match="Failed after 2 attempts"):
        lab.classify_with_repair("Broken", always_bad, max_attempts=2)


def test_extract_json_object_skips_non_json_braces_in_prose() -> None:
    raw = (
        "Note {draft} before output: "
        '{"category": "bug", "severity": "low", "summary": "Minor glitch", '
        '"needs_escalation": false}'
    )
    parsed = lab.extract_json_object(raw)
    assert parsed["category"] == "bug"
    assert parsed["needs_escalation"] is False


def test_validate_ticket_output_rejects_overlong_summary() -> None:
    payload = {
        "category": "bug",
        "severity": "low",
        "summary": "x" * 141,
        "needs_escalation": False,
    }
    errors = lab.validate_ticket_output(payload)
    assert any("140" in err for err in errors)


def test_dataset_matches_mock_provider() -> None:
    tickets = json.loads((LAB_DIR / "data" / "support_tickets.json").read_text(encoding="utf-8"))
    for ticket in tickets:
        result = lab.classify_with_repair(ticket["text"], lab.mock_ticket_provider)
        assert result["category"] == ticket["expected_category"]
        assert result["severity"] == ticket["expected_severity"]
        assert result["needs_escalation"] is ticket["expected_needs_escalation"]
