"""The blinded sample a physician reviews."""
from study.review_sample import (
    PHYSICIAN_COUNTS, ReviewItem, SourceCounts, choose_review, physician_share,
    search_list, with_coded)
from study.panel import Item
from study.trials import Trial
from tests.study.fictional import chart

COUNTS = SourceCounts(planted=2, natural=2, coded=1)


def _setup():
    charts = [chart(chart_id=f"c{i}", patient_id=f"p{i}") for i in range(6)]
    trials = []
    for c in charts:
        trials += [
            Trial(c.chart_id, "planted", "negated", ("E119", "J189", "R079"), "R079"),
            Trial(c.chart_id, "planted", "specificity", ("E118", "J189"), "E118"),
            Trial(c.chart_id, "planted", "excludes1", ("E109", "E119", "J189"), "E109"),
            Trial(c.chart_id, "natural", "m1", ("J189", "J188", "Q9999", "I10")),
            Trial(c.chart_id, "natural", "m2", ("I10", "N179")),
        ]
    return charts, trials


def test_sample_has_the_planned_size_and_no_repeats():
    charts, trials = _setup()
    items = choose_review(charts, trials, COUNTS, seed=42)
    groups = [item.group for item in items]
    assert {g: groups.count(g) for g in set(groups)} == {
        "negated": 2, "specificity": 2, "m1": 2, "m2": 2, "coded": 1}
    assert len({(i.chart_id, i.code) for i in items}) == len(items) == 9
    assert [i.item_id for i in items] == list(range(1, 10))
    assert items == choose_review(charts, trials, COUNTS, seed=42)
    assert not {i.code for i in items} & {"Q9999", "E109"}


def test_codes_that_differ_in_detail_are_paired_whatever_their_source():
    charts, trials = _setup()
    many = SourceCounts(planted=6, natural=6, coded=0)
    pairs = {(i.group, i.code): i.rival for i in choose_review(charts, trials, many, seed=42)}
    assert pairs[("specificity", "E118")] == "E119"
    assert pairs[("m1", "J188")] == "J189"
    assert pairs[("negated", "R079")] is None
    assert all(rival is None for (_, code), rival in pairs.items() if code in {"I10", "N179"})


def test_what_the_reviewer_sees_never_reveals_the_source():
    item = ReviewItem(7, "c1", "E118", "planted", "specificity", "E119", swapped=True)
    assert item.shown() == ("E119", "E118")
    single = ReviewItem(8, "c1", "I10", "natural", "m1", None, swapped=True)
    assert single.shown() == ("I10",)


def test_both_codes_of_a_pair_are_searched_once():
    item = ReviewItem(7, "c1", "E118", "planted", "specificity", "E119", swapped=False)
    listed = [(i.chart_id, i.code) for i in search_list([item, item])]
    assert listed == [("c1", "E118"), ("c1", "E119")]


def test_physician_judges_a_random_part_of_each_group():
    charts, trials = _setup()
    items = choose_review(charts, trials, SourceCounts(planted=4, natural=4, coded=4), seed=42)
    part = physician_share(items, SourceCounts(planted=1, natural=2, coded=3), seed=42)
    groups = [item.group for item in part]
    assert {g: groups.count(g) for g in set(groups)} == {
        "negated": 1, "specificity": 1, "m1": 2, "m2": 2, "coded": 3}
    assert [i.item_id for i in part] == list(range(1, 10))
    seen = {(i.chart_id, i.code, i.shown()) for i in items}
    assert all((i.chart_id, i.code, i.shown()) in seen for i in part)
    assert PHYSICIAN_COUNTS == SourceCounts(planted=8, natural=10, coded=8)


def test_human_assigned_codes_are_added_once_as_single_questions():
    first = ReviewItem(1, "c1", "I10", "coded", "coded", None, False)
    more = with_coded([first], [Item("c1", "I10"), Item("c1", "J189")])
    assert more == [first, ReviewItem(2, "c1", "J189", "coded", "coded", None, False)]
