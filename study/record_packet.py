"""One offline web page with the second reviewer's records. It holds MIMIC-III text.

Only a person with approved access to MIMIC-III may receive it. Admission numbers are
replaced by the neutral numbers used in the workbook.
"""
import json
import os
from pathlib import Path
from typing import Any, Sequence

from study.confirm_review import ConfirmQuestion
from study.second_review import record_numbers

TEMPLATE = Path(__file__).with_name("record_packet.html")


def write_packet(questions: Sequence[ConfirmQuestion], path: Path) -> None:
    """Write the records with their codes, passages, and sibling codes. Owner-only file."""
    numbers = record_numbers(q.chart_id for q in questions)
    records: dict[str, dict[str, Any]] = {}
    for question in questions:
        record = records.setdefault(question.chart_id, {
            "record": numbers[question.chart_id], "text": question.text, "codes": []})
        shown = question.public()
        record["codes"].append({
            "no": question.number, "code": shown["code"], "title": shown["title"],
            "siblings": shown["siblings"], "spans": question.spans})
    data = json.dumps(list(records.values())).replace("<", "\\u003c")
    page = TEMPLATE.read_text(encoding="utf-8").replace("RECORD_DATA", data)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)
    with open(os.open(path, os.O_CREAT | os.O_WRONLY, 0o600), "w", encoding="utf-8") as out:
        out.write(page)
