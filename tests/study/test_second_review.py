"""Tests for the second reviewer's workbook. All codes and records are fictional."""
from pathlib import Path

import openpyxl
import pytest

from study.confirm_sample import Draw, Stratum
from study.second_review import FIRST_ROW, choose_second, read_workbook, write_workbook

DRAWS = [Draw(f"9{n // 3:05d}", code, (Stratum("natural", "secretmodel", True),))
         for n, code in enumerate(["J189", "E118", "I10", "K219", "N179", "J449"] * 20)]
TITLES = {code: f"Title of {code}" for code in ("J189", "E118", "I10", "K219", "N179", "J449")}


def fill(path: Path, rows: list[tuple[str | None, str | None]]) -> None:
    book = openpyxl.load_workbook(path)
    for i, (answer, reason) in enumerate(rows, start=FIRST_ROW):
        book["Review"][f"E{i}"], book["Review"][f"F{i}"] = answer, reason
    book.save(path)


def test_sixty_different_codes_are_chosen_in_the_reviewers_order() -> None:
    chosen = choose_second(DRAWS, 60, 42)
    assert len(set(chosen)) == 60
    assert chosen == [d for d in DRAWS if d in set(chosen)] == choose_second(DRAWS, 60, 42)


def test_the_workbook_holds_no_admission_number_source_or_verdict(tmp_path: Path) -> None:
    path = tmp_path / "review.xlsx"
    write_workbook(DRAWS[:9], TITLES, path)
    book = openpyxl.load_workbook(path)
    text = " ".join(str(c.value) for sheet in book for row in sheet.iter_rows() for c in row)
    assert not any(word in text for word in ("90000", "secretmodel", "natural", "reject", "strat"))
    rows = list(book["Review"].iter_rows(min_row=FIRST_ROW, max_col=4, values_only=True))
    assert rows[0] == (1, "R01", "J18.9", "Title of J189")
    assert [row[1] for row in rows] == ["R01"] * 3 + ["R02"] * 3 + ["R03"] * 3
    assert {str(v.sqref) for v in book["Review"].data_validations.dataValidation} >= {"E5:E13"}


def test_answers_come_back_by_record_and_code(tmp_path: Path) -> None:
    path = tmp_path / "review.xlsx"
    write_workbook(DRAWS[:3], TITLES, path)
    fill(path, [("Correct", None), ("Wrong", "Only in the past"), ("Not documented", None)])
    assert read_workbook(path, DRAWS[:3]) == {
        ("900000", "J189"): ("correct", None), ("900000", "E118"): ("wrong", "past"),
        ("900000", "I10"): ("not_documented", None)}


@pytest.mark.parametrize("bad", [
    ("Wrong", None), ("Correct", "Only in the past"), ("Maybe", None), (None, None)])
def test_incomplete_or_unknown_answers_name_their_rows(
    tmp_path: Path, bad: tuple[str | None, str | None]
) -> None:
    path = tmp_path / "review.xlsx"
    write_workbook(DRAWS[:3], TITLES, path)
    fill(path, [("Correct", None), bad, ("Unclear", None)])
    with pytest.raises(ValueError, match="No. 2"):
        read_workbook(path, DRAWS[:3])


def test_a_workbook_whose_codes_were_changed_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "review.xlsx"
    write_workbook(DRAWS[:3], TITLES, path)
    fill(path, [("Correct", None)] * 3)
    with pytest.raises(ValueError, match="order"):
        read_workbook(path, [DRAWS[1], DRAWS[0], DRAWS[2]])
