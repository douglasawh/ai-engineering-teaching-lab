"""Lab 02 Starter: RAG & Grounding (Pure-Python BM25).

Implement the TODO functions and methods so `LAB_TARGET=starter pytest` passes.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DATA_PATH = Path(__file__).parent / "data" / "engineering_handbook.json"

STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "to",
    "with",
}


def tokenize(text: str) -> list[str]:
    """Lowercase text, split into alphanumeric tokens, and strip stopwords."""
    raise NotImplementedError("TODO: tokenize text and remove stopwords.")


class BM25Index:
    """Minimal Okapi BM25 retriever using only Python stdlib."""

    def __init__(self, documents: list[dict[str, str]], k1: float = 1.5, b: float = 0.75) -> None:
        self.documents = documents
        self.k1 = k1
        self.b = b
        self._doc_tokens: list[list[str]] = []
        self._doc_freqs: dict[str, int] = {}
        self._avg_len = 0.0

    def search(self, query: str, top_k: int = 3) -> list[tuple[dict[str, str], float]]:
        """Return up to top_k (document, score) pairs sorted by descending BM25 score."""
        raise NotImplementedError("TODO: compute BM25 scores and return top_k matches.")


def build_grounded_prompt(query: str, retrieved: list[dict[str, str]]) -> str:
    """Render a grounded prompt containing numbered [doc_id] context snippets."""
    raise NotImplementedError("TODO: format context snippets with [doc_id] tags.")


def verify_citations(answer: str, allowed_doc_ids: set[str]) -> dict[str, Any]:
    """Extract bracketed citation IDs and check that all belong to allowed_doc_ids."""
    raise NotImplementedError("TODO: parse [ID] citations and flag unknown IDs.")


def main() -> None:
    docs = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    index = BM25Index(docs)
    query = "How should we handle API keys and secrets?"
    hits = index.search(query, top_k=2)
    for doc, score in hits:
        print(f"[{doc['id']}] score={score:.3f} title={doc['title']}")


if __name__ == "__main__":
    main()
