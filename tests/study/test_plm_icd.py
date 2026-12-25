"""Published PLM-ICD classifier: text preparation and code filtering."""
import pytest

from study.cohort import load_mimiciv
from study.plm_icd import CHECKPOINT, PlmIcd, prepare, to_diagnosis_codes


def test_text_is_prepared_as_in_the_published_pipeline():
    assert prepare("Pt. on 40 mg\nLasix; EF 55 %") == "pt on mg lasix ef"


def test_long_notes_are_cut_at_4000_words():
    assert len(prepare("word " * 5_000).split()) == 4_000


def test_only_diagnosis_codes_are_kept():
    assert to_diagnosis_codes(["E11.9", "0BH17EZ", "5A1955Z", "I10"]) == ["E119", "I10"]


@pytest.mark.slow
@pytest.mark.skipif(not CHECKPOINT.exists(), reason="weights not downloaded")
def test_published_weights_reach_expected_accuracy_on_validation_charts():
    """Micro-F1 was 0.56 on 150 validation charts; a broken port scores near zero."""
    model, hits, proposed, actual = PlmIcd(), 0, 0, 0
    for item in load_mimiciv("val", 40, seed=42):
        codes = set(model.generate(item).codes)
        hits += len(codes & item.codes)
        proposed += len(codes)
        actual += len(item.codes)
    assert 2 * hits / (proposed + actual) > 0.48
