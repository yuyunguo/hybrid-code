"""The workbook that settles the codes two coders answered differently (amendment 1).

It lists only the disputed codes, with both coders's answers, in the numbers of the records
file they already hold. It says nothing about where a code came from.
"""
from pathlib import Path
from typing import Any, Mapping, Sequence

import openpyxl
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.worksheet import Worksheet

from study.coder_review import (
    CODERS, Answer, Judgment, Judgments, _number, _rows, display, parse_answer,
)
from study.confirm_sample import Draw
from study.review import dotted
from study.second_review import (
    ANSWERS, FIRST_ROW, FONT, HEADERS, REASONS, WIDTHS as REVIEW_WIDTHS, _write_guide,
    add_validations, record_numbers,
)

SETTLED = ("Settled answer", "Settled reason (only if Wrong)")
WIDTHS = (6, 9, 11, 62, 18, 31, 18, 31, 18, 31)
GUIDE = "Discuss only these codes. Fill in the yellow cells. A code you cannot settle is Unclear. " \
        "Save the file and return it."


def titles_from_workbook(path: Path, draws: Sequence[Draw]) -> dict[str, str]:
    """Return each code's official title from the workbook the coders received.

    Raises:
        ValueError: If the codes or their order differ from the draws.
    """
    sheet = openpyxl.load_workbook(path)["Review"]
    titles = {}
    for i, draw in enumerate(draws):
        number, code, title = (sheet.cell(FIRST_ROW + i, column).value for column in (1, 3, 4))
        if number != i + 1 or code != dotted(draw.code):
            raise ValueError("The codes or their order changed in the workbook")
        titles[draw.code] = str(title)
    return titles


def _settle_cells(sheet: Worksheet, last: int) -> None:
    """Add the lists and the missing-reason warning to the two columns the coders fill in."""
    for letter, options in (("I", ANSWERS), ("J", REASONS)):
        rule = DataValidation(type="list", formula1='"' + ",".join(display(options).values()) + '"',
                              allow_blank=True, showErrorMessage=True)
        rule.error = "Please choose from the list."
        rule.add(f"{letter}{FIRST_ROW}:{letter}{last}")
        sheet.add_data_validation(rule)
    sheet.conditional_formatting.add(
        f"J{FIRST_ROW}:J{last}", FormulaRule(
            formula=[f'AND($I{FIRST_ROW}="Wrong",$J{FIRST_ROW}="")'],
            fill=PatternFill("solid", bgColor="F4B6B0")))


def write_settlement(
    draws: Sequence[Draw], chosen: Sequence[Draw], judgments: Judgments, titles: Mapping[str, str],
    path: Path,
) -> None:
    """Write a workbook with only the disputed codes, both answers, and cells to settle them."""
    number_of = {d: i + 1 for i, d in enumerate(draws)}
    records = record_numbers(d.chart_id for d in draws)
    answers, reasons = display(ANSWERS), display(REASONS)
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.title = "Review"
    sheet["A1"], sheet["A2"] = "Codes to discuss", GUIDE
    sheet["A1"].font, sheet["A2"].font = Font(name=FONT, size=14, bold=True), Font(name=FONT, size=10)
    headers = (*HEADERS[:4], *(f"{coder} {part}" for coder in CODERS for part in ("answer", "reason")),
               *SETTLED)
    thin, yellow = Side(style="thin", color="D0D5D9"), PatternFill("solid", fgColor="FFF9DB")
    for column, (header, width) in enumerate(zip(headers, WIDTHS), start=1):
        cell = sheet.cell(FIRST_ROW - 1, column, header)
        cell.font = Font(name=FONT, size=10, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="0B5C7A")
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        sheet.column_dimensions[cell.column_letter].width = width
    for i, draw in enumerate(chosen):
        values: tuple[Any, ...] = (number_of[draw], records[draw.chart_id], dotted(draw.code),
                                   titles[draw.code])
        for coder in CODERS:
            answer, reason = judgments[coder][(draw.chart_id, draw.code)]
            values += (answers[answer], reasons[reason] if reason else "")
        for column in range(1, len(headers) + 1):
            cell = sheet.cell(FIRST_ROW + i, column)
            cell.font = Font(name=FONT, size=10)
            cell.alignment = Alignment(wrap_text=True, vertical="center")
            cell.border = Border(bottom=thin)
            if column <= len(values):
                cell.value = values[column - 1]
            else:
                cell.fill = yellow
    _settle_cells(sheet, FIRST_ROW + len(chosen) - 1)
    sheet.freeze_panes = f"E{FIRST_ROW}"
    path.parent.mkdir(parents=True, exist_ok=True)
    book.save(path)


def read_settlement(path: Path, draws: Sequence[Draw], chosen: Sequence[Draw]) -> Judgment:
    """Return the settled answer and reason for each disputed code.

    Raises:
        ValueError: If codes were moved or changed, or a dispute is not settled.
    """
    sheet = openpyxl.load_workbook(path)["Review"]
    number_of = {d: i + 1 for i, d in enumerate(draws)}
    found: dict[tuple[str, str], Answer] = {}
    bad = []
    for i, draw in enumerate(chosen):
        row = FIRST_ROW + i
        number = number_of[draw]
        if (sheet[f"A{row}"].value, sheet[f"C{row}"].value) != (number, dotted(draw.code)):
            raise ValueError(
                "The codes or their order changed in the settlement workbook: expected No. "
                f"{number}")
        answer, reason, complete = parse_answer(sheet[f"I{row}"].value, sheet[f"J{row}"].value)
        if complete and answer is not None:
            found[(draw.chart_id, draw.code)] = (answer, reason)
        else:
            bad.append(number)
    if bad:
        raise ValueError("Unsettled codes: No. " + ", ".join(map(str, bad)))
    return found


def write_third(
    draws: Sequence[Draw], chosen: Sequence[Draw], titles: Mapping[str, str], path: Path
) -> None:
    """Write a workbook for a third coder: only the disputed codes, in the numbers of the records file.

    It shows no answer. The codes keep the numbers of the workbook the first two coders received,
    so the same records file serves.
    """
    number_of = {d: i + 1 for i, d in enumerate(draws)}
    records = record_numbers(d.chart_id for d in draws)
    book = openpyxl.Workbook()
    book.active.title = "Instructions"
    _write_guide(book["Instructions"], len(chosen))
    sheet = book.create_sheet("Review")
    last = FIRST_ROW + len(chosen) - 1
    sheet["A1"] = "Should this code be reported for this admission?"
    sheet["A1"].font = Font(name=FONT, size=14, bold=True)
    sheet["A2"] = "Fill in the yellow cells only. Read the Instructions sheet first."
    sheet["A2"].font = Font(name=FONT, size=10, color="5C6870")
    thin, yellow = Side(style="thin", color="D0D5D9"), PatternFill("solid", fgColor="FFF9DB")
    for column, (header, width) in enumerate(zip(HEADERS, REVIEW_WIDTHS), start=1):
        cell = sheet.cell(FIRST_ROW - 1, column, header)
        cell.font = Font(name=FONT, size=10, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="0B5C7A")
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        sheet.column_dimensions[cell.column_letter].width = width
    sheet.row_dimensions[FIRST_ROW - 1].height = 30
    for i, draw in enumerate(chosen):
        values = (number_of[draw], records[draw.chart_id], dotted(draw.code), titles[draw.code])
        for column in range(1, len(HEADERS) + 1):
            cell = sheet.cell(FIRST_ROW + i, column)
            cell.font, cell.border = Font(name=FONT, size=10), Border(bottom=thin)
            cell.alignment = Alignment(wrap_text=True, vertical="center")
            if column <= len(values):
                cell.value = values[column - 1]
            else:
                cell.fill = yellow
        sheet.row_dimensions[FIRST_ROW + i].height = 30 if len(values[3]) > 60 else 20
    add_validations(sheet, FIRST_ROW, last)
    sheet.freeze_panes = f"E{FIRST_ROW}"
    path.parent.mkdir(parents=True, exist_ok=True)
    book.save(path)


def read_third(path: Path, draws: Sequence[Draw], chosen: Sequence[Draw]) -> Judgment:
    """Return the third coder's answer and reason for each disputed code.

    Reads the workbook or a spreadsheet's CSV export of its Review sheet.

    Raises:
        ValueError: If codes were moved or changed, or an answer is missing or incomplete.
    """
    number_of = {d: i + 1 for i, d in enumerate(draws)}
    if path.suffix.lower() == ".csv":
        return _read_third_csv(path, chosen, number_of)
    sheet = openpyxl.load_workbook(path)["Review"]
    found: dict[tuple[str, str], Answer] = {}
    bad = []
    for i, draw in enumerate(chosen):
        row = FIRST_ROW + i
        number = number_of[draw]
        if (sheet[f"A{row}"].value, sheet[f"C{row}"].value) != (number, dotted(draw.code)):
            raise ValueError("The codes or their order changed in the workbook: expected No. "
                             f"{number}")
        answer, reason, complete = parse_answer(sheet[f"E{row}"].value, sheet[f"F{row}"].value)
        if complete and answer is not None:
            found[(draw.chart_id, draw.code)] = (answer, reason)
        else:
            bad.append(number)
    if bad:
        raise ValueError("Incomplete answers: No. " + ", ".join(map(str, bad)))
    return found


def _read_third_csv(
    path: Path, chosen: Sequence[Draw], number_of: Mapping[Draw, int]
) -> Judgment:
    """Return the third coder's answers from a CSV export, scored as `read_csv_answers` scores."""
    rows = _rows(path)
    heads = [i for i, row in enumerate(rows) if row[4] == "Answer"]
    if len(heads) != 1:
        raise ValueError("No row of column headers with 'Answer' in column E")
    start = heads[0] + 1
    found: dict[tuple[str, str], Answer] = {}
    bad = []
    for i, draw in enumerate(chosen):
        row = rows[start + i] if start + i < len(rows) else None
        number = number_of[draw]
        if row is None or _number(row[0]) != number or row[2] != dotted(draw.code):
            raise ValueError("The codes or their order changed in the workbook: expected No. "
                             f"{number}")
        answer, reason, complete = parse_answer(row[4], row[5])
        if complete and answer is not None:
            found[(draw.chart_id, draw.code)] = (answer, reason)
        else:
            bad.append(number)
    if bad:
        raise ValueError("Incomplete answers: No. " + ", ".join(map(str, bad)))
    return found


__all__ = ["read_settlement", "read_third", "titles_from_workbook", "write_settlement", "write_third"]
