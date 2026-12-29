"""Workbook for a second reviewer: a random part of the codes, without any record text.

Records get neutral numbers. The workbook still describes MIMIC-III records, so only a
person with approved access to MIMIC-III may receive it.
"""
from pathlib import Path
from typing import Iterable, Mapping, Optional, Sequence

import numpy as np
import openpyxl
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.worksheet import Worksheet

from study.confirm_sample import Draw
from study.review import dotted

N_SECOND = 60
FIRST_ROW = 5
FONT = "Arial"
ANSWERS = {"Correct": "correct", "Wrong": "wrong", "Not documented": "not_documented",
           "Unclear": "unclear"}
REASONS = {"Wrong detail, right condition": "wrong_detail", "Denied or ruled out": "denied",
           "Only in the past": "past", "A different condition": "other_condition",
           "Another coding rule": "other_rule"}
HEADERS = ("No.", "Record", "Code", "Official title", "Answer", "Reason (only if Wrong)", "Minutes")
WIDTHS = (6, 9, 11, 62, 18, 31, 10)
GUIDE: tuple[tuple[str, str], ...] = (
    ("title", "Instructions for the second reviewer"),
    ("text", "Thank you for helping. You will judge 60 ICD-10-CM diagnosis codes against inpatient "
             "records. Please work alone and do not discuss any code until you have finished."),
    ("head", "Who may use this file"),
    ("text", "Only a person with approved PhysioNet access to MIMIC-III. Do not forward it, upload "
             "it to an online service, or paste it into an AI tool. Do not type record text here."),
    ("head", "What to do"),
    ("text", "1. Open the records file in a web browser and choose the record and code with the "
             "numbers shown. The study author gives you that file separately."),
    ("text", "2. Ask: should this code be reported for this admission?"),
    ("text", "3. On the Review sheet, fill in the yellow cells: choose an answer, and choose a "
             "reason if the answer is Wrong. A red cell means that a reason is missing."),
    ("text", "4. If you can, enter the minutes the code took. Do not change the other cells."),
    ("head", "Answers"),
    ("text", "Correct: the record supports the code at this level of detail, and it should be "
             "reported."),
    ("text", "Wrong: the record shows that another code, or no code, is right."),
    ("text", "Not documented: the record does not support the code. Please search the full record "
             "first."),
    ("text", "Unclear: the record or the coding rules allow more than one reading."),
    ("head", "Coding rules, paraphrased from the ICD-10-CM Official Guidelines, FY 2022"),
    ("text", "1. A condition is reportable if it was evaluated, treated, or monitored, or if it "
             "lengthened the stay. A condition treated and resolved during this admission counts. "
             "One from an earlier episode with no bearing on this stay does not."),
    ("text", "2. Personal and family history codes are acceptable when the history is documented "
             "and bears on care or risk."),
    ("text", "3. A diagnosis still called probable, suspected, likely, questionable, possible, "
             "still to be ruled out, compatible with, or consistent with at discharge is coded as "
             "if present. HIV, Zika virus, COVID-19, and influenza coded to J09 or J10 need "
             "confirmation."),
    ("text", "4. An abnormal test result is not coded unless the provider states its clinical "
             "significance."),
    ("head", "Example (invented, not from any record)"),
    ("text", "Code J18.9, Pneumonia, unspecified organism. The record says only: \"Pneumonia in "
             "2015, fully recovered.\" Answer: Wrong. Reason: Only in the past. Minutes: 2."),
)


def choose_second(draws: Sequence[Draw], n: int, seed: int) -> list[Draw]:
    """Return n codes chosen at random, in the order the first reviewer sees them."""
    chosen = np.random.default_rng(seed).choice(len(draws), n, replace=False)
    return [draws[int(i)] for i in sorted(chosen)]


def record_numbers(chart_ids: Iterable[str]) -> dict[str, str]:
    """Return a neutral number for each record, in order of first use."""
    return {chart_id: f"R{i:02d}" for i, chart_id in enumerate(dict.fromkeys(chart_ids), start=1)}


def _write_guide(sheet: Worksheet, codes: int = 60) -> None:
    """Write the instructions; `codes` is the number the reviewer will judge."""
    sheet.column_dimensions["A"].width = 110
    sheet.sheet_view.showGridLines = False
    for i, (kind, text) in enumerate(GUIDE, start=1):
        text = text.replace("60 ICD-10-CM", f"{codes} ICD-10-CM")
        cell = sheet.cell(i, 1, text)
        cell.font = Font(name=FONT, size=15 if kind == "title" else 11, bold=kind != "text")
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        lines = -(-len(text) // 105)
        sheet.row_dimensions[i].height = {"title": 28, "head": 26}.get(kind, 15 * lines + 4)


def _write_codes(sheet: Worksheet, draws: Sequence[Draw], titles: Mapping[str, str]) -> None:
    last = FIRST_ROW + len(draws) - 1
    thin = Side(style="thin", color="D0D5D9")
    yellow = PatternFill("solid", fgColor="FFF9DB")
    sheet["A1"] = "Should this code be reported for this admission?"
    sheet["A1"].font = Font(name=FONT, size=14, bold=True)
    sheet["A2"] = "Fill in the yellow cells only. Read the Instructions sheet first."
    sheet["A2"].font = Font(name=FONT, size=10, color="5C6870")
    for column, (header, width) in enumerate(zip(HEADERS, WIDTHS), start=1):
        cell = sheet.cell(FIRST_ROW - 1, column, header)
        cell.font = Font(name=FONT, size=10, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="0B5C7A")
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        sheet.column_dimensions[cell.column_letter].width = width
    sheet.row_dimensions[FIRST_ROW - 1].height = 30
    records = record_numbers(draw.chart_id for draw in draws)
    for i, draw in enumerate(draws):
        values = (i + 1, records[draw.chart_id], dotted(draw.code), titles.get(draw.code, "no official title"))
        for column in range(1, len(HEADERS) + 1):
            cell = sheet.cell(FIRST_ROW + i, column)
            cell.font = Font(name=FONT, size=10)
            cell.alignment = Alignment(wrap_text=True, vertical="center")
            cell.border = Border(bottom=thin)
            if column <= len(values):
                cell.value = values[column - 1]
            else:
                cell.fill = yellow
        sheet.row_dimensions[FIRST_ROW + i].height = 30 if len(values[3]) > 60 else 20
    add_validations(sheet, FIRST_ROW, last)
    sheet.freeze_panes = f"E{FIRST_ROW}"
    sheet.page_setup.orientation, sheet.page_setup.fitToHeight = "landscape", 0
    sheet.sheet_properties.pageSetUpPr = openpyxl.worksheet.properties.PageSetupProperties(
        fitToPage=True)
    sheet.print_title_rows = f"{FIRST_ROW - 1}:{FIRST_ROW - 1}"


def add_validations(sheet: Worksheet, first: int, last: int) -> None:
    """Add the answer lists, the minutes check, and the missing-reason warning to a review sheet."""
    for letter, options in (("E", ANSWERS), ("F", REASONS)):
        rule = DataValidation(type="list", formula1='"' + ",".join(
            o.replace(",", " -") for o in options) + '"', allow_blank=True, showErrorMessage=True)
        rule.error = "Please choose from the list."
        rule.add(f"{letter}{first}:{letter}{last}")
        sheet.add_data_validation(rule)
    minutes = DataValidation(type="decimal", operator="between", formula1="0", formula2="240",
                             allow_blank=True, showErrorMessage=True)
    minutes.error = "Please enter minutes as a number."
    minutes.add(f"G{first}:G{last}")
    sheet.add_data_validation(minutes)
    sheet.conditional_formatting.add(f"F{first}:F{last}", FormulaRule(
        formula=[f'AND($E{first}="Wrong",$F{first}="")'],
        fill=PatternFill("solid", bgColor="F4B6B0")))


def write_workbook(draws: Sequence[Draw], titles: Mapping[str, str], path: Path) -> None:
    """Write the instructions and the codes, with nothing about where a code came from."""
    book = openpyxl.Workbook()
    book.active.title = "Instructions"
    _write_guide(book["Instructions"])
    _write_codes(book.create_sheet("Review"), draws, titles)
    path.parent.mkdir(parents=True, exist_ok=True)
    book.save(path)


def read_workbook(
    path: Path, draws: Sequence[Draw]
) -> dict[tuple[str, str], tuple[str, Optional[str]]]:
    """Return the answer and reason for each code.

    Raises:
        ValueError: If codes were moved or changed, or an answer is missing or incomplete.
    """
    sheet = openpyxl.load_workbook(path)["Review"]
    reasons = {name.replace(",", " -"): value for name, value in REASONS.items()}
    found, bad = {}, []
    for i, draw in enumerate(draws):
        row = FIRST_ROW + i
        if (sheet[f"A{row}"].value, sheet[f"C{row}"].value) != (i + 1, dotted(draw.code)):
            raise ValueError("The codes or their order changed in the workbook")
        answer = ANSWERS.get(str(sheet[f"E{row}"].value or ""))
        given = sheet[f"F{row}"].value
        reason = reasons.get(str(given or ""))
        if answer is None or (reason is not None) != (answer == "wrong") or (given and not reason):
            bad.append(i + 1)
        else:
            found[(draw.chart_id, draw.code)] = (answer, reason)
    if bad:
        raise ValueError("Incomplete answers: No. " + ", ".join(map(str, bad)))
    return found
