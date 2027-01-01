"""Tests for a third coder who judges only the disputed codes. All codes and records are fictional."""
from pathlib import Path
import csv

import openpyxl
import pytest

from study.coder_review import combined, resolve_three
from study.coder_settle import read_third, write_third
from study.second_review import FIRST_ROW, record_numbers

from tests.study.test_coder_review import DRAWS, FIRST, SECOND, TITLES

CHOSEN = DRAWS[51:60]


def test_third_coder_workbook_shows_only_disputed_codes_in_the_original_numbering(tmp_path: Path) -> None:
    path = tmp_path / "third.xlsx"
    write_third(DRAWS, CHOSEN, TITLES, path)
    book = openpyxl.load_workbook(path)
    sheet = book["Review"]
    rows = list(sheet.iter_rows(min_row=FIRST_ROW, max_row=FIRST_ROW + 8, max_col=7, values_only=True))
    numbers = {d: i + 1 for i, d in enumerate(DRAWS)}
    records = record_numbers(d.chart_id for d in DRAWS)
    assert [(r[0], r[1]) for r in rows] == [(numbers[d], records[d.chart_id]) for d in CHOSEN]
    assert all(r[4] is None and r[5] is None for r in rows)
    text = " ".join(str(c.value) for name in book.sheetnames for row in book[name].iter_rows()
                    for c in row if c.value)
    assert not any(word in text for word in ("natural", "planted", "secretmodel", "900017"))
    assert "Instructions" in book.sheetnames
    guide = " ".join(str(c.value) for row in book["Instructions"].iter_rows() for c in row if c.value)
    assert "9 ICD-10-CM" in guide and "60 ICD-10-CM" not in guide
    assert {str(v.sqref) for v in sheet.data_validations.dataValidation} >= {
        f"E{FIRST_ROW}:E{FIRST_ROW + 8}", f"G{FIRST_ROW}:G{FIRST_ROW + 8}"}


def test_third_coder_answers_come_back_and_break_ties(tmp_path: Path) -> None:
    path = tmp_path / "third.xlsx"
    write_third(DRAWS, CHOSEN, TITLES, path)
    with pytest.raises(ValueError, match="No. 52"):
        read_third(path, DRAWS, CHOSEN)
    book = openpyxl.load_workbook(path)
    # The third coder sides with FIRST on the first four codes, with SECOND on the next four, and differs from both on the last.
    for row, (answer, reason) in zip(range(FIRST_ROW, FIRST_ROW + 9), [
            ("Wrong", "Only in the past")] * 4 + [("Not documented", None)] * 4 + [("Correct", None)]):
        book["Review"][f"E{row}"], book["Review"][f"F{row}"] = answer, reason
    book.save(path)
    third = read_third(path, DRAWS, CHOSEN)
    assert len(third) == 9 and third[("900017", "K219")] == ("wrong", "past")
    # A CSV export of the same sheet reads the same, with the original numbers kept.
    csv_path = tmp_path / "third.csv"
    book = openpyxl.load_workbook(path)
    with open(csv_path, "w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        for row in book["Review"].iter_rows(min_row=1, max_row=FIRST_ROW + 8, max_col=7, values_only=True):
            writer.writerow(["" if v is None else v for v in row])
    assert read_third(csv_path, DRAWS, CHOSEN) == third
    with pytest.raises(ValueError, match="expected No. 53"):
        read_third(csv_path, DRAWS, CHOSEN[1:])
    final = resolve_three({"C1": FIRST, "C2": SECOND}, third)
    assert final[("900017", "K219")] == ("wrong", "past") == final[("900018", "J189")]
    assert final[("900019", "K219")] == ("not_documented", None)
    assert final[("900019", "J449")] == ("unclear", None)
    assert final[("900000", "J189")] == ("correct", None)
    assert sum(a == "unclear" for a, _ in final.values()) == 1
    # Without a third coder the rule of amendment 2 gives nine unclear codes.
    assert sum(a == "unclear" for a, _ in combined({"C1": FIRST, "C2": SECOND}).values()) == 9
