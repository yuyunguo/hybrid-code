"""Tests for two outside coders judging the same codes. All codes and records are fictional."""
import csv
import hashlib
from pathlib import Path
from typing import Optional, Sequence

import openpyxl
import pandas as pd
import pytest

from study.coder_review import (
    Agreement, agreement, combined, cross_table, disputes, joint_gap, kappa, label_gap, natural_shares,
    read_csv_answers, save_first, settled, settled_counts, share_judged,
)
from study.final import by_group, natural_errors, semantic_plants
from study.coder_settle import read_settlement, titles_from_workbook, write_settlement
from study.confirm_sample import Draw, Stratum
from study.review import dotted
from study.second_review import ANSWERS, FIRST_ROW, HEADERS, REASONS, record_numbers, write_workbook

# Twenty records of three codes each; the kinds cycle, so every stratum has ten codes.
CODES = ["J189", "E118", "I10", "K219", "N179", "J449"]
KINDS = [("natural", "m1"), ("planted", "specificity"), ("reference", "reference"),
         ("natural", "m2"), ("planted", "negated"), ("reference", "reference")]
DRAWS = [Draw(f"9{n // 3:05d}", code, (Stratum(kind, group, None),))
         for n, (code, (kind, group)) in enumerate(zip(CODES * 10, KINDS * 10))]
PATIENTS = [f"p{n // 3:02d}" for n in range(60)]
TITLES = {code: f"Title of {code}" for code in CODES}
Answer = tuple[str, Optional[str]]
SHOWN = {value: key for key, value in ANSWERS.items()}
REASON_SHOWN = {value: key.replace(",", " -") for key, value in REASONS.items()}
# FIRST: 42 correct, 18 wrong (past). SECOND: the same, except that the last nine are not documented.
FIRST: dict[tuple[str, str], Answer] = {
    (d.chart_id, d.code): ("correct", None) if n < 42 else ("wrong", "past") for n, d in enumerate(DRAWS)}
SECOND: dict[tuple[str, str], Answer] = {
    (d.chart_id, d.code): ("correct", None) if n < 42 else ("wrong", "past") if n < 51
    else ("not_documented", None) for n, d in enumerate(DRAWS)}


def export(path: Path, rows: Sequence[Answer]) -> None:
    """Write a coder's file as a spreadsheet export of the Review sheet."""
    records = record_numbers(draw.chart_id for draw in DRAWS)
    lines = [["Should this code be reported for this admission?"],
             ["Fill in the yellow cells only. Read the Instructions sheet first."], list(HEADERS)]
    for number, (draw, (answer, reason)) in enumerate(zip(DRAWS, rows), start=1):
        lines.append([str(number), records[draw.chart_id], dotted(draw.code), TITLES[draw.code],
                      SHOWN[answer], REASON_SHOWN[reason] if reason else "", ""])
    with open(path, "w", newline="", encoding="utf-8") as out:
        csv.writer(out).writerows(lines)


def test_csv_answers_come_back_by_record_and_code(tmp_path: Path) -> None:
    path = tmp_path / "coder.csv"
    export(path, [FIRST[(d.chart_id, d.code)] for d in DRAWS])
    assert read_csv_answers(path, DRAWS) == FIRST


def test_a_csv_whose_codes_were_moved_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "coder.csv"
    export(path, [FIRST[(d.chart_id, d.code)] for d in DRAWS])
    with pytest.raises(ValueError, match="order"):
        read_csv_answers(path, [DRAWS[1], DRAWS[0], *DRAWS[2:]])


def test_incomplete_csv_answers_name_their_rows(tmp_path: Path) -> None:
    path = tmp_path / "coder.csv"
    rows = [FIRST[(d.chart_id, d.code)] for d in DRAWS]
    export(path, [rows[0], ("wrong", None), *rows[2:]])
    with pytest.raises(ValueError, match="No. 2"):
        read_csv_answers(path, DRAWS)


def test_first_answers_are_saved_unchanged_with_their_digests(tmp_path: Path) -> None:
    sources = {}
    for coder, answers in (("C1", FIRST), ("C2", SECOND)):
        sources[coder] = tmp_path / f"{coder}.csv"
        export(sources[coder], [answers[(d.chart_id, d.code)] for d in DRAWS])
    folder = tmp_path / "review"
    digests = save_first(sources, folder)
    assert digests == {coder: hashlib.sha256(path.read_bytes()).hexdigest()
                       for coder, path in sources.items()}
    assert (folder / "first_C1.csv").read_bytes() == sources["C1"].read_bytes()
    assert (folder / "first_answers.sha256").read_text().split() == [
        digests["C1"], "first_C1.csv", digests["C2"], "first_C2.csv"]


def test_kappa_matches_a_hand_worked_table() -> None:
    # 50 codes: both yes 20, first only 10, second only 5, both no 15.
    first = ["yes"] * 30 + ["no"] * 20
    second = ["yes"] * 20 + ["no"] * 10 + ["yes"] * 5 + ["no"] * 15
    assert kappa(first, second, ["yes", "no"]) == pytest.approx(0.4)
    assert kappa(first, first, ["yes", "no"]) == 1.0
    assert kappa(["yes"] * 5, ["yes"] * 5, ["yes", "no"]) == 1.0
    with pytest.raises(ValueError, match="Unknown answer"):
        kappa(["maybe"], ["yes"], ["yes", "no"])


def test_agreement_before_discussion_over_four_answers_and_over_error() -> None:
    got: dict[str, Agreement] = agreement({"C1": FIRST, "C2": SECOND}, DRAWS, PATIENTS, 300, 42)
    four = got["four"]
    assert four.n == 60 and four.percent == pytest.approx(0.85)
    assert four.kappa == pytest.approx((0.85 - 0.535) / (1 - 0.535))
    assert four.percent_lo <= 0.85 <= four.percent_hi and four.dropped == 0
    # Wrong against Not documented disagrees on four answers but both are errors.
    assert got["error"].percent == got["error"].kappa == 1.0
    assert got["error"].percent_lo == got["error"].percent_hi == 1.0
    assert got == agreement({"C1": FIRST, "C2": SECOND}, DRAWS, PATIENTS, 300, 42)


def test_patients_not_codes_are_resampled() -> None:
    # One patient: every sample holds all 60 codes, so the interval has no width.
    four = agreement({"C1": FIRST, "C2": SECOND}, DRAWS, ["only"] * 60, 300, 42)["four"]
    assert (four.percent_lo, four.percent_hi) == (0.85, 0.85)
    assert four.kappa_lo == four.kappa_hi == pytest.approx((0.85 - 0.535) / (1 - 0.535))


def test_combining_without_a_discussion_keeps_agreement_and_calls_the_rest_unclear() -> None:
    final = combined({"C1": FIRST, "C2": SECOND})
    assert len(final) == 60
    assert all(final[(d.chart_id, d.code)] == ("unclear", None) for d in DRAWS[51:60])
    assert final[("900000", "J189")] == ("correct", None)
    assert final[("900016", "J189")] == ("wrong", "past")
    differing = {"C1": {**FIRST, ("900000", "J189"): ("wrong", "past")},
                 "C2": {**SECOND, ("900000", "J189"): ("wrong", "denied")}}
    assert combined(differing)[("900000", "J189")] == ("wrong", "differ")
    assert combined(differing)[("900016", "J189")] == ("wrong", "past")
    with pytest.raises(ValueError, match="different codes"):
        combined({"C1": FIRST, "C2": {k: v for k, v in SECOND.items() if k != ("900000", "J189")}})


def test_rules_for_differing_codes_change_what_they_count_as() -> None:
    key, judgments = ("900017", "K219"), {"C1": FIRST, "C2": SECOND}
    assert combined(judgments)[key] == ("unclear", None) == combined(judgments, "unclear")[key]
    assert combined(judgments, "error")[key] == ("not_documented", None)
    assert combined(judgments, "correct")[key] == ("correct", None)
    assert combined(judgments, "correct")[("900000", "J189")] == ("correct", None)
    with pytest.raises(ValueError, match="Unknown rule"):
        combined(judgments, "maybe")


def test_the_cross_table_counts_each_pair() -> None:
    four = ("correct", "wrong", "not_documented", "unclear")
    zero = {label: 0 for label in four}
    table = cross_table({"C1": FIRST, "C2": SECOND}, DRAWS, four)
    assert table["correct"] == {**zero, "correct": 42}
    assert table["wrong"] == {**zero, "wrong": 9, "not_documented": 9}
    assert sum(sum(row.values()) for row in table.values()) == 60
    assert cross_table({"C1": FIRST, "C2": SECOND}, DRAWS, ("error", "not")) == {
        "error": {"error": 18, "not": 0}, "not": {"error": 0, "not": 42}}


def test_disputes_are_the_codes_answered_differently() -> None:
    assert disputes({"C1": FIRST, "C2": SECOND}, DRAWS) == DRAWS[51:60]


def test_settlement_lists_only_disputes_with_both_answers_and_no_source(tmp_path: Path) -> None:
    path = tmp_path / "settlement.xlsx"
    write_settlement(DRAWS, DRAWS[51:54], {"C1": FIRST, "C2": SECOND}, TITLES, path)
    sheet = openpyxl.load_workbook(path)["Review"]
    text = " ".join(str(c.value) for row in sheet.iter_rows() for c in row)
    assert not any(word in text for word in ("natural", "planted", "reference", "m1", "specificity", "900017"))
    rows = list(sheet.iter_rows(min_row=FIRST_ROW, max_col=8, values_only=True))
    assert [(row[0], row[1], row[2]) for row in rows] == [
        (52, "R18", "K21.9"), (53, "R18", "N17.9"), (54, "R18", "J44.9")]
    assert rows[0][4:8] == ("Wrong", "Only in the past", "Not documented", None)
    assert {str(v.sqref) for v in sheet.data_validations.dataValidation} >= {
        f"I{FIRST_ROW}:I{FIRST_ROW + 2}", f"J{FIRST_ROW}:J{FIRST_ROW + 2}"}


def test_settlement_comes_back_and_joins_the_agreed_answers(tmp_path: Path) -> None:
    path, chosen = tmp_path / "settlement.xlsx", DRAWS[51:60]
    write_settlement(DRAWS, chosen, {"C1": FIRST, "C2": SECOND}, TITLES, path)
    with pytest.raises(ValueError, match="No. 52"):
        read_settlement(path, DRAWS, chosen)
    with pytest.raises(ValueError, match="No. 51"):
        read_settlement(path, DRAWS, DRAWS[50:53])
    fills = [("Unclear", None), ("Not documented", None), ("Wrong", "A different condition"),
             ("Wrong", "Only in the past")] * 2 + [("Correct", None)]
    book = openpyxl.load_workbook(path)
    for row, (answer, reason) in zip(range(FIRST_ROW, FIRST_ROW + 9), fills):
        book["Review"][f"I{row}"], book["Review"][f"J{row}"] = answer, reason
    book.save(path)
    resolved = read_settlement(path, DRAWS, chosen)
    assert resolved[("900017", "K219")] == ("unclear", None)
    assert resolved[("900017", "N179")] == ("not_documented", None)
    assert resolved[("900017", "J449")] == ("wrong", "other_condition")
    with pytest.raises(ValueError, match="not settled"):
        settled({"C1": FIRST, "C2": SECOND}, {key: value for key, value in resolved.items() if key != (
            "900019", "J449")})
    final = settled({"C1": FIRST, "C2": SECOND}, resolved)
    assert len(final) == 60 and final[("900017", "K219")] == ("unclear", None)
    assert final[("900000", "J189")] == ("correct", None)
    # Both said wrong for the same reason, so the reason is kept.
    assert final[("900016", "J189")] == ("wrong", "past")


def test_settled_counts_by_stratum_and_reason() -> None:
    final = {key: ("not_documented", None) if n % 5 == 0 else ("correct", None)
             for n, key in enumerate(sorted(FIRST))}
    ten = {"error": 2, "correct": 8, "unclear": 0, "total": 10}
    twenty = {"error": 4, "correct": 16, "unclear": 0, "total": 20}
    counts = settled_counts(final, DRAWS)
    assert counts["human"] == {"correct": 16, "total": 20, "error": 4, "unclear": 0}
    assert counts["inserted"]["by_class"] == {"specificity": ten, "negated": ten}
    assert counts["inserted"]["total"] == twenty
    assert counts["natural"]["total"] == twenty
    assert counts["natural"]["by_generator"] == {"m1": ten, "m2": ten}
    assert counts["wrong_reasons"] == {}
    final[("900000", "J189")] = ("wrong", "past")
    final[("900004", "I10")] = ("wrong", "denied")
    counts = settled_counts(final, DRAWS)
    assert counts["wrong_reasons"] == {"denied": 1, "past": 1}
    # J189 is a natural error of m1; I10 is a human-assigned code.
    assert counts["natural"]["wrong_reasons"] == {"past": 1}
    with pytest.raises(ValueError, match="no settled answer"):
        settled_counts({key: value for key, value in final.items() if key != ("900000", "E118")}, DRAWS)


def test_natural_shares_are_weighted_to_all_natural_errors() -> None:
    final = {(d.chart_id, d.code): ("not_documented", None) if (n // 6) % 2 else ("correct", None)
             for n, d in enumerate(DRAWS)}
    rows = [{"chart_id": d.chart_id, "patient_id": patient, "kind": "natural",
             "group": d.strata[0].group, "code": d.code, "correct": False, "valid": True, "V3": n % 2 == 0}
            for n, (d, patient) in enumerate(zip(DRAWS, PATIENTS)) if d.strata[0].kind == "natural"]
    # Natural errors that were never drawn count in the weights only.
    rows += [{"chart_id": "990001", "patient_id": "p99", "kind": "natural", "group": "m1", "code": "I10",
              "correct": False, "valid": True, "V3": True}] * 6
    shares = natural_shares(pd.DataFrame(rows), DRAWS, final, 200, 42)
    # Half of each generator's drawn codes are errors, so both weighted shares are a half.
    assert shares["error"].est == pytest.approx(0.5) and shares["correct"].est == pytest.approx(0.5)
    assert shares["unclear"].est == 0.0
    assert 0 <= shares["error"].lo <= 0.5 <= shares["error"].hi <= 1 and shares["error"].dropped == 0


def test_titles_come_from_the_workbook_given_to_the_coders(tmp_path: Path) -> None:
    path = tmp_path / "codes.xlsx"
    write_workbook(DRAWS, TITLES, path)
    assert titles_from_workbook(path, DRAWS) == TITLES
    with pytest.raises(ValueError, match="order"):
        titles_from_workbook(path, [DRAWS[1], DRAWS[0], *DRAWS[2:]])


def test_joint_gap_resamples_both_the_rates_and_the_share() -> None:
    import pandas as pd
    from dataclasses import asdict
    rows = []
    for n in range(12):
        patient, chart = f"p{n}", f"c{n}"
        for cls in ("unsupported", "negated", "historical", "specificity"):
            rows.append(dict(patient_id=patient, chart_id=chart, kind="planted", group=cls, code=f"{cls[:3]}1.9",
                             correct=False, valid=True, V3=cls != "specificity"))
        rows += [dict(patient_id=patient, chart_id=chart, kind="natural", group="m1", code="I10", correct=False,
                      valid=True, V3=n % 3 == 0),
                 dict(patient_id=patient, chart_id=chart, kind="natural", group="m1", code="E118", correct=False,
                      valid=True, V3=False),
                 dict(patient_id=patient, chart_id=chart, kind="natural", group="m2", code="K219", correct=False,
                      valid=True, V3=n % 2 == 0),
                 dict(patient_id=patient, chart_id=chart, kind="natural", group="m2", code="I10", correct=True,
                      valid=True, V3=False)]
    codes = pd.DataFrame(rows)
    draws = [Draw("c0", "I10", (Stratum("natural", "m1", True),)), Draw("c1", "E118", (Stratum("natural", "m1", False),)),
             Draw("c2", "K219", (Stratum("natural", "m2", True),)), Draw("c3", "E118", (Stratum("natural", "m1", False),)),
             Draw("c5", "K219", (Stratum("natural", "m2", False),))]
    final = {("c0", "I10"): ("correct", None), ("c1", "E118"): ("not_documented", None),
             ("c2", "K219"): ("wrong", "past"), ("c3", "E118"): ("correct", None),
             ("c5", "K219"): ("correct", None)}
    got = joint_gap(codes, draws, final, 300, 42)
    # The point estimate is the gap at the weighted share that share_judged reports.
    answers = {key: value[0] for key, value in final.items()}
    share = share_judged(codes, draws, answers, "natural", frozenset({"correct"}), 100, 42).est
    # Each stratum is weighted by its share of all codes: m1 gives (20/24)(1/2) + (4/24)(1); m2 gives (6/12)(1).
    assert share == pytest.approx((20 / 24 / 2 + 4 / 24 + 6 / 12) / 2)
    assert got.est == pytest.approx(label_gap(share, by_group(codes[codes["correct"]], "V3"),
                                              by_group(semantic_plants(codes), "V3"),
                                              by_group(natural_errors(codes), "V3")))
    assert got.lo <= got.est <= got.hi and got.dropped < 300
    # Resampling the rates too makes the interval no narrower than varying the share alone.
    assert got.hi - got.lo >= 0.05
    assert set(asdict(got)) == {"est", "lo", "hi", "dropped"}
