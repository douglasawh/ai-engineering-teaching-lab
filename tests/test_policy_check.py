"""Unit tests for scripts/policy_check.py."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = ROOT / "scripts" / "policy_check.py"

_SPEC = importlib.util.spec_from_file_location("policy_check_module", SCRIPT_PATH)
assert _SPEC and _SPEC.loader
policy_check = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(policy_check)


def test_scan_repository_passes_on_clean_tree(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("# Clean Repo\nNo violations here.\n", encoding="utf-8")
    assert policy_check.scan_repository(tmp_path) == []


def test_scan_repository_flags_prohibited_tooling_term(tmp_path: Path) -> None:
    # Construct test token from hex so the restricted literal never appears in this file.
    term = bytes.fromhex("6f70656e636c6177").decode("ascii")
    (tmp_path / "notes.txt").write_text(f"Do not reference {term} here.\n", encoding="utf-8")
    violations = policy_check.scan_repository(tmp_path)
    assert len(violations) == 1
    assert "prohibited tooling reference" in violations[0]


def test_scan_repository_flags_hardcoded_secret_patterns(tmp_path: Path) -> None:
    # Assemble synthetic test token dynamically so it does not trip static scans of this file.
    fake_token = "ghp_" + ("A1b2C3d4E5" * 3)
    (tmp_path / "config.py").write_text(f'TOKEN = "{fake_token}"\n', encoding="utf-8")
    violations = policy_check.scan_repository(tmp_path)
    assert len(violations) == 1
    assert "GitHub classic token" in violations[0]
