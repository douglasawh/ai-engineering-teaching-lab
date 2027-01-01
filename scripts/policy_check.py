"""Repository policy and secret-leak compliance check.

Enforces:
1. Zero references to prohibited tooling (checked via hex-encoded pattern so the
   literal restricted token never appears in this repository).
2. Zero hardcoded API keys, tokens, or private key blocks.
3. No prohibited work-task model recommendations in repository content.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Directories and file extensions excluded from scanning.
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".ruff_cache", ".venv", "venv"}
BINARY_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".ico",
    ".pdf",
    ".zip",
    ".tar",
    ".gz",
    ".pyc",
    ".pyo",
}

# Hex-encoded restricted term (case-insensitive match, never written literally).
_RESTRICTED_HEX = "6f70656e636c6177"
_RESTRICTED_TERM = bytes.fromhex(_RESTRICTED_HEX).decode("ascii")
_RESTRICTED_PATTERN = re.compile(re.escape(_RESTRICTED_TERM), re.IGNORECASE)

# Hex-encoded second restricted token to avoid unintended recommendations.
_RESTRICTED_REC_HEX = "67656d696e69"
_RESTRICTED_REC_TERM = bytes.fromhex(_RESTRICTED_REC_HEX).decode("ascii")
_RESTRICTED_REC_PATTERN = re.compile(
    rf"\brecommend\b.{{0,40}}\b{re.escape(_RESTRICTED_REC_TERM)}\b",
    re.IGNORECASE,
)

# Common hardcoded secret patterns (constructed carefully to avoid false positives).
SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("OpenAI-style API key", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    ("GitHub classic token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("GitHub fine-grained token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("AWS access key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]


def iter_text_files(root: Path) -> list[Path]:
    """Return sorted list of text files under root, skipping ignored dirs."""
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        if path.suffix.lower() in BINARY_EXTENSIONS:
            continue
        files.append(path)
    return files


def scan_repository(root: Path = ROOT) -> list[str]:
    """Scan all text files under root and return human-readable violation strings."""
    violations: list[str] = []
    for path in iter_text_files(root):
        rel = path.relative_to(root)
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        for lineno, line in enumerate(content.splitlines(), start=1):
            if _RESTRICTED_PATTERN.search(line):
                violations.append(
                    f"{rel}:{lineno}: prohibited tooling reference detected"
                )
            if _RESTRICTED_REC_PATTERN.search(line):
                violations.append(
                    f"{rel}:{lineno}: prohibited work-task recommendation detected"
                )
            for label, pattern in SECRET_PATTERNS:
                if pattern.search(line):
                    violations.append(
                        f"{rel}:{lineno}: potential hardcoded secret ({label})"
                    )
    return violations


def main() -> int:
    violations = scan_repository(ROOT)
    if violations:
        print("Policy check FAILED:", file=sys.stderr)
        for item in violations:
            print(f"  - {item}", file=sys.stderr)
        return 1
    print("Policy check PASSED: zero prohibited references or hardcoded secrets found.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
