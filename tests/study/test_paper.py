"""Numbers in the manuscript come from the saved results, never from typing."""
import pandas as pd
import pytest

from study.paper import class_gaps, macros, rate_table, score_table, share, tex_number


def _codes():
    rows = []
    for i in range(6):
        for kind, group, correct, v3 in (
            ("planted", "negated", False, True), ("planted", "historical", False, i < 3),
            ("natural", "gemma3:27b", False, i % 2 == 0), ("natural", "gemma3:27b", True, False),
        ):
            rows.append({
                "patient_id": f"p{i}", "chart_id": f"p{i}", "kind": kind, "group": group,
                "code": f"A{int(correct)}", "correct": correct, "valid": True,
                "V0": False, "V3": v3, "V5": v3})
    return pd.DataFrame(rows)


def test_rates_have_intervals_that_hold_the_estimate():
    table = rate_table(_codes(), ("V3",), 200, 1).set_index(["kind", "group"])
    row = table.loc[("planted", "historical")]
    assert row["V3"] == 0.5 and row["V3_lo"] < 0.5 < row["V3_hi"] and row["n"] == 6
    assert table.loc[("natural correct", "gemma3:27b"), "V3"] == 0


def test_each_class_is_compared_with_the_same_natural_errors():
    gaps = class_gaps(_codes(), "V3", 200, 1).set_index("group")
    assert gaps.loc["negated", "est"] == 0.5
    assert gaps.loc["historical", "est"] == 0.0
    assert gaps.loc["historical", "lo"] < 0 < gaps.loc["historical", "hi"]


def test_scores_have_intervals_and_count_charts_without_proposals():
    reference = pd.Series({f"p{i}": 1 for i in range(7)})  # p6 has no proposed codes
    row = score_table(_codes(), reference, ("V0",), 200, 1).iloc[0]
    assert row["precision"] == 0.5 and row["recall"] == pytest.approx(6 / 7)
    assert row["f1"] == pytest.approx(2 * 6 / (12 + 7))
    assert row["recall_lo"] <= row["recall"] <= row["recall_hi"]


def test_macros_are_formatted_for_latex():
    text = macros({"HOneGap": "14.7", "MdaceCharts": tex_number(12345)})
    assert "\\newcommand{\\HOneGap}{14.7}" in text
    assert "{12,345}" in text
    with pytest.raises(ValueError):
        macros({"H1Gap": "digits are not allowed in LaTeX names"})


def test_share_of_all_and_of_wrong_codes_differ():
    codes = _codes()
    codes.loc[codes["kind"].eq("natural") & ~codes["correct"], "valid"] = False
    natural = codes[codes["kind"] == "natural"]
    assert share(~natural["valid"], natural) == 0.5
    assert share(~natural["valid"], natural[~natural["correct"]]) == 1.0
