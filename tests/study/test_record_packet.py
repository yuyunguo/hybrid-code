"""Tests for the file of records given to a second reviewer. All records are fictional."""
import json
import re
import stat
from pathlib import Path
from typing import Any

from study.confirm_review import build_confirm_questions
from study.confirm_sample import Draw, Stratum
from study.record_packet import write_packet
from study.second_review import FIRST_ROW, record_numbers, write_workbook
from tests.study.fictional import chart

TEXT = "Chief complaint: cough\nPatient has pneumonia </script><b>\nDenies chest pain"
SECRET = (Stratum("natural", "secretmodel", True),)
DRAWS = [Draw("900001", "J189", SECRET), Draw("900001", "I10", SECRET),
         Draw("900002", "J189", SECRET)]


def packet(folder: Path) -> str:
    charts = [chart(chart_id=c, patient_id=f"77{c}", text=TEXT) for c in ("900001", "900002")]
    searches = {("900001", "J189"): [[1]], ("900001", "I10"): [[]], ("900002", "J189"): [[1]]}
    write_packet(build_confirm_questions([], DRAWS, charts, searches), folder / "records.html")
    return (folder / "records.html").read_text()


def data(page: str) -> list[dict[str, Any]]:
    found = re.search(r'<script id="data" type="application/json">(.*?)</script>', page, re.S)
    assert found
    return list(json.loads(found[1]))


def test_records_and_codes_carry_the_numbers_of_the_workbook(tmp_path: Path) -> None:
    records = data(packet(tmp_path))
    assert [r["record"] for r in records] == ["R01", "R02"]
    assert [[c["no"] for c in r["codes"]] for r in records] == [[1, 2], [3]]
    assert record_numbers([d.chart_id for d in DRAWS]) == {"900001": "R01", "900002": "R02"}
    write_workbook(DRAWS, {"J189": "a", "I10": "b"}, tmp_path / "w.xlsx")
    import openpyxl
    sheet = openpyxl.load_workbook(tmp_path / "w.xlsx")["Review"]
    listed = [(sheet[f"A{FIRST_ROW + i}"].value, sheet[f"B{FIRST_ROW + i}"].value,
               sheet[f"C{FIRST_ROW + i}"].value) for i in range(3)]
    assert listed == [(c["no"], r["record"], c["code"]) for r in records for c in r["codes"]]


def test_the_full_text_survives_and_cannot_break_the_page(tmp_path: Path) -> None:
    page = packet(tmp_path)
    assert data(page)[0]["text"] == TEXT
    assert "</script><b>" not in page


def test_no_admission_or_patient_number_source_or_verdict(tmp_path: Path) -> None:
    page = packet(tmp_path)
    for secret in ("900001", "77900001", "secretmodel", "natural", "strat"):
        assert secret not in page


def test_the_file_loads_nothing_from_the_internet_and_only_the_owner_reads_it(
    tmp_path: Path
) -> None:
    page = packet(tmp_path)
    assert "default-src 'none'" in page and "://" not in page
    assert stat.S_IMODE((tmp_path / "records.html").stat().st_mode) == 0o600
