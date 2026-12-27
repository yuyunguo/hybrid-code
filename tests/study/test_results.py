"""Preset result calculations, checked by hand."""
import pandas as pd
import pytest

from study.results import h2_test, scores_by_verifier, tipping_point


def test_tipping_point_solves_for_the_share_of_acceptable_codes():
    # 100 "wrong" codes, 30 rejected. If 25 are acceptable and 4% of those are rejected,
    # 29 of the 75 truly wrong codes are rejected.
    assert tipping_point(planted=29 / 75, natural=0.30, false_reject=0.04) == pytest.approx(0.25)


def test_tipping_point_edges():
    assert tipping_point(planted=0.30, natural=0.30, false_reject=0.03) == 0
    assert tipping_point(planted=0.20, natural=0.30, false_reject=0.03) == 0
    assert tipping_point(planted=0.90, natural=0.50, false_reject=0.90) is None


def _codes(caught_wrong, lost_right, n=400):
    rows = []
    for i in range(n):
        for correct, extra in ((False, caught_wrong), (True, lost_right)):
            rows.append({"patient_id": f"p{i}", "group": f"m{i % 2}", "correct": correct,
                         "V3": i % 4 == 0, "V5": i % 4 == 0 or (i // 4) % 100 < extra * 100})
    return pd.DataFrame(rows)


def test_h2_needs_a_gain_and_a_small_loss():
    good = h2_test(_codes(0.30, 0.0), n_boot=1000, seed=1)
    assert good.gain.est > 0.15 and good.specificity.est == 0 and good.p < 0.001 and good.met
    costly = h2_test(_codes(0.30, 0.30), n_boot=1000, seed=1)
    assert costly.specificity.est < -0.15 and costly.p > 0.05 and not costly.met
    idle = h2_test(_codes(0.0, 0.0), n_boot=1000, seed=1)
    assert idle.p == 1 and not idle.met


def test_scores_count_missed_reference_codes():
    codes = pd.DataFrame({
        "group": ["m"] * 4, "correct": [True, True, False, False],
        "V0": [False] * 4, "V3": [False, True, True, False]})
    table = scores_by_verifier(codes, reference_codes=4, verifiers=("V0", "V3")).set_index("verifier")
    assert table.loc["V0", ["precision", "recall", "f1"]].tolist() == [0.5, 0.5, 0.5]
    assert table.loc["V3", ["precision", "recall"]].tolist() == [0.5, 0.25]
    assert table.loc["V3", "f1"] == pytest.approx(1 / 3)
