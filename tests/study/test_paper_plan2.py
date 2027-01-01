"""Tests for the manuscript numbers of analysis plan 2. All codes and records are fictional."""
import json
from pathlib import Path

import pandas as pd
import pytest

from study.paper_coders import coder_parts
from study.paper_plan2 import (
    corrected_table, crossed_table, finished, gap_at_review, label_gap, plan2_parts, seeds_parts,
    verdict_rows,
)
from study.results import tipping_point

GEMMA, GPT = "gemma3:27b", "gpt-oss:20b"
CLASSES = ("unsupported", "negated", "historical", "specificity")


def codes() -> pd.DataFrame:
    """Return a small saved table with every kind of code, and verdicts of V3 and V4."""
    rows = []

    def add(chart, patient, kind, group, code, correct, valid, v3, v4):
        rows.append(dict(patient_id=patient, chart_id=chart, kind=kind, group=group, code=code,
                         correct=correct, valid=valid, V3=v3, V4=v4))

    for chart, patient in (("c1", "p1"), ("c2", "p2")):
        for cls in CLASSES:
            add(chart, patient, "planted", cls, f"{cls[:3]}1.9", False, True, True, cls != "specificity")
        add(chart, patient, "planted", "nonexistent", "ZZ9.9", False, False, True, True)
    add("c1", "p1", "planted", "historical", "Z85.3", False, True, False, False)
    add("c1", "p1", "natural", GEMMA, "I10", False, True, True, False)
    add("c1", "p1", "natural", GEMMA, "E118", False, True, False, True)
    add("c1", "p1", "natural", GEMMA, "J18.9", True, True, False, False)
    add("c2", "p2", "natural", GPT, "K21.9", False, True, True, True)
    add("c2", "p2", "natural", GPT, "N17.9", False, True, False, False)
    add("c2", "p2", "natural", GPT, "I10", True, True, False, False)
    add("c1", "p1", "reference", "reference", "I10", True, True, False, False)
    add("c1", "p1", "reference", "reference", "J18.9", True, True, True, False)
    add("c2", "p2", "reference", "reference", "K21.9", True, True, False, True)
    return pd.DataFrame(rows)


def judged() -> pd.DataFrame:
    """Return every model's verdict on every list, as `by_judge` joins them (own marked)."""
    rows = []
    for r in codes()[codes()["group"] != "nonexistent"].to_dict("records"):
        if r["kind"] == "natural":
            rows += [dict(r, judge=GEMMA, verdict="reject" if r["code"] == "I10" else "accept"),
                     dict(r, judge=GPT, verdict="reject" if r["code"] in ("E118", "K21.9") else "accept")]
        else:
            rows += [dict(r, judge=GEMMA, verdict="reject" if r["code"] in ("uns1.9", "neg1.9", "I10")
                          else "accept"),
                     dict(r, judge=GPT, verdict="reject" if r["code"] == "spe1.9" else "accept")]
    return pd.DataFrame(rows)


def test_verdict_rows_score_as_tabulate_does(tmp_path: Path) -> None:
    path = tmp_path / "decisions.jsonl"
    rows = [
        {"verifier": "V3c", "chart_id": "c1", "kind": "planted", "group": "negated", "target": "N18.9",
         "decisions": [["N18.9", "reject", "negation", None], ["I10", "accept", "none", None]]},
        {"verifier": "V4c", "chart_id": "c1", "kind": "planted", "group": "negated", "target": "N18.9",
         "decisions": [["N18.9", "reject", "quote", 0.9], ["I10", "accept", "none", None]]},
        {"verifier": "V0", "chart_id": "c1", "kind": "planted", "group": "negated", "target": "N18.9",
         "decisions": [["N18.9", "reject", "none", None]]},
    ]
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    found = verdict_rows(path, ("V3c", "V4c"))
    # Only the inserted code is scored; a good-enough quote counts as accepted; V0 is left out.
    assert found.to_dict("records") == [
        {"verifier": "V3c", "chart_id": "c1", "kind": "planted", "group": "negated", "code": "N18.9",
         "verdict": "reject"},
        {"verifier": "V4c", "chart_id": "c1", "kind": "planted", "group": "negated", "code": "N18.9",
         "verdict": "accept"}]
    assert finished(path, "V3c", 1) and not finished(path, "V3c", 2)


def test_crossed_table_splits_own_from_other_codes() -> None:
    table = crossed_table(codes(), judged(), 100, 42).set_index("judge")
    gemma, gpt = table.loc[GEMMA], table.loc[GPT]
    # Gemma 3: inserted 2 of 4 classes (9 codes, one a personal-history insert); gpt-oss's errors
    # 0 of 2; its own errors 1 of 2.
    assert gemma["inserted"] == pytest.approx(0.5) and gemma["inserted_n"] == 9
    assert gemma["other"] == pytest.approx(0.0) and gemma["own"] == pytest.approx(0.5)
    assert gemma["gap_other"] == pytest.approx(0.5) and gemma["gap_own"] == pytest.approx(0.0)
    # gpt-oss: inserted 1 of 4 classes; Gemma 3's errors 1 of 2; its own errors 1 of 2.
    assert gpt["inserted"] == pytest.approx(0.25) and gpt["other_n"] == 2 and gpt["own_n"] == 2
    assert gpt["other"] == pytest.approx(0.5) and gpt["own"] == pytest.approx(0.5)
    assert gpt["reference"] == pytest.approx(0.0) and gemma["reference"] == pytest.approx(1 / 3)


def test_corrected_table_leaves_out_structural_and_personal_history_inserts() -> None:
    rows = pd.DataFrame([
        {"verifier": v, "chart_id": r["chart_id"], "kind": r["kind"], "group": r["group"],
         "code": r["code"], "verdict": "reject"}
        for r in codes().to_dict("records") for v in ("V3c", "V4c")])
    table = corrected_table(codes(), rows)
    planted = table[table["kind"] == "planted"]
    assert len(planted) == 8 and "nonexistent" not in set(planted["group"])
    assert not planted["code"].str.startswith("Z85").any()
    assert table["V3c"].all() and table["V4c"].all() and "V3" in table and "V4" in table


def test_seeds_numbers_and_table() -> None:
    seeds = pd.DataFrame({"seed": [1, 2, 3], "unsupported": [0.6, 0.4, 0.5], "negated": [1.0, 0.8, 0.9],
                          "historical": [0.2, 0.2, 0.2], "specificity": [0.2, 0.4, 0.3],
                          "inserted": [0.5, 0.45, 0.475], "gap": [0.2, 0.15, 0.175]})
    values, table = seeds_parts(seeds, 0.3)
    assert values["SeedsN"] == "3" and values["SeedsMeanGap"] == "17.5"
    assert values["SeedsMinGap"] == "15.0" and values["SeedsMaxGap"] == "20.0"
    assert values["SeedsMeanUnsupported"] == "50.0" and values["SeedsNatural"] == "30.0"
    assert "Seed & Unsupported & Negated & Historical & Wrong specificity & Inserted & Difference" in table
    assert table.count(" \\\\\n") == 4


def test_label_gap_follows_the_tipping_point_model() -> None:
    planted, natural, false_reject = 0.4734, 0.3265, 0.0391
    tip = tipping_point(planted, natural, false_reject)
    assert label_gap(0.0, false_reject, planted, natural) == pytest.approx(planted - natural)
    assert label_gap(tip, false_reject, planted, natural) == pytest.approx(0.0)
    # Acceptable codes dilute the natural rate: half of them leaves 0.5 of the rate to correct.
    assert label_gap(0.5, false_reject, planted, natural) == pytest.approx(
        planted - (natural - 0.5 * false_reject) / 0.5)
    assert label_gap(0.0, 0.3, planted, natural) > label_gap(0.5, 0.3, planted, natural) > 0
    assert label_gap(1.0, false_reject, planted, natural) != label_gap(1.0, false_reject, planted, natural)


def test_gap_at_the_review_follows_the_share_and_its_interval() -> None:
    h1 = {"planted": 0.4734, "natural": 0.3265, "false_reject": 0.0391}
    at = gap_at_review(h1, {"est": 0.073, "lo": 0.0, "hi": 0.198})
    assert at["lo"] == pytest.approx(0.4734 - 0.3265)
    assert at["est"] == pytest.approx(0.4734 - (0.3265 - 0.073 * 0.0391) / 0.927)
    # More acceptable codes raise the natural rate on genuine errors, so the difference shrinks.
    assert at["hi"] < at["est"] < at["lo"]


def review() -> tuple[dict, dict]:
    """Return agreement.json and coders.json as study.coder_run writes them."""
    agree = {"percent": 0.85, "percent_lo": 0.8, "percent_hi": 0.9, "kappa": 0.68, "kappa_lo": 0.5,
             "kappa_hi": 0.8, "dropped": 0}
    share = {"error": {"est": 0.6, "lo": 0.4, "hi": 0.8, "dropped": 0},
             "correct": {"est": 0.1, "lo": 0.0, "hi": 0.2, "dropped": 0},
             "unclear": {"est": 0.3, "lo": 0.1, "hi": 0.5, "dropped": 0}}
    tally = {"error": 18, "correct": 2, "unclear": 9, "total": 29}
    counts = {"natural": {"total": tally, "by_generator": {GEMMA: tally, GPT: tally},
                           "wrong_reasons": {"past": 1, "wrong_detail": 2}},
              "inserted": {"total": {"error": 21, "correct": 1, "unclear": 2, "total": 24},
                           "by_class": {"unsupported": {"error": 3, "correct": 0, "unclear": 0, "total": 3},
                                        "negated": {"error": 6, "correct": 0, "unclear": 0, "total": 6},
                                        "historical": {"error": 5, "correct": 0, "unclear": 1, "total": 6},
                                        "specificity": {"error": 7, "correct": 1, "unclear": 1, "total": 9}}},
              "human": {"correct": 3, "total": 7, "error": 3, "unclear": 1},
              "wrong_reasons": {"denied": 4, "differ": 9, "other_condition": 3, "past": 2, "wrong_detail": 6}}
    agreement = {"four": {**agree, "n": 60}, "error": {**agree, "n": 60}}
    zero = {label: 0 for label in ("correct", "wrong", "not_documented", "unclear")}
    tables = {"four": {"correct": {**zero, "correct": 42, "unclear": 1},
                       "wrong": {**zero, "wrong": 24, "not_documented": 3, "unclear": 5},
                       "not_documented": {**zero, "not_documented": 16}, "unclear": zero}}
    views = {name: {"counts": counts, "natural_shares": share} for name in ("combined", "JD", "NS")}
    frame = {"planned_codes": 340, "planned_records": 120, "drawn_codes": 337, "drawn_records": 111, "reviewed_records": 40}
    generous = {"correct": {"est": 0.4, "lo": 0.2, "hi": 0.6, "dropped": 0},
                "error": {"est": 0.5, "lo": 0.3, "hi": 0.7, "dropped": 0},
                "unclear": {"est": 0.1, "lo": 0.0, "hi": 0.2, "dropped": 0}}
    joint = {"error": {"est": 0.3, "lo": 0.1, "hi": 0.5, "dropped": 0},
             "correct": {"est": -0.1, "lo": -0.3, "hi": 0.1, "dropped": 0}}
    rules = {"error": {"natural_shares": {**share, "correct": share["correct"]}, "joint": joint["error"]},
             "correct": {"natural_shares": generous, "joint": joint["correct"]}}
    views["combined"]["joint"] = {"est": 0.11, "lo": 0.03, "hi": 0.17, "dropped": 2}
    return {"agreement": agreement, "disputes": 13, "tables": tables}, {
        "views": views, "frame": frame, "rules": rules}


def test_coder_numbers_and_table_come_from_the_saved_results() -> None:
    values, table = coder_parts(*review())
    assert values["CoderN"] == "60" and values["CoderDisputes"] == "13"
    assert (values["ReviewPlannedN"], values["ReviewDrawnN"], values["ReviewDrawnRecords"]) == (
        "340", "337", "111")
    assert (values["CoderFourAgree"], values["CoderFourAgreeLo"], values["CoderFourKappa"]) == (
        "85.0", "80.0", "0.68")
    assert values["CoderBothNatCorrectShareHi"] == "20.0" and values["CoderBothNatError"] == "18"
    assert values["CoderOneInsSpecificityError"] == "7" and values["CoderTwoHumanCorrect"] == "3"
    assert values["CoderBothReasonDiffer"] == "9"
    assert (values["CoderDiffWrongUnclear"], values["CoderDiffWrongNotDocumented"],
            values["CoderDiffWithCorrect"], values["CoderBothNotDocumented"]) == ("5", "3", "1", "16")
    assert (values["CoderOneNotDocumented"], values["CoderTwoNotDocumented"], values["CoderRecords"]) == ("16", "19", "40")
    assert ("Confirmed as errors, \\% (95\\% CI) & 60.0 (40.0 to 80.0) & 60.0 (40.0 to 80.0) "
            "& 60.0 (40.0 to 80.0)") in table
    assert "Two different reasons & 9 & --- & ---" in table
    assert "Historical (n=6) & 5 & 5 & 5" in table and "Unclear, n & 1 & 1 & 1 \\" in table[table.index("Human-assigned"):]


def data_folder(tmp_path: Path) -> Path:
    """Return a study data folder with plan 1's results and the coders' review only."""
    (tmp_path / "results" / "test").mkdir(parents=True)
    (tmp_path / "results" / "test" / "results.json").write_text(json.dumps(
        {"h1": {"planted": 0.4734, "natural": 0.3265, "false_reject": 0.0391, "tipping_point": 0.3383}}))
    (tmp_path / "results" / "test" / "post_hoc.json").write_text(json.dumps({"fragile": {"interval": 0.2607}}))
    (tmp_path / "tables").mkdir()
    long = [{"verifier": v, **{k: r[k] for k in ("patient_id", "chart_id", "kind", "group", "code",
                                                  "correct", "valid")},
             "verdict": "reject" if r[v] else "accept"}
            for r in codes().to_dict("records") for v in ("V3", "V4")]
    pd.DataFrame(long).to_csv(tmp_path / "tables" / "mdace_test_decisions.csv", index=False)
    plan2 = tmp_path / "results" / "plan2"
    plan2.mkdir()
    agreement, coders = review()
    (plan2 / "agreement.json").write_text(json.dumps(agreement))
    (plan2 / "coders.json").write_text(json.dumps(coders))
    return tmp_path


def test_unfinished_runs_stay_pending_and_the_chart_is_drawn(tmp_path: Path) -> None:
    data = data_folder(tmp_path)
    values, texts = plan2_parts(data, 100, 42, out=tmp_path / "out")
    assert "\\pending{ten seeds not yet run}" in values["SeedsMeanGap"]
    assert "\\pending{crossed run not finished}" in values["CrossGemmaGapOther"]
    assert "\\pending{corrected run not finished}" in values["CorrLlmFixedGap"]
    assert values["CoderN"] == "60" and "Crossed run not finished" in texts["crossed"]
    # The interval of the difference is a joint bootstrap; the share-only range is kept beside it.
    assert values["CoderGapAtReviewLo"] == "3.0" and values["CoderGapAtReviewHi"] == "17.0"
    assert values["CoderGapRangeLo"] == "7.5" and values["CoderGapRangeHi"] == "14.7"
    assert values["CoderRuleCorrectCorrectShare"] == "40.0" and values["CoderRuleCorrectGap"] == "$-$10.0"
    # The range that varies only the share is kept beside the joint interval.
    assert values["CoderRuleCorrectRange"] == "$-$4.5" and values["CoderRuleUnclearGap"] == "11.0"
    assert values["CoderGapAtReview"] == "11.0" and values["CoderGapRange"] == "11.5" and "rules" in texts
    assert (tmp_path / "out" / "figure2.pdf").exists() and (tmp_path / "out" / "figure2.png").exists()


def test_finished_runs_give_numbers(tmp_path: Path) -> None:
    data = data_folder(tmp_path)
    pd.DataFrame({"seed": [1], "unsupported": [0.5], "negated": [1.0], "historical": [0.2],
                  "specificity": [0.2], "inserted": [0.45], "gap": [0.15]}).to_csv(
        data / "results" / "plan2" / "seeds.csv", index=False)
    decisions = data / "decisions"
    decisions.mkdir()
    crossed = []
    for r in judged().to_dict("records"):
        # The crossed run holds the lists a model had not judged: its own codes, and for gpt-oss
        # also the inserted and human-assigned codes.
        if (r["kind"] == "natural" and r["group"] == r["judge"]) or (r["kind"] != "natural" and r["judge"] == GPT):
            crossed.append({"verifier": f"V4:{r['judge']}", "chart_id": r["chart_id"], "kind": r["kind"],
                            "group": r["group"], "target": r["code"] if r["kind"] == "planted" else None,
                            "decisions": [[r["code"], r["verdict"], "none", None]]})
    (decisions / "mdace_test_crossed.jsonl").write_text("".join(json.dumps(r) + "\n" for r in crossed))
    corrected = []
    for r in codes()[codes()["group"] != "nonexistent"].to_dict("records"):
        for v, column in (("V3c", "V3"), ("V4c", "V4")):
            corrected.append({"verifier": v, "chart_id": r["chart_id"], "kind": r["kind"],
                              "group": r["group"], "target": r["code"] if r["kind"] == "planted" else None,
                              "decisions": [[r["code"], "reject" if r[column] else "accept", "none", None]]})
    (decisions / "mdace_test_corrected.jsonl").write_text("".join(json.dumps(r) + "\n" for r in corrected))
    values, texts = plan2_parts(data, 100, 42)
    assert values["SeedsMeanGap"] == "15.0" and "seeds" in texts
    # Plan 1's V4 verdicts include the personal-history insert: historical 2 of 3.
    assert values["CrossGemmaInserted"] == "66.7" and values["CrossGptInserted"] == "25.0"
    assert values["CrossGemmaOwn"] == "50.0" and values["CrossGptOther"] == "50.0"
    assert "crossed" in texts and values["CorrDroppedN"] == "1"
    assert values["CorrRulesPlanted"] == "100.0"
    assert values["CorrRulesFixedGap"] == values["CorrRulesGap"]
    assert values["CorrLlmFixedGap"] == values["CorrLlmGap"]
    assert "corrected" in texts


def test_a_third_coder_fills_the_three_coder_numbers_and_table(tmp_path: Path) -> None:
    data = data_folder(tmp_path)
    _, coders = review()
    counts = coders["views"]["combined"]["counts"]
    four = {"percent": 0.8, "percent_lo": 0.7, "percent_hi": 0.9, "kappa": 0.68, "kappa_lo": 0.5,
            "kappa_hi": 0.8, "dropped": 0, "n": 60}
    three = {
        "disputed": 13, "three_way": 4, "unclear_total": 5,
        "strata": [{"generator": GEMMA, "rejected": True, "population": 559, "drawn": 45, "reviewed": 7,
                    "error": 6, "correct": 1, "unclear": 0}],
        "human_codes": [],
        "third": {"counts": counts, "natural_shares": coders["views"]["combined"]["natural_shares"],
                  "joint": {"est": 0.1, "lo": -0.1, "hi": 0.2, "dropped": 0}},
        "three": {"counts": counts, "natural_shares": coders["views"]["combined"]["natural_shares"],
                  "joint": {"est": 0.1, "lo": -0.1, "hi": 0.2, "dropped": 0}},
        "agreement": {"one": {"four": four, "error": four}, "two": {"four": four, "error": four}}}
    (data / "results" / "plan2" / "three.json").write_text(json.dumps(three))
    values, texts = plan2_parts(data, 100, 42)
    assert (values["CoderThreeSettled"], values["CoderThreeThreeWay"], values["CoderThreeUnclearTotal"]) == (
        "9", "4", "5")
    assert values["CoderThreeNatCorrectShare"] == "10.0" and values["CoderThreeGap"] == "10.0"
    assert values["CoderThreeGapLo"] == "$-$10.0" and values["CoderThreeRange"] == "11.5"
    assert values["CoderTwoThreeFourKappa"] == "0.68" and values["CoderOneThreeErrorAgree"] == "80.0"
    assert "Settled by a third coder" in texts["rules"] and "95\\% CI" in texts["rules"]
    assert "Three coders" in texts["three"] and "Judged acceptable, n & 2 & 2 & 2" in texts["three"]
    assert "Gemma 3 & Rejected & 559 & 45 & 7" in texts["strata"] and "\\quad 95\\% CI" in texts["three"]
