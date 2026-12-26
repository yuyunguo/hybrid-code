"""Joining the three searches, and testing them against human-marked passages."""
import pytest

from study.panel import Item
from study.review import SearchNotGoodEnough
from study.review_setup import MissingSearch, all_searches, check_search
from tests.study.fictional import chart

TEXT = "Chief complaint: cough\nPatient has pneumonia\nDiet as usual\nWalks\nSleeps\nGlucose pill"
ROWS = [{"model": m, "chart_id": "c1", "code": "J189", "lines": lines}
        for m, lines in (("a", [1]), ("b", None))]


def _chart(evidence=None, **kwargs):
    made = chart(text=TEXT, **kwargs)
    object.__setattr__(made, "evidence", evidence or {})
    return made


def test_borrowed_wording_never_comes_from_the_same_patient():
    begin = TEXT.index("Glucose pill")
    own = _chart({"E119": ((begin, begin + 12),)})
    other = _chart({"E119": ((begin, begin + 12),)}, chart_id="c2", patient_id="p2")
    rows = [{"model": "a", "chart_id": "c1", "code": "E119", "lines": []}]
    item = Item("c1", "E119")
    assert all_searches([item], [own], [own], rows, ["a"])[("c1", "E119")] == [[], []]
    assert all_searches([item], [own], [own, other], rows, ["a"])[("c1", "E119")] == [[5], []]


def test_a_failed_model_reply_leaves_the_other_searches_in_place():
    found = all_searches([Item("c1", "J189")], [_chart()], [], ROWS, ["a", "b"])
    assert found[("c1", "J189")] == [[1], [1], []]


def test_a_search_that_never_ran_stops_the_review():
    with pytest.raises(MissingSearch):
        all_searches([Item("c1", "J189")], [_chart()], [], ROWS, ["a", "b", "c"])


def test_search_is_checked_against_the_marked_passages():
    begin = TEXT.index("pneumonia")
    good, bad = (begin, begin + 9), (len(TEXT) - 3, len(TEXT))
    searches = {("c1", "J189"): [[0]]}
    assert check_search([Item("c1", "J189")], [_chart({"J189": (good,)})], searches) == (1, 1)
    with pytest.raises(SearchNotGoodEnough):
        check_search([Item("c1", "J189")], [_chart({"J189": (good, bad)})], searches)
