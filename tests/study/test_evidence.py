"""Evidence search: which chart lines a reviewer sees for one code."""
import json

import pytest

from study.evidence import (
    MAX_EXCERPTS, chart_lines, excerpts, keyword_lines, model_lines, passages_found, search_items,
)
from study.ollama import ModelTimeout, Reply
from study.panel import Item
from study.trials import read_rows
from tests.study.fictional import chart

TEXT = "\n".join([
    "Chief complaint: cough", "", "Patient has pneumonia", "Denies chest pain", "Diet as usual",
    "Walks daily", "Lives alone", "Sleeps well", "Takes insulin at home", "Follow up in clinic"])


class Client:
    def __init__(self, *replies):
        self.replies, self.prompts = list(replies), []

    def chat(self, model, system, user, schema):
        self.prompts.append(user)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return Reply(reply, True, 1, 1)


def _text(spans):
    return [TEXT[b:e] for b, e in spans]


def test_lines_skip_blanks_and_keep_offsets():
    assert _text(chart_lines(TEXT))[:2] == ["Chief complaint: cough", "Patient has pneumonia"]


def test_keywords_find_official_wording_and_borrowed_wording():
    lines = _text(chart_lines(TEXT))
    found = keyword_lines(chart(text=TEXT), "J189", ())
    assert [lines[i] for i in found] == ["Patient has pneumonia"]
    borrowed = keyword_lines(chart(text=TEXT), "E119", ("insulin at home",))
    assert "Takes insulin at home" in [lines[i] for i in borrowed]


def test_model_returns_only_real_line_numbers():
    client = Client(json.dumps({"lines": [2, 2, 99, 0]}))
    assert model_lines(chart(text=TEXT), "J189", "m", client) == [1]
    assert "2| Patient has pneumonia" in client.prompts[0]


@pytest.mark.parametrize("reply", ["broken", ModelTimeout("slow")])
def test_failed_search_is_reported_not_treated_as_empty(reply):
    assert model_lines(chart(text=TEXT), "J189", "m", Client(reply)) is None


def test_long_charts_are_searched_in_parts(monkeypatch):
    monkeypatch.setattr("study.evidence.PART_CHARS", 80)
    client = Client(*[json.dumps({"lines": [n]}) for n in range(1, 10)])
    model_lines(chart(text=TEXT), "J189", "m", client)
    assert len(client.prompts) > 1
    assert "Follow up in clinic" in client.prompts[-1]
    assert "Follow up in clinic" not in client.prompts[0]


def test_excerpts_add_context_merge_and_stay_in_order():
    spans = excerpts(TEXT, [[1], [7]])
    assert _text(spans)[0].startswith("Chief complaint") and "Diet as usual" in _text(spans)[0]
    assert len(spans) == 2 and spans == sorted(spans)
    assert len(excerpts(TEXT, [[1], [2]])) == 1


def test_lines_listed_by_more_searches_are_kept_first():
    text = "\n".join(f"line {i}" for i in range(400))
    many = list(range(0, 400, 10))
    spans = excerpts(text, [many, [390]])
    assert len(spans) == MAX_EXCERPTS
    assert any("line 390" in text[b:e] for b, e in spans)


def test_a_marked_passage_counts_only_if_an_excerpt_overlaps_it():
    assert passages_found(((5, 10), (50, 60)), [(0, 8)]) == 1


def test_search_saves_line_numbers_only_and_resumes(tmp_path):
    path = tmp_path / "e.jsonl"
    client = Client(json.dumps({"lines": [2]}))
    for _ in range(2):
        search_items([Item("c1", "J189")], [chart(text=TEXT)], "m", client, path)
    assert read_rows(path) == [{"model": "m", "chart_id": "c1", "code": "J189", "lines": [1]}]
