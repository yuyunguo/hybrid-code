"""Trials: the code lists each verifier judges, and how results are tabulated."""
import json

import numpy as np

from study.plant import PlantContext
from study.trials import (
    Trial, h1_arms, natural_trials, planted_trials, reference_trials, run_trials, tabulate,
)
from study.verify import AcceptAll, Catalog
from study.verify.base import Decision
from tests.study.fictional import chart

CONTEXT = PlantContext(pool=("I10", "N179", "K3580"), phrases={}, mentions={})


def test_natural_trial_lists_what_the_model_proposed(tmp_path):
    rows = [{"chart_id": "c1", "model": "m", "codes": ["J189", "Q9999"], "status": "ok"},
            {"chart_id": "c1", "model": "n", "codes": [], "status": "timeout"}]
    trials = natural_trials([chart()], rows)
    assert [(t.kind, t.group, t.codes) for t in trials] == [("natural", "m", ("J189", "Q9999"))]


def test_planted_trials_are_repeatable_and_skip_charts_without_a_site():
    first = planted_trials([chart()], CONTEXT, seed=42)
    assert first == planted_trials([chart()], CONTEXT, seed=42)
    assert "negated" not in {t.group for t in first}  # No labeled mention, so no site.
    assert all(t.target in t.codes for t in first)


def test_only_the_planted_code_is_scored_as_an_error(tmp_path):
    charts = [chart()]
    trials = planted_trials(charts, CONTEXT, seed=42) + reference_trials(charts)
    path = tmp_path / "d.jsonl"
    run_trials(trials, charts, "V1", Catalog(), path)
    table = tabulate(charts, path)
    planted = table[(table.kind == "planted") & (table.group == "nonexistent")]
    assert planted["verdict"].tolist() == ["reject"] and not planted["correct"].any()
    assert table[table.kind == "reference"]["correct"].all()


def test_natural_codes_are_scored_against_the_reference(tmp_path):
    charts = [chart()]
    rows = [{"chart_id": "c1", "model": "m", "codes": ["J189", "Q9999"], "status": "ok"}]
    path = tmp_path / "d.jsonl"
    for _ in range(2):  # A second run must not duplicate rows.
        run_trials(natural_trials(charts, rows), charts, "V0", AcceptAll(), path)
    table = tabulate(charts, path)
    assert dict(zip(table.code, table.correct)) == {"J189": True, "Q9999": False}
    assert len(path.read_text().splitlines()) == 1
    assert "pneumonia" not in json.dumps(path.read_text())
    assert isinstance(np.asarray(table.patient_id)[0], str)


def test_h1_arms_hold_only_valid_wrong_codes(tmp_path):
    """Invalid proposals and structural plants are reported apart from H1."""
    charts = [chart()]
    rows = [{"chart_id": "c1", "model": "m", "codes": ["J189", "Q9999", "I10"], "status": "ok"}]
    path = tmp_path / "d.jsonl"
    trials = natural_trials(charts, rows) + planted_trials(charts, CONTEXT, seed=42)
    run_trials(trials, charts, "V3", AcceptAll(), path)
    planted, natural = h1_arms(charts, tabulate(charts, path), "V3")
    assert natural["code"].tolist() == ["I10"]
    assert set(planted["group"]) == {"specificity", "unsupported"}
    assert not natural["rejected"].any()


def test_scores_are_saved_and_a_changed_plant_is_judged_again(tmp_path):
    class Scored:
        def verify(self, chart, codes):
            return [Decision(c, "accept", score=0.8) for c in codes]

    charts, path = [chart()], tmp_path / "d.jsonl"
    old = Trial("c1", "planted", "negated", ("I10", "R079"), "R079")
    new = Trial("c1", "planted", "negated", ("I10", "K3580"), "K3580")
    run_trials([old], charts, "V4", Scored(), path)
    run_trials([old, new], charts, "V4", Scored(), path)
    table = tabulate(charts, path)
    assert table["code"].tolist() == ["R079", "K3580"]
    assert table["score"].tolist() == [0.8, 0.8]


def test_saved_quote_rejections_follow_the_current_cutoff(tmp_path):
    """Rows judged under the stricter first cutoff are read under the tuned one."""
    class Strict:
        def verify(self, chart, codes):
            scores = {"I10": 0.7, "R079": 0.69}
            return [Decision(c, "reject", "quote", score=scores[c]) if c in scores
                    else Decision(c, "reject", "llm") for c in codes]

    charts, path = [chart()], tmp_path / "d.jsonl"
    trial = Trial("c1", "natural", "m", ("I10", "R079", "N179"))
    run_trials([trial], charts, "V4", Strict(), path)
    table = tabulate(charts, path)
    assert list(zip(table.code, table.verdict, table.layer)) == [
        ("I10", "accept", "none"), ("R079", "reject", "quote"), ("N179", "reject", "llm")]
