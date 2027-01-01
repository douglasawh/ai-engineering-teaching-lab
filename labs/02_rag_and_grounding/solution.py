"""Lab 02 Solution: RAG & Grounding (Pure-Python BM25).

Complete instructor reference implementation using only the Python standard library.
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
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

_TOKEN_RE = re.compile(r"[a-z0-9]+")
_CITATION_RE = re.compile(r"\[([A-Z]{2,6}-\d{2,4})\]")


def tokenize(text: str) -> list[str]:
    """Lowercase text, split into alphanumeric tokens, and strip stopwords."""
    return [tok for tok in _TOKEN_RE.findall(text.lower()) if tok not in STOPWORDS]


class BM25Index:
    """Minimal Okapi BM25 retriever using only Python stdlib."""

    def __init__(self, documents: list[dict[str, str]], k1: float = 1.5, b: float = 0.75) -> None:
        self.documents = documents
        self.k1 = k1
        self.b = b
        self._doc_tokens: list[list[str]] = []
        self._term_counts: list[Counter[str]] = []
        self._doc_freqs: Counter[str] = Counter()

        for doc in documents:
            combined = f"{doc.get('title', '')} {doc.get('text', '')}"
            tokens = tokenize(combined)
            self._doc_tokens.append(tokens)
            counts = Counter(tokens)
            self._term_counts.append(counts)
            for term in counts:
                self._doc_freqs[term] += 1

        total_len = sum(len(t) for t in self._doc_tokens)
        self._avg_len = (total_len / len(documents)) if documents else 0.0

    def _idf(self, term: str) -> float:
        n_docs = len(self.documents)
        df = self._doc_freqs.get(term, 0)
        if n_docs == 0 or df == 0:
            return 0.0
        return math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))

    def search(self, query: str, top_k: int = 3) -> list[tuple[dict[str, str], float]]:
        """Return up to top_k (document, score) pairs sorted by descending BM25 score."""
        if top_k <= 0 or not self.documents:
            return []

        query_tokens = tokenize(query)
        if not query_tokens:
            return []

        scored: list[tuple[dict[str, str], float]] = []
        for doc, tokens, counts in zip(
            self.documents, self._doc_tokens, self._term_counts, strict=True
        ):
            doc_len = len(tokens)
            score = 0.0
            for term in query_tokens:
                tf = counts.get(term, 0)
                if tf == 0:
                    continue
                idf = self._idf(term)
                norm = 1.0 - self.b + self.b * (doc_len / self._avg_len) if self._avg_len else 1.0
                denom = tf + self.k1 * norm
                score += idf * (tf * (self.k1 + 1.0)) / denom
            if score > 0.0:
                scored.append((doc, score))

        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:top_k]


def build_grounded_prompt(query: str, retrieved: list[dict[str, str]]) -> str:
    """Render a grounded prompt containing numbered [doc_id] context snippets."""
    lines = [
        "Answer the question using ONLY the sources below.",
        "Cite every factual claim inline using the exact bracketed ID (e.g., [SEC-01]).",
        "If the sources do not contain the answer, respond with: 'Insufficient context.'",
        "",
        "Sources:",
    ]
    for doc in retrieved:
        lines.append(f"[{doc['id']}] {doc['title']}: {doc['text']}")
    lines.extend(["", f"Question: {query}"])
    return "\n".join(lines)


def verify_citations(answer: str, allowed_doc_ids: set[str]) -> dict[str, Any]:
    """Extract bracketed citation IDs and check that all belong to allowed_doc_ids."""
    cited = sorted(set(_CITATION_RE.findall(answer)))
    unknown = [doc_id for doc_id in cited if doc_id not in allowed_doc_ids]
    return {
        "cited_ids": cited,
        "unknown_ids": unknown,
        "has_citations": len(cited) > 0,
        "is_grounded": len(cited) > 0 and len(unknown) == 0,
    }


def main() -> None:
    docs = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    index = BM25Index(docs)
    query = "How should we handle API keys and secrets?"
    hits = index.search(query, top_k=2)
    for doc, score in hits:
        print(f"[{doc['id']}] score={score:.3f} title={doc['title']}")
    print()
    print(build_grounded_prompt(query, [d for d, _ in hits]))


if __name__ == "__main__":
    main()
