"""Tests for the gap among errors the physician confirmed."""
import numpy as np
import pandas as pd
import pytest

from study.analyze import sensitivity_difference
from study.confirm import NotEstimable, confirmed_gap, reviewer_check, share_judged
from study.confirm_sample import Draw, Planned, draw_sample
from study.final import natural_errors, semantic_plants

ERRORS = frozenset({"wrong", "not_documented"})


def table(n: int = 200, rates: tuple[float, float] = (0.6, 0.4), seed: int = 0) -> pd.DataFrame:
    """Return fictional codes: one inserted class and one generator."""
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n):
        for kind, group, rate in (("planted", "negated", rates[0]), ("natural", "m1", rates[1])):
            rows.append({"chart_id": f"c{i}", "patient_id": f"p{i}", "kind": kind, "group": group,
                         "code": f"{kind}{i}", "correct": False, "valid": True,
                         "V3": bool(rng.random() < rate)})
    return pd.DataFrame(rows)


def everything(codes: pd.DataFrame) -> list[Draw]:
    return draw_sample(codes, codes["chart_id"].nunique(), Planned(10**6, 10**6, 0), 1)


def answer_all(draws: list[Draw], answer: str = "wrong") -> dict[tuple[str, str], str]:
    return {(d.chart_id, d.code): answer for d in draws}


def test_if_every_code_is_an_error_the_gap_is_the_first_studys() -> None:
    codes = table()
    draws = everything(codes)
    found = confirmed_gap(codes, draws, answer_all(draws), ERRORS, frozenset(), 200, 1)
    old = sensitivity_difference(semantic_plants(codes).assign(rejected=lambda d: d["V3"]),
                                 natural_errors(codes).assign(rejected=lambda d: d["V3"]), 200, 1)
    assert found.est == pytest.approx(old.est)
    assert (found.lo, found.hi) == pytest.approx((old.lo, old.hi))


def test_shares_are_weighted_back_to_all_codes() -> None:
    codes = table()
    draws = everything(codes)
    answers = answer_all(draws)
    natural = natural_errors(codes)
    accepted = natural[~natural["V3"]]
    half = accepted.iloc[: len(accepted) // 2]
    answers |= {(r.chart_id, r.code): "correct" for r in half.itertuples()}
    found = confirmed_gap(codes, draws, answers, ERRORS, frozenset(), 50, 1)
    p, b = natural["V3"].mean(), 1 - len(half) / len(accepted)
    assert found.natural == pytest.approx(p / (p + (1 - p) * b))
    share = share_judged(codes, draws, answers, "natural", frozenset({"correct"}), 50, 1)
    assert share.est == pytest.approx(len(half) / len(natural))


def test_unclear_codes_stay_in_the_count_unless_removed() -> None:
    codes = table()
    draws = everything(codes)
    answers = answer_all(draws)
    accepted = natural_errors(codes).query("~V3")
    answers |= {(r.chart_id, r.code): "unclear" for r in accepted.iloc[:40].itertuples()}
    kept = confirmed_gap(codes, draws, answers, ERRORS, frozenset(), 50, 1)
    removed = confirmed_gap(codes, draws, answers, ERRORS, frozenset({"unclear"}), 50, 1)
    assert kept.natural > removed.natural
    assert removed.natural == pytest.approx(natural_errors(codes)["V3"].mean())


def test_a_missing_answer_stops_the_analysis() -> None:
    codes = table()
    draws = everything(codes)
    answers = answer_all(draws)
    answers.popitem()
    with pytest.raises(ValueError, match="1 "):
        confirmed_gap(codes, draws, answers, ERRORS, frozenset(), 50, 1)


def test_too_few_confirmed_errors_is_not_estimable() -> None:
    codes = table()
    draws = everything(codes)
    answers = answer_all(draws, "correct")
    with pytest.raises(NotEstimable):
        confirmed_gap(codes, draws, answers, ERRORS, frozenset(), 50, 1)


def test_undefined_samples_are_dropped_and_counted() -> None:
    codes = table()
    draws = draw_sample(codes, 200, Planned(10, 10, 0), 1)
    rejected = [d for d in draws if d.strata[0].rejected and d.strata[0].kind == "natural"]
    few = [d for d in draws if d not in rejected] + rejected[:1]
    found = confirmed_gap(codes, few, answer_all(few), ERRORS, frozenset(), 500, 1)
    assert found.dropped > 0
    assert np.isfinite([found.lo, found.hi]).all()


def test_reviewer_check_counts_unclear_as_not_correct() -> None:
    codes = table(4).assign(kind="reference", group="reference", correct=True)
    draws = draw_sample(codes, 4, Planned(0, 0, 4), 1)
    answers = answer_all(draws, "correct")
    answers[(draws[0].chart_id, draws[0].code)] = "unclear"
    assert reviewer_check(draws, answers) == pytest.approx(0.75)


def test_a_stratum_without_reviewed_codes_is_not_estimable() -> None:
    codes = table()
    draws = [d for d in everything(codes) if not (
        d.strata[0].kind == "natural" and d.strata[0].rejected)]
    with pytest.raises(NotEstimable):
        confirmed_gap(codes, draws, answer_all(draws), ERRORS, frozenset(), 50, 1)
