"""A second look at inserted codes: is any of them supported by the record after all?"""
import json

from study.charts import Chart
from study.ollama import Reply
from study.recheck import all_places, every_phrase, recheck_mentions, wording_found
from tests.study.fictional import chart


def _annotated(name, phrase, code):
    text = f"Note says {phrase} today."
    start = text.index(phrase)
    return Chart(name, name, text, frozenset({code}),
                 {code: ((start, start + len(phrase)),)}, frozenset({2020}))


OTHERS = [_annotated("o1", "chest pain", "R079"), _annotated("o2", "CAD", "I2510")]


class Labels:
    def __init__(self, *labels):
        self.labels = labels

    def chat(self, model, system, user, schema):
        rows = [{"id": i, "label": label} for i, label in enumerate(self.labels, start=1)]
        return Reply(json.dumps({"labels": rows}), True, 1, 1)


def test_short_annotated_wording_is_kept():
    assert every_phrase(OTHERS)["I2510"] == {"cad"}


def test_wording_is_found_across_a_line_break_and_as_whole_words_only():
    assert wording_found("Reports chest\n pain.", {"chest pain"})
    assert wording_found("Hx of CAD.", {"cad"})
    assert not wording_found("A cadaver graft.", {"cad"})


def test_every_mention_of_the_category_is_a_place():
    record = chart(text="Denies chest pain. Day 2: chest pain again.")
    assert len(all_places(record, "R0789", OTHERS)) == 2
    assert all_places(record, "I2510", OTHERS) == []


def test_all_mentions_of_an_inserted_code_are_counted_by_label():
    record = chart(text="Denies chest pain. Day 2: chest pain again.")
    found = recheck_mentions(record, "R079", OTHERS, "m", Labels("denied", "current"), 25)
    assert found == {"denied": 1, "past": 0, "current": 1, "unclear": 0, "unlabeled": 0}
