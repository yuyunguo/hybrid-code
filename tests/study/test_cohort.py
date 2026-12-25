"""MIMIC-IV cohort selection."""
import pandas as pd
import pytest

from study.cohort import load_mimiciv, sample_ids

SPLITS = pd.DataFrame(
    {"_id": range(1, 11), "split": ["test"] * 6 + ["train"] * 3 + ["val"]}
)


def test_sample_uses_only_the_requested_split_and_skips_mixed_versions():
    chosen = sample_ids(SPLITS, "test", 10, seed=42, exclude={1, 2})
    assert set(chosen) == {3, 4, 5, 6}


def test_smaller_sample_is_a_prefix_of_a_larger_one():
    small = sample_ids(SPLITS, "test", 2, seed=42, exclude=set())
    assert small == sample_ids(SPLITS, "test", 5, seed=42, exclude=set())[:2]


def test_unknown_split_is_rejected():
    with pytest.raises(ValueError):
        sample_ids(SPLITS, "holdout", 2, seed=42, exclude=set())


@pytest.mark.integration
def test_development_and_test_charts_share_no_patient():
    dev = load_mimiciv("train", 20, seed=42)
    test = load_mimiciv("test", 20, seed=42)
    assert len(dev) == len(test) == 20
    assert not {c.patient_id for c in dev} & {c.patient_id for c in test}
    assert all(c.codes and c.text and c.editions for c in dev + test)
