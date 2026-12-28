"""Tests for having both models judge every code."""
import pandas as pd

from study.crossed import by_judge, corrected_trials, missing_trials
from study.generate import GENERATORS
from study.trials import Trial

GEMMA, GPT = GENERATORS
TRIALS = [
    Trial("c1", "planted", "negated", ("A", "B"), "B"),
    Trial("c1", "planted", "nonexistent", ("A", "X"), "X"),
    Trial("c1", "planted", "historical", ("A", "Z8501"), "Z8501"),
    Trial("c1", "natural", GEMMA, ("A",)), Trial("c1", "natural", GPT, ("A",)),
    Trial("c1", "reference", "reference", ("A",)),
]


def groups(trials: list[Trial]) -> list[str]:
    return [t.group for t in trials]


def test_each_model_judges_only_what_it_has_not_judged() -> None:
    assert groups(missing_trials(TRIALS, GEMMA)) == [GEMMA]
    assert groups(missing_trials(TRIALS, GPT)) == ["negated", "historical", GPT, "reference"]


def test_history_codes_are_not_errors_in_the_corrected_test() -> None:
    assert groups(corrected_trials(TRIALS)) == ["negated", GEMMA, GPT, "reference"]


def test_judgments_are_joined_and_own_codes_marked() -> None:
    old = pd.DataFrame({"verifier": ["V4", "V4", "V3"], "group": ["negated", GPT, GPT]})
    new = pd.DataFrame({"verifier": [f"V4:{GPT}"] * 2, "group": ["negated", GPT]})
    joined = by_judge(old, new)
    assert list(joined["judge"]) == [GEMMA, GEMMA, GPT, GPT]
    assert list(joined["own"]) == [False, False, False, True]
