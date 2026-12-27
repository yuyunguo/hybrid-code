"""Scoring rules fixed before any answer was saved."""
import pytest

from study.review_score import adjusted_share, agreed, model_score, passes_gate, verdict


@pytest.mark.parametrize("shown,answer,expected", [
    (("I10",), "correct", "correct"), (("I10",), "incorrect", "wrong"),
    (("I10",), "unsure", "unsure"), (("I10",), "missing", "unsure"),
    (("E119", "E118"), "first", "wrong"), (("E119", "E118"), "second", "correct"),
    (("E118", "E119"), "first", "correct"), (("E118", "E119"), "second", "wrong"),
    (("E118", "E119"), "both", "correct"), (("E118", "E119"), "neither", "wrong"),
])
def test_verdict_is_about_the_studied_code(shown, answer, expected):
    code = "E118" if len(shown) == 2 else "I10"
    assert verdict(code, shown, answer) == expected


def test_model_score_averages_models():
    assert model_score(["wrong", "wrong"]) == 1
    assert model_score(["wrong", "unsure"]) == 0.75
    assert model_score(["correct", "correct"]) == 0


def test_gate_needs_29_of_32_and_unsure_does_not_confirm():
    assert passes_gate(["wrong"] * 29 + ["unsure"] * 3)
    assert not passes_gate(["wrong"] * 28 + ["unsure"] * 4)


def test_share_moves_with_models_that_track_the_physician():
    groups = ["a"] * 8
    scores = [1.0, 1.0, 0.0, 0.0, 1.0, 1.0, 1.0, 1.0]
    reviewed = {0: 1.0, 1: 1.0, 2: 0.0, 3: 0.0}
    assert adjusted_share(groups, scores, reviewed) == pytest.approx(0.75)


def test_share_ignores_models_that_carry_no_information():
    groups = ["a"] * 8
    scores = [1.0, 0.0, 1.0, 0.0, 1.0, 1.0, 1.0, 1.0]
    reviewed = {0: 1.0, 1: 1.0, 2: 0.0, 3: 0.0}
    assert adjusted_share(groups, scores, reviewed) == pytest.approx(0.5)
    assert adjusted_share(groups, [1.0] * 8, reviewed) == pytest.approx(0.5)


def test_groups_count_by_their_size_not_by_how_many_were_reviewed():
    groups = ["a"] * 6 + ["b"] * 2
    reviewed = {0: 1.0, 1: 1.0, 6: 0.0, 7: 0.0}
    assert adjusted_share(groups, [0.5] * 8, reviewed) == pytest.approx(0.75)


def test_models_must_agree_for_a_verdict_to_count():
    assert agreed(["wrong", "wrong"]) == "wrong"
    assert agreed(["correct", "correct"]) == "correct"
    assert agreed(["wrong", "correct"]) == agreed(["wrong", "unsure"]) == "unsure"


def test_human_assigned_codes_must_be_accepted():
    assert passes_gate(["correct"] * 18 + ["wrong"] * 2, expected="correct")
    assert not passes_gate(["correct"] * 17 + ["wrong"] * 3, expected="correct")
