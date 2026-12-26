"""Test charts stay locked until the analysis plan is approved."""
import hashlib

import pytest

from study.run import LockedTestSet, require_unlocked


def test_test_set_is_locked_without_an_approved_plan(tmp_path):
    with pytest.raises(LockedTestSet):
        require_unlocked("test", tmp_path)


def test_development_charts_are_never_locked(tmp_path):
    require_unlocked("dev", tmp_path)


def test_changed_plan_locks_the_test_set_again(tmp_path):
    plan = tmp_path / "analysis-plan-v1.md"
    plan.write_text("approved text")
    digest = hashlib.sha256(plan.read_bytes()).hexdigest()
    (tmp_path / "analysis-plan-v1.sha256").write_text(digest)
    require_unlocked("test", tmp_path)
    plan.write_text("edited after approval")
    with pytest.raises(LockedTestSet):
        require_unlocked("test", tmp_path)


def test_natural_errors_are_judged_by_the_other_model_family():
    from study.run import judge_for

    assert judge_for("gemma3:27b") == "gpt-oss:20b"
    assert judge_for("gpt-oss:20b") == "gemma3:27b"
    assert judge_for("nonexistent") in {"gemma3:27b", "gpt-oss:20b"}


def test_only_charts_whose_labels_all_failed_are_labeled_again():
    from study.run import labeled_charts

    rows = [
        {"chart_id": "good", "candidates": 25, "mentions": [["R079", "denied"]]},
        {"chart_id": "failed", "candidates": 25, "mentions": []},
        {"chart_id": "nothing_to_label", "candidates": 0, "mentions": []},
        {"chart_id": "tried_in_halves", "candidates": 3, "mentions": [], "retried": True},
    ]
    assert labeled_charts(rows) == {"good", "nothing_to_label", "tried_in_halves"}


def test_confirmation_charts_come_after_every_chart_used_for_tuning(monkeypatch):
    from study import run

    monkeypatch.setattr(run, "load_mimiciv", lambda split, n, seed: [f"{split}{i}" for i in range(n)])
    assert run.load_charts("mimiciv", "confirm", 2) == ["train300", "train301"]


def test_every_candidate_is_labeled_in_batches(monkeypatch, tmp_path):
    from study import run
    from study.trials import read_rows
    from tests.study.fictional import chart

    sizes = []
    monkeypatch.setattr(run, "load_mdace_charts", lambda: ())
    monkeypatch.setattr(run, "find_candidates", lambda *a: list(range(60)))
    monkeypatch.setattr(run, "label_mentions", lambda c, batch, m, cl: sizes.append(len(batch)) or ())
    run.label_mdace([chart()], None, tmp_path / "m.jsonl")
    assert sizes == [25, 25, 10]
    assert read_rows(tmp_path / "m.jsonl")[0]["candidates"] == 60
