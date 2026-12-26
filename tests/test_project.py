from pathlib import Path

import pytest

import generate_sync
from arcticlink import Scope
from arcticlink._operations import ALL_OPERATIONS

COVERAGE = Path(__file__).parent.parent / "docs" / "coverage.md"


def test_coverage_matrix_is_complete() -> None:
    lines = COVERAGE.read_text(encoding="utf-8").splitlines()
    rows = [line for line in lines if line.startswith("| `GET ")]
    assert len(rows) == len(ALL_OPERATIONS) == 25
    for operation in ALL_OPERATIONS:
        (row,) = [line for line in rows if f"`GET {operation.path}`" in line]
        if operation.scope:
            assert f"`{operation.scope}`" in row


def test_every_scope_is_used() -> None:
    assert {operation.scope for operation in ALL_OPERATIONS} - {None} == set(Scope)


def test_sync_code_is_up_to_date(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("sys.argv", ["generate_sync.py", "--check"])
    assert generate_sync.main() == 0
