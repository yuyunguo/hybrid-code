"""Saved tables: codes, sizes, and groups, never note text."""
import pandas as pd

from study.db import connect
from study.snapshot import load_mimiciv_demographics, save_tables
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
