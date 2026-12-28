"""Tests for running analysis plan 2."""
import hashlib
from pathlib import Path

import pytest

from study.confirm_run import practice_codes, require_plan_2
from study.run import LockedTestSet


def test_nothing_runs_until_the_plan_is_locked(tmp_path: Path) -> None:
    plan = tmp_path / "analysis-plan-v2.md"
    plan.write_text("plan")
    with pytest.raises(LockedTestSet):
        require_plan_2(tmp_path)
    seal = tmp_path / "analysis-plan-v2.sha256"
    seal.write_text(hashlib.sha256(b"plan").hexdigest() + "  analysis-plan-v2.md\n")
    require_plan_2(tmp_path)
    plan.write_text("changed")
    with pytest.raises(LockedTestSet):
        require_plan_2(tmp_path)


def test_practice_codes_are_ten_different_pilot_codes() -> None:
    rows = [{"chart_id": f"c{n}", "code": "I10", "model": m} for n in range(30) for m in "ab"]
    chosen = practice_codes(rows, 10, 42)
    assert len(set(chosen)) == 10
    assert chosen == practice_codes(rows, 10, 42)
