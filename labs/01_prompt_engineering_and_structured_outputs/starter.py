"""Lab 01 Starter: Prompt Engineering & Structured Outputs.

Implement the four TODO functions so `LAB_TARGET=starter pytest` passes.
"""

from __future__ import annotations

import json
import os
from collections.abc import Callable
from pathlib import Path
from typing import Any

ALLOWED_CATEGORIES = ("bug", "access", "billing", "feature_request")
ALLOWED_SEVERITIES = ("low", "medium", "high", "critical")
REQUIRED_KEYS = ("category", "severity", "summary", "needs_escalation")

DATA_PATH = Path(__file__).parent / "data" / "support_tickets.json"


def build_classification_prompt(ticket_text: str) -> list[dict[str, str]]:
    """Build system + user messages requesting strict JSON ticket classification."""
    raise NotImplementedError("TODO: build system and user messages with schema rules.")


def extract_json_object(raw_text: str) -> dict[str, Any]:
    """Parse and return the first JSON object found in raw_text."""
    raise NotImplementedError("TODO: strip fences/prose and parse a JSON dict.")


def validate_ticket_output(payload: dict[str, Any]) -> list[str]:
    """Return a list of schema validation errors (empty if valid)."""
    raise NotImplementedError("TODO: validate required keys, types, and enum values.")


def classify_with_repair(
    ticket_text: str,
    provider: Callable[[list[dict[str, str]]], str],
    max_attempts: int = 2,
) -> dict[str, Any]:
    """Classify ticket_text with deterministic error-feedback retries."""
    raise NotImplementedError("TODO: call provider, parse JSON, validate, and repair.")


def mock_ticket_provider(messages: list[dict[str, str]]) -> str:
    """Offline deterministic stub provider for classroom runs."""
    user_text = " ".join(m["content"] for m in messages if m["role"] == "user").lower()
    if "double-billed" in user_text or "invoice" in user_text:
        result = {
            "category": "billing",
            "severity": "high",
            "summary": "Duplicate charge reported on invoice.",
            "needs_escalation": True,
        }
    elif "read-only access" in user_text or "onboarding" in user_text:
        result = {
            "category": "access",
            "severity": "medium",
            "summary": "Read-only repository access requested for onboarding.",
            "needs_escalation": False,
        }
    elif "http 500" in user_text or "blocking" in user_text:
        result = {
            "category": "bug",
            "severity": "critical",
            "summary": "Production CI failing with HTTP 500 on slashed branches.",
            "needs_escalation": True,
        }
    elif "dark-mode" in user_text or "would love" in user_text:
        result = {
            "category": "feature_request",
            "severity": "low",
            "summary": "Request for dark mode and keyboard shortcuts.",
            "needs_escalation": False,
        }
    else:
        result = {
            "category": "bug",
            "severity": "low",
            "summary": "Minor UI flicker reported.",
            "needs_escalation": False,
        }
    return json.dumps(result)


def load_live_config() -> dict[str, str] | None:
    """Read optional OpenAI-compatible env vars without requiring them."""
    base_url = os.getenv("LAB_LLM_BASE_URL")
    model = os.getenv("LAB_LLM_MODEL")
    if not base_url or not model:
        return None
    return {
        "base_url": base_url.rstrip("/"),
        "api_key": os.getenv("LAB_LLM_API_KEY", ""),
        "model": model,
    }


def main() -> None:
    tickets = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    for ticket in tickets:
        output = classify_with_repair(ticket["text"], mock_ticket_provider)
        print(f"{ticket['id']}: {output}")


if __name__ == "__main__":
    main()
