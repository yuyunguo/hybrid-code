"""Labeled mentions of conditions, used to place denied and past errors."""
import json

from study.mentions import find_candidates, label_mentions, phrases_by_code
from study.ollama import Reply
from study.plant import Mention
from tests.study.fictional import TEXT, chart
from study.charts import Chart


def _annotated(chart_id, phrase, code):
    text = f"Note says {phrase} today."
    start = text.index(phrase)
    spans = {code: ((start, start + len(phrase)),)}
    return Chart(chart_id, chart_id, text, frozenset({code}), spans, frozenset({2020}))


OTHERS = [_annotated("o1", "chest pain", "R079"), _annotated("o2", "Appendicitis", "K3580"),
          _annotated("o3", "ho", "Z8673")]


def test_phrases_come_from_annotated_spans_and_skip_tiny_ones():
    assert phrases_by_code(OTHERS) == {"R079": ("chest pain",), "K3580": ("appendicitis",)}


def test_candidates_use_only_wording_from_other_patients():
    own = _annotated("p1", "chest pain", "R079")
    assert find_candidates(own, [own], limit=5, seed=1) == []
    codes = {c.code for c in find_candidates(chart(), OTHERS, limit=5, seed=1)}
    assert codes == {"R079", "K3580"}


def test_candidates_skip_categories_already_coded():
    coded = chart(codes=("R0789",))
    assert {c.code for c in find_candidates(coded, OTHERS, limit=5, seed=1)} == {"K3580"}


def test_labels_attach_by_number_and_unknown_ones_are_dropped():
    class Client:
        def chat(self, model, system, user, schema):
            assert "chest pain" in user
            return Reply(json.dumps({"labels": [
                {"id": 1, "label": "denied"}, {"id": 2, "label": "past"},
                {"id": 9, "label": "past"}]}), True, 1, 1)

    candidates = find_candidates(chart(), OTHERS, limit=5, seed=1)
    mentions = label_mentions(chart(), candidates, "m", Client())
    assert mentions == (Mention(candidates[0].code, "denied"), Mention(candidates[1].code, "past"))
    assert TEXT[candidates[0].begin:candidates[0].end].lower() in {"chest pain", "appendicitis"}


def test_a_failed_reply_is_retried_in_halves_so_one_bad_mention_costs_only_itself():
    """A reply that fails for the whole list must not drop every label in the chart."""
    class Client:
        def chat(self, model, system, user, schema):
            if "[[appendicitis]]" in user.lower():
                return Reply('{"labels": [', False, 1, 1)
            return Reply(json.dumps({"labels": [{"id": 1, "label": "denied"}]}), True, 1, 1)

    candidates = find_candidates(chart(), OTHERS, limit=5, seed=1)
    mentions = label_mentions(chart(), candidates, "m", Client())
    assert mentions == (Mention("R079", "denied"),)


def test_the_reply_format_requires_one_label_per_mention():
    """phi4 answered some charts with a valid but empty list."""
    seen = []

    class Client:
        def chat(self, model, system, user, schema):
            seen.append(schema["properties"]["labels"])
            return Reply('{"labels": []}', True, 1, 1)

    candidates = find_candidates(chart(), OTHERS, limit=5, seed=1)
    assert label_mentions(chart(), candidates, "m", Client()) == ()
    assert [(s["minItems"], s["maxItems"]) for s in seen] == [(2, 2), (1, 1), (1, 1)]
