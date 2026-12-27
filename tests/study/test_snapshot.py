"""Saved tables: codes, sizes, and groups, never note text."""
import json

import pandas as pd

from study.db import connect
from study.snapshot import load_mimiciv_demographics, save_plm, save_tables
from tests.study.fictional import chart


def test_saved_tables_hold_no_text(tmp_path):
    decisions = pd.DataFrame([
        {"verifier": "V0", "patient_id": "p1", "chart_id": "c1", "kind": "natural", "group": "m",
         "code": code, "verdict": "accept", "layer": "none", "score": None, "correct": False}
        for code in ("J189", "Q9999")])
    save_tables([chart()], {"c1": (70, "F", "WHITE")}, decisions, tmp_path, "x_test")
    charts = pd.read_csv(tmp_path / "x_test_charts.csv")
    saved = pd.read_csv(tmp_path / "x_test_decisions.csv")
    assert charts.loc[0, "race"] == "White" and saved["valid"].tolist() == [True, False]
    text = "".join(p.read_text() for p in tmp_path.iterdir()).lower()
    assert "pneumonia" not in text and "appendicitis" not in text


def test_mimiciv_query_matches_the_database():
    conn = connect("mimiciv")
    try:
        assert load_mimiciv_demographics([chart(chart_id="-1")], conn) == {}
    finally:
        conn.close()


def test_plm_decisions_are_saved_beside_the_main_ones(tmp_path):
    row = {"verifier": "V0", "chart_id": "c1", "kind": "natural", "group": "plm-icd",
           "target": None, "decisions": [["J189", "accept", "none", None]]}
    source = tmp_path / "decisions.jsonl"
    source.write_text(json.dumps(row) + "\n")
    save_plm([chart()], source, tmp_path, "test")
    saved = pd.read_csv(tmp_path / "mimiciv_plm_test_decisions.csv")
    assert saved.loc[0, "correct"] and saved.loc[0, "valid"]
