"""Statistics checked against hand-worked examples and simulation."""
import numpy as np
import pandas as pd
import pytest

from study.analyze import (
    holm, layer_unique_detections, sensitivity_difference, rate, specificity_and_sensitivity,
    verifier_difference,
)
from study.report import write_macros


def frame(rows):
    return pd.DataFrame(rows, columns=["patient_id", "group", "rejected"])


def test_two_by_two_table():
    decisions = pd.DataFrame({
        "patient_id": list("aabbcc"), "correct": [True, True, True, False, False, False],
        "verdict": ["accept", "accept", "reject", "reject", "accept", "missing"]})
    result = specificity_and_sensitivity(decisions, n_boot=200, seed=1)
    assert result["specificity"].est == pytest.approx(2 / 3)
    assert result["sensitivity"].est == pytest.approx(1 / 3)  # A missing verdict is not a rejection.


def test_holm_values():
    assert holm([0.01, 0.04]) == [0.02, 0.04]
    assert holm([0.04, 0.01, 0.03]) == [0.06, 0.03, 0.06]


def test_groups_count_equally_whatever_their_size():
    planted = frame([("a", "negated", 1)] * 9 + [("b", "historical", 0)])
    natural = frame([("a", "m1", 0), ("b", "m2", 0)])
    assert sensitivity_difference(planted, natural, 200, 1).est == pytest.approx(0.5)


def test_rate_interval_contains_estimate():
    result = rate(frame([(str(i), "x", i % 4 == 0) for i in range(80)]), 500, 1)
    assert result.est == pytest.approx(0.25) and result.lo < 0.25 < result.hi


def test_verifier_difference_is_paired():
    decisions = pd.DataFrame({
        "patient_id": list("aabb"), "first": [0, 1, 0, 1], "second": [1, 1, 1, 1]})
    assert verifier_difference(decisions, 200, 1).est == pytest.approx(0.5)


def test_layer_unique_detections_counts_codes_no_other_layer_caught():
    table = pd.DataFrame({"catalog": [1, 0, 0], "evidence": [1, 1, 0], "history": [0, 0, 0]})
    assert layer_unique_detections(table).to_dict() == {"catalog": 0, "evidence": 1, "history": 0}


def test_intervals_cover_a_true_zero_difference():
    """Patients differ in how detectable their errors are; both arms share that."""
    rng, covered, runs = np.random.default_rng(7), 0, 2_000
    for run in range(runs):
        risk = np.repeat(rng.beta(2, 5, 120), 4)
        who = np.repeat(np.arange(120), 4).astype(str)
        arms = [pd.DataFrame({"patient_id": who, "group": np.tile(["x", "y"], 240),
                              "rejected": rng.random(480) < risk}) for _ in range(2)]
        result = sensitivity_difference(arms[0], arms[1], 300, run)
        covered += result.lo <= 0 <= result.hi
    assert 0.93 <= covered / runs <= 0.97


def test_macros_are_written_in_a_fixed_order(tmp_path):
    path = tmp_path / "m.tex"
    write_macros({"BRate": "2.0", "ARate": "1.0"}, path)
    assert path.read_text().splitlines()[-2:] == [
        r"\newcommand{\ARate}{1.0}", r"\newcommand{\BRate}{2.0}"]
    with pytest.raises(ValueError):
        write_macros({"H1": "x"}, path)
