"""The results builder, on invented decisions with known answers."""
import pandas as pd
import pytest

from study.final import by_code, by_group, h1_block, layer_counts, rejection_rates, subgroup_table, workload


def _row(verifier, chart, kind, group, code, verdict, layer="none", correct=False, valid=True):
    return dict(verifier=verifier, patient_id=chart, chart_id=chart, kind=kind, group=group,
                code=code, verdict=verdict, layer=layer, score=None, correct=correct, valid=valid)


def _decisions():
    rows = []
    for v3, v4, code, correct, valid in (
        ("reject", "accept", "R079", False, True), ("accept", "reject", "I10", False, True),
        ("accept", "missing", "E119", True, True), ("reject", "reject", "Q9999", False, False),
    ):
        for name, verdict in (("V0", "accept"), ("V3", v3), ("V4", v4)):
            layer = "evidence" if name == "V3" and verdict == "reject" else "none"
            rows.append(_row(name, "c1", "natural", "m1", code, verdict, layer, correct, valid))
    for name, verdict in (("V0", "accept"), ("V3", "reject"), ("V4", "accept")):
        rows.append(_row(name, "c1", "planted", "negated", "J189", verdict, "negation"))
        rows.append(_row(name, "c1", "planted", "nonexistent", "J18Z", verdict, "catalog", valid=False))
    return pd.DataFrame(rows)


def test_v5_rejects_if_either_does_and_missing_is_not_a_rejection():
    codes = by_code(_decisions()).set_index("code")
    assert codes["V5"].to_dict() == {
        "R079": True, "I10": True, "E119": False, "Q9999": True, "J189": True, "J18Z": True}
    assert codes.loc["E119", "unread"] and not codes.loc["I10", "unread"]
    assert not codes["V0"].any()


def test_h1_uses_semantic_plants_and_valid_natural_errors_only():
    result = h1_block(by_code(_decisions()), "V3", n_boot=50, seed=1)
    assert (result["planted_n"], result["natural_n"]) == (1, 2)
    assert (result["planted"], result["natural"], result["gap"]) == (1.0, 0.5, 0.5)
    assert result["false_reject"] == 0.0 and result["tipping_point"] == pytest.approx(0.5)


def test_rates_keep_invalid_codes_and_controls_apart():
    table = rejection_rates(by_code(_decisions())).set_index(["kind", "group"])
    assert table.loc[("natural error, valid code", "m1"), "V3"] == 0.5
    assert table.loc[("natural error, invalid code", "m1"), "n"] == 1
    assert table.loc[("planted", "nonexistent"), "V3"] == 1.0
    assert table.loc[("natural correct", "m1"), "V3"] == 0.0


def test_layers_count_natural_and_planted_rejections_separately():
    counts = layer_counts(_decisions(), "V3").set_index(["kind", "layer"])["wrong"]
    assert counts[("natural", "evidence")] == 2
    assert counts[("planted", "negation")] == counts[("planted", "catalog")] == 1


def test_workload_is_codes_flagged_per_error_found():
    table = workload(by_code(_decisions()), ("V3",)).iloc[0]
    assert (table["flagged"], table["errors_found"], table["flagged_per_error"]) == (2, 2, 1.0)


def test_small_subgroups_show_counts_only():
    charts = pd.DataFrame({"chart_id": ["c1"], "sex": ["F"], "age": ["65-79"], "race": ["White"],
                           "characters": [100]})
    codes = by_code(_decisions())
    small = subgroup_table(codes, charts, "V3", min_charts=20)
    assert small["sensitivity"].isna().all() and (small["charts"] == 1).all()
    shown = subgroup_table(codes, charts, "V3", min_charts=1).set_index("group")
    assert shown.loc["F", "sensitivity"] == 0.5 and shown.loc["F", "specificity"] == 1.0


def test_by_group_averages_groups_equally():
    codes = pd.DataFrame({"group": ["a"] * 3 + ["b"], "V3": [True, True, True, False]})
    assert by_group(codes, "V3") == 0.5
