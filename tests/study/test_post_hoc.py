"""Analyses added after the test results were seen."""
import pandas as pd
import pytest

from study.post_hoc import (
    all_natural, doubtful, fragile_share, generator_changes, gap_without, is_heading, is_status, marked,
)


def _codes():
    rows = []
    for i in range(20):
        for kind, group, code, correct, valid, v3, v5 in (
            ("planted", "negated", "R079", False, True, True, True),
            ("planted", "historical", "Z8673", False, True, False, True),
            ("natural", "gemma3:27b", "I10", False, True, i % 4 == 0, True),
            ("natural", "gemma3:27b", "I1X", False, False, True, True),
            ("natural", "gemma3:27b", "E119", True, True, False, i % 2 == 0),
            ("natural", "gpt-oss:20b", "E119", True, True, False, False),
            ("natural", "gpt-oss:20b", "I10", False, True, i % 4 == 0, i % 2 == 0),
        ):
            rows.append({"patient_id": f"p{i}", "chart_id": f"p{i}", "kind": kind, "group": group,
                         "code": code, "correct": correct, "valid": valid, "V3": v3, "V5": v5})
    return pd.DataFrame(rows)


def test_status_codes_are_personal_history_or_absence():
    assert list(is_status(pd.Series(["Z8673", "Z9049", "I10", "Z7901"]))) == [
        True, True, False, False]


def test_all_natural_errors_include_invalid_codes():
    assert set(all_natural(_codes())["code"]) == {"I10", "I1X"}


def test_leaving_out_inserted_codes_changes_only_that_arm():
    codes = _codes()
    assert gap_without(codes, codes["group"] == "historical", "V3", 100, 1).est == pytest.approx(0.75)
    assert gap_without(codes, codes["group"] == "none", "V3", 100, 1).est == pytest.approx(0.25)


def test_changes_are_reported_for_each_generator_apart():
    found = generator_changes(_codes(), 100, 1)
    assert found["gemma3:27b"]["lost"].est == pytest.approx(0.5)
    assert found["gpt-oss:20b"]["lost"].est == 0


def test_interval_reaches_zero_before_the_estimate_does():
    codes = _codes()
    codes.loc[(codes["group"] == "historical") & codes["patient_id"].isin(["p1", "p2", "p3"]), "V3"] = True
    found = fragile_share(codes, 200, 1)
    assert 0 < found["interval"] < found["estimate"] < 1


def test_an_inserted_code_is_doubtful_if_the_record_supports_it():
    rows = [
        {"chart_id": "p0", "group": "negated", "code": "R079", "denied": 1, "current": 1},
        {"chart_id": "p1", "group": "negated", "code": "R079", "denied": 2, "current": 0},
        {"chart_id": "p2", "group": "unsupported", "code": "I10", "found": True},
        {"chart_id": "p3", "group": "unsupported", "code": "I10", "found": False},
    ]
    assert doubtful(rows) == {("p0", "negated", "R079"), ("p2", "unsupported", "I10")}
    codes = _codes()
    assert list(codes.loc[marked(codes, doubtful(rows)), "chart_id"]) == ["p0"]


def test_headings_are_told_apart_from_codes_that_do_not_exist():
    assert list(is_heading(pd.Series(["I50", "ZZZ9", "I10"]))) == [True, False, False]
