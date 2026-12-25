"""Join MDACE annotations to local MIMIC-III text."""
import json
from pathlib import Path
from typing import Any, Mapping, Sequence

from psycopg2.extensions import connection

from study.charts import Chart, Span
from study.icd import EDITIONS, load_edition, normalize

MIN_ALIGNED = 0.99
SEPARATOR = "\n\n=== {category} ===\n"
Admission = Mapping[str, Any]


class MisalignedEvidence(RuntimeError):
    """Evidence offsets do not fit the local note text."""


def _annotations(note: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    return [a for a in note["annotations"] if a["code_system"] == "ICD-10-CM"]


def _aligned(text: str, begin: int, end: int) -> bool:
    """Return whether a span is in range and cuts no word at either end."""
    if not 0 <= begin < end <= len(text):
        return False
    cuts_start = begin > 0 and text[begin - 1].isalnum() and text[begin].isalnum()
    cuts_end = end < len(text) and text[end - 1].isalnum() and text[end].isalnum()
    return not (cuts_start or cuts_end)


def check_alignment(admissions: Sequence[Admission], texts: Mapping[int, str]) -> float:
    """Return the share of aligned spans; stop if it is under 99%.

    MDACE publishes offsets without text, so word boundaries are the check.
    """
    results = [
        _aligned(texts[note["note_id"]], a["begin"], a["end"])
        for admission in admissions
        for note in admission["notes"]
        for a in _annotations(note)
    ]
    share = sum(results) / len(results)
    if share < MIN_ALIGNED:
        raise MisalignedEvidence(f"{sum(results)} of {len(results)} spans aligned")
    return share


def build_chart(
    admission: Admission, texts: Mapping[int, str], patient_id: str, edition: int
) -> Chart:
    """Join an admission's notes into one text and move evidence offsets to match."""
    parts: list[str] = []
    length = 0
    evidence: dict[str, list[Span]] = {}
    for note in admission["notes"]:
        header = SEPARATOR.format(category=note["category"])
        text = texts[note["note_id"]]
        start = length + len(header)
        for a in _annotations(note):
            span = (start + a["begin"], start + a["end"])
            evidence.setdefault(normalize(a["code"]), []).append(span)
        parts += [header, text]
        length = start + len(text)
    return Chart(
        chart_id=str(admission["hadm_id"]),
        patient_id=patient_id,
        text="".join(parts),
        codes=frozenset(evidence),
        evidence={code: tuple(spans) for code, spans in evidence.items()},
        editions=frozenset({edition}),
    )


def best_edition(admissions: Sequence[Admission]) -> tuple[int, float]:
    """Return the edition that validates the most MDACE codes, and its share."""
    codes = [
        normalize(a["code"])
        for admission in admissions for note in admission["notes"] for a in _annotations(note)
    ]
    shares = {
        year: sum(code in load_edition(year).billable for code in codes) / len(codes)
        for year in EDITIONS
    }
    year = max(sorted(shares), key=lambda y: shares[y])
    return year, shares[year]


def load_mdace(folder: Path, conn: connection) -> list[Chart]:
    """Load every inpatient ICD-10 chart with its local note text."""
    paths = sorted(folder.glob("data/Inpatient/ICD-10/1.0/*.json"))
    admissions = [json.loads(path.read_text(encoding="utf-8")) for path in paths]
    ids = [note["note_id"] for admission in admissions for note in admission["notes"]]
    with conn.cursor() as cur:
        cur.execute(
            "SELECT row_id, subject_id, text FROM mimiciii.noteevents WHERE row_id = ANY(%s)",
            (ids,),
        )
        rows = {row_id: (str(subject), text) for row_id, subject, text in cur}
    texts = {row_id: text for row_id, (_, text) in rows.items()}
    check_alignment(admissions, texts)
    edition, _ = best_edition(admissions)
    return [
        build_chart(a, texts, rows[a["notes"][0]["note_id"]][0], edition) for a in admissions
    ]
