"""The final builder writes aggregates and a figure from saved tables."""
import json

import pandas as pd

from study.build_results import build, draw_figure
from tests.study.test_final import _decisions


def _tables(folder, name):
    charts = pd.DataFrame([{"chart_id": "c1", "patient_id": "c1", "edition": 2020, "characters": 9,
                            "codes": "E119 I500", "age": "65-79", "sex": "F", "race": "White"}])
    second = charts.assign(chart_id="c2", patient_id="c2")
    pd.concat([charts, second]).to_csv(folder / f"{name}_charts.csv", index=False)
    read = _decisions().assign(chart_id="c2", patient_id="c2").replace({"verdict": {"missing": "accept"}})
    pd.concat([_decisions(), read]).to_csv(folder / f"{name}_decisions.csv", index=False)


def test_build_reports_both_hypotheses_with_holm_and_no_identifiers(tmp_path):
    for name in ("mdace_dev", "mimiciv_dev"):
        _tables(tmp_path, name)
    out = tmp_path / "out"
    build(tmp_path, "dev", out, n_boot=50, seed=1)
    result = json.loads((out / "results.json").read_text())
    assert result["h1"]["gap"] == 0.5 and result["cohort"]["mdace"]["charts"] == 2
    assert result["h1"]["p_holm"] >= result["h1"]["p"]
    assert set(result["h2"]) >= {"gain", "specificity", "p", "p_holm", "supported"}
    assert not any("c1" in p.read_text() for p in out.glob("*.csv"))
    assert (out / "rates_mdace.csv").exists() and (out / "scores_mimiciv.csv").exists()


def test_figure_is_saved_as_vector_and_image(tmp_path):
    rates = pd.DataFrame({
        "kind": ["planted", "natural error, valid code"], "group": ["negated", "gemma3:27b"],
        "V1": [0.0, 0.0], "V3": [0.5, 0.3], "V4": [0.6, 0.4], "V5": [0.8, 0.5], "n": [10, 20]})
    draw_figure(rates, tmp_path / "figure1")
    assert (tmp_path / "figure1.pdf").stat().st_size > 1000
    assert (tmp_path / "figure1.png").stat().st_size > 1000


def test_plm_scores_count_every_chart_including_those_without_codes(tmp_path):
    for name in ("mdace_dev", "mimiciv_dev"):
        _tables(tmp_path, name)
    plm = _decisions().query("kind == 'natural' and verifier != 'V4'").assign(group="plm-icd")
    plm.to_csv(tmp_path / "mimiciv_plm_dev_decisions.csv", index=False)
    out = tmp_path / "out"
    build(tmp_path, "dev", out, n_boot=50, seed=1)
    scores = pd.read_csv(out / "scores_plm.csv").set_index("verifier")
    # One hit among four reference codes: c1 and c2 list two codes each, but only c1 has output.
    assert scores.loc["V0", "recall"] == 0.25 and scores.loc["V3", "kept"] == 2
