"""Unit tests for Lab 02: RAG & Grounding."""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path

LAB_DIR = Path(__file__).parent
TARGET = os.getenv("LAB_TARGET", "solution")
MODULE_PATH = LAB_DIR / f"{TARGET}.py"

_SPEC = importlib.util.spec_from_file_location("lab02_module", MODULE_PATH)
assert _SPEC and _SPEC.loader
lab = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(lab)


def _load_docs() -> list[dict[str, str]]:
    return json.loads((LAB_DIR / "data" / "engineering_handbook.json").read_text(encoding="utf-8"))


def test_tokenize_removes_stopwords_and_punctuation() -> None:
    tokens = lab.tokenize("How do we handle the API keys, and tokens?")
    assert "the" not in tokens
    assert "and" not in tokens
    assert "api" in tokens
    assert "keys" in tokens


def test_bm25_ranks_relevant_document_first() -> None:
    index = lab.BM25Index(_load_docs())
    hits = index.search("hardcode API keys secrets manager", top_k=2)
    assert len(hits) >= 1
    assert hits[0][0]["id"] == "SEC-01"
    assert hits[0][1] > 0


def test_bm25_returns_empty_for_unmatched_query() -> None:
    index = lab.BM25Index(_load_docs())
    assert index.search("bananas pineapple xylophone", top_k=3) == []


def test_build_grounded_prompt_includes_doc_ids() -> None:
    docs = _load_docs()[:2]
    prompt = lab.build_grounded_prompt("What must PRs pass?", docs)
    assert "[CI-01]" in prompt
    assert "[SEC-01]" in prompt
    assert "Insufficient context" in prompt


def test_verify_citations_accepts_valid_citations() -> None:
    result = lab.verify_citations(
        "Load credentials from env vars [SEC-01] and bind demos to loopback [SEC-02].",
        {"SEC-01", "SEC-02"},
    )
    assert result["is_grounded"] is True
    assert result["unknown_ids"] == []
    assert result["cited_ids"] == ["SEC-01", "SEC-02"]


def test_verify_citations_flags_fabricated_citation() -> None:
    result = lab.verify_citations(
        "Everything must be approved twice [SEC-01] and archived [FAKE-99].",
        {"SEC-01"},
    )
    assert result["is_grounded"] is False
    assert result["unknown_ids"] == ["FAKE-99"]


def test_verify_citations_flags_missing_citations() -> None:
    result = lab.verify_citations("Never commit secrets.", {"SEC-01"})
    assert result["has_citations"] is False
    assert result["is_grounded"] is False
