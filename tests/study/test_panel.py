"""The LLM panel: blinded, independent judgments of single codes."""
import json

import pytest

from study.generate import GENERATORS
from study.mentions import LABELER
from study.ollama import ModelTimeout, Reply
from study.panel import PANEL, Item, choose_items, cohen_kappa, judge_items, outcome
from study.trials import Trial, read_rows
from tests.study.fictional import chart


class Client:
    def __init__(self, reply):
        self.reply, self.prompts = reply, []

    def chat(self, model, system, user, schema):
        self.prompts.append(system + user)
        if isinstance(self.reply, Exception):
            raise self.reply
        return Reply(self.reply, True, 1, 1)


def _answer(verdict):
    return json.dumps({"reason": "Has pneumonia.", "verdict": verdict})


def test_panel_models_have_no_other_role():
    assert len(PANEL) >= 2 and not set(PANEL) & {*GENERATORS, LABELER}


def test_items_cover_all_real_code_plants_and_a_sample_of_other_codes():
    charts = [chart(codes=("J189", "E119", "I10", "N179", "K3580", "R079"))]
    trials = [
        Trial("c1", "planted", "negated", ("J189", "R0789"), "R0789"),
        Trial("c1", "planted", "nonexistent", ("J189", "J18Z"), "J18Z"),
        Trial("c1", "natural", "m", ("J189", "Q9999", "I2510", "I480", "E785", "M109")),
    ]
    items = choose_items(charts, trials, references=4, naturals=2, seed=42)
    codes = [item.code for item in items]
    assert len(codes) == len(set(codes)) == 7
    assert "R0789" in codes and "J18Z" not in codes and "Q9999" not in codes
    assert len(set(codes) & charts[0].codes) == 4
    assert items == choose_items(charts, trials, references=4, naturals=2, seed=42)


def test_panel_sees_one_code_and_nothing_about_its_source(tmp_path):
    client, path = Client(_answer("incorrect")), tmp_path / "p.jsonl"
    items = [Item("c1", "R079"), Item("c1", "I10")]
    for _ in range(2):  # A second run must not judge again.
        judge_items(items, [chart()], "m", client, path)
    assert len(client.prompts) == 2
    assert "R079" in client.prompts[0] and "I10" not in client.prompts[0]
    assert not any(w in client.prompts[0].lower() for w in ("planted", "proposed", "verifier"))
    rows = read_rows(path)
    assert rows[0] == {"model": "m", "chart_id": "c1", "code": "R079", "verdict": "incorrect"}
    assert "pneumonia" not in path.read_text()


@pytest.mark.parametrize("reply", ["broken", _answer("perhaps"), ModelTimeout("slow")])
def test_an_unusable_reply_is_missing(tmp_path, reply):
    path = tmp_path / "p.jsonl"
    judge_items([Item("c1", "I10")], [chart()], "m", Client(reply), path)
    assert read_rows(path)[0]["verdict"] == "missing"


def test_disagreement_is_unresolved():
    assert outcome(["incorrect", "incorrect"]) == "incorrect"
    assert outcome(["correct", "correct"]) == "correct"
    assert outcome(["correct", "incorrect"]) == "unresolved"
    assert outcome(["incorrect", "missing"]) == "unresolved"
    assert outcome(["unsure", "unsure"]) == "unresolved"


def test_kappa_corrects_for_chance():
    assert cohen_kappa(["a", "b"], ["a", "b"]) == 1.0
    assert cohen_kappa(["a", "a", "b", "b"], ["a", "b", "a", "b"]) == 0.0
