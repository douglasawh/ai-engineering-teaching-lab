# Lab 02: RAG & Grounding (Pure-Python BM25)

**Pacing:** 75–90 minutes  
**Dependencies:** Python 3.11+ standard library only (zero heavy GPU or vector DB dependencies)

## Learning Objectives

1. Implement lexical tokenization and **BM25** ranking from scratch using only Python's standard library.
2. Assemble grounded context windows with stable source IDs (`[doc_id]`).
3. Verify inline citations programmatically so fabricated or unsupported citations are flagged before answers reach users.

## Files in This Lab

- `data/engineering_handbook.json` — small offline corpus of internal engineering policy docs
- `starter.py` — student workspace (`TODO` stubs)
- `solution.py` — instructor reference solution
- `test_lab02.py` — unit tests (supports `LAB_TARGET=starter` or default `solution`)

## Exercises

1. **`tokenize(text: str) -> list[str]`**  
   Lowercase, extract alphanumeric word tokens, and remove common English stopwords.
2. **`BM25Index.search(query: str, top_k: int = 3) -> list[tuple[dict[str, str], float]]`**  
   Rank documents with standard Okapi BM25 (`k1=1.5`, `b=0.75`) and return top-k positive-scoring `(doc, score)` pairs.
3. **`build_grounded_prompt(query: str, retrieved: list[dict[str, str]]) -> str`**  
   Format retrieved snippets with `[doc_id]` headers and instruct the model to cite only provided IDs and abstain when context is insufficient.
4. **`verify_citations(answer: str, allowed_doc_ids: set[str]) -> dict[str, Any]`**  
   Extract bracketed citation IDs (e.g., `[SEC-01]`), compute `cited_ids`, `unknown_ids`, and `is_grounded`.

## Running Tests

```bash
# Verify reference solution
pytest labs/02_rag_and_grounding -v

# Student mode (against starter.py)
LAB_TARGET=starter pytest labs/02_rag_and_grounding -v
```

## Debrief Prompts

- When does BM25 outperform dense embeddings (e.g., error codes, ticket IDs, exact flags), and when does it fall short?
- Why is checking that `[DOC-ID]` exists only a *minimum* grounding bar? What else would a faithfulness check verify?
