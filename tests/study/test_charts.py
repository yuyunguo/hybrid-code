"""Charts and patient-level splits."""
import pytest

from study.charts import Chart, split
from study.mdace import MisalignedEvidence, build_chart, check_alignment
from tests.study.fictional import TEXT, chart


def test_printing_a_chart_never_shows_its_text():
    assert "pneumonia" not in repr(chart()) and "p1" not in repr(chart())


def test_split_assigns_each_patient_once_and_is_repeatable():
    patients = ["a", "a", "b", "c", "d", "e"]
    first = split(patients, n_dev=2, seed=42)
    assert sorted(first) == ["a", "b", "c", "d", "e"]
    assert sum(part == "dev" for part in first.values()) == 2
    assert first == split(list(reversed(patients)), n_dev=2, seed=42)


def _admission(begin, end):
    span = {"begin": begin, "end": end, "code": "J18.9", "code_system": "ICD-10-CM"}
    procedure = {"begin": 0, "end": 5, "code": "0BH17EZ", "code_system": "ICD-10-PCS"}
    return {"hadm_id": 1, "notes": [
        {"note_id": 10, "category": "Physician", "annotations": []},
        {"note_id": 11, "category": "Discharge summary", "annotations": [span, procedure]},
    ]}


def test_mdace_chart_keeps_diagnosis_codes_and_moves_offsets():
    begin = TEXT.index("pneumonia")
    built = build_chart(_admission(begin, begin + 9), {10: "First note.", 11: TEXT}, "p", 2020)
    assert isinstance(built, Chart) and built.codes == {"J189"}
    (low, high), = built.evidence["J189"]
    assert built.text[low:high] == "pneumonia"


def test_misaligned_evidence_stops_the_run():
    begin = TEXT.index("pneumonia") + 2
    with pytest.raises(MisalignedEvidence, match="0 of 1"):
        check_alignment([_admission(begin, begin + 9)], {10: "First note.", 11: TEXT})
