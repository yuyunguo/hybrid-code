"""PLM-ICD comparison: saved apart from the LLM generators, rules only."""
from study.generate import Generation
from study.plm_run import FOLDER, VERIFIERS, propose
from study.run import CONFIG
from study.trials import read_rows
from tests.study.fictional import chart


class Model:
    def __init__(self):
        self.seen = []

    def generate(self, c):
        self.seen.append(c.chart_id)
        return Generation(["J189", "I10"], "ok", False, "digest")


def test_each_chart_is_coded_once(tmp_path):
    model, path = Model(), tmp_path / "plm.jsonl"
    charts = [chart(chart_id="a"), chart(chart_id="b")]
    propose(charts[:1], model, path)
    propose(charts, model, path)
    assert model.seen == ["a", "b"]
    rows = read_rows(path)
    assert [r["chart_id"] for r in rows] == ["a", "b"]
    assert rows[0]["codes"] == ["J189", "I10"] and rows[0]["model"] == "plm-icd"
    assert "pneumonia" not in path.read_text().lower()


def test_output_stays_out_of_the_main_run():
    assert FOLDER not in (CONFIG.data_dir / "generations", CONFIG.data_dir / "decisions")
    assert VERIFIERS == ("V0", "V1", "V3")
