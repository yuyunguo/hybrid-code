"""Tests for the circular-versus-independent comparison of inserted classes. All codes are fictional."""
import numpy as np
import pandas as pd
import pytest

from study.circularity import CIRCULAR, INDEPENDENT, class_table, every_verdict


def codes() -> pd.DataFrame:
    """Return a saved table with 6 patients: 2 planted codes per class and 2 natural errors per generator."""
    rows = []
    for n in range(6):
        base = dict(patient_id=f"p{n}", chart_id=f"c{n}", correct=False, valid=True)
        for cls in (*CIRCULAR, *INDEPENDENT):
            for k in range(2):
                # Every verifier rejects the circular classes and lets the independent class through.
                rows.append({**base, "kind": "planted", "group": cls, "code": f"{cls[:3]}{k}",
                             **{v: cls in CIRCULAR for v in ("V2", "V3", "V3c", "V4c")}})
        for gen in ("m1", "m2"):
            for k in range(2):
                rows.append({**base, "kind": "natural", "group": gen, "code": f"{gen}{k}",
                             **{v: False for v in ("V2", "V3", "V3c", "V4c")}})
    return pd.DataFrame(rows)


def judged(codes: pd.DataFrame) -> pd.DataFrame:
    """Return both judges' verdicts on every list, as `by_judge` writes them."""
    part = codes[codes["kind"].isin(["planted", "natural"])]
    return pd.concat([part[["chart_id", "kind", "group", "code"]].assign(
        judge=judge, verdict=np.where(part["group"].isin(CIRCULAR), "reject", "accept"))
        for judge in ("gemma3:27b", "gpt-oss:20b")], ignore_index=True)


def test_every_verdict_has_one_row_per_code_and_verifier() -> None:
    table = codes()
    long = every_verdict(table, table, judged(table))
    assert sorted(long["verifier"].unique()) == ["V2", "V3", "V3c", "V4:gemma3:27b", "V4:gpt-oss:20b", "V4c"]
    assert len(long) == 6 * 6 * (8 + 4) and long["rejected"].dtype == bool
    assert "verdict" not in long and long["patient_id"].notna().all()


def test_class_table_separates_circular_from_independent_classes() -> None:
    table = codes()
    long = every_verdict(table, table, judged(table))
    found = class_table(long, 100, 42).set_index("verifier")
    assert list(found.index) == ["V2", "V3", "V3c", "V4:gemma3:27b", "V4:gpt-oss:20b", "V4c"]
    assert found.loc["V3", "unsupported"] == 1.0 and found.loc["V3", "specificity"] == 0.0
    assert found.loc["V3", "natural"] == 0.0 and found.loc["V3", "natural_n"] == 24
    assert found.loc["V3", "circular_gap"] == pytest.approx(1.0) and found.loc["V3", "independent_gap"] == 0.0
    # Independent minus circular: the independent class is rejected 100 points less, CI at the bound.
    assert found.loc["V3", "contrast_gap"] == pytest.approx(-1.0)
    assert found.loc["V3", "contrast_lo"] <= found.loc["V3", "contrast_gap"] <= found.loc["V3", "contrast_hi"]
    assert found.loc["V4:gpt-oss:20b", "circular_gap"] == pytest.approx(1.0)


def test_the_independent_class_is_the_one_no_verifier_rule_resolves() -> None:
    assert set(CIRCULAR) | set(INDEPENDENT) == {"unsupported", "negated", "historical", "specificity"}
    assert not set(CIRCULAR) & set(INDEPENDENT)
