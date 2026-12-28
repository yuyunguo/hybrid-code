"""Tests for drawing the codes a physician confirms."""
import pandas as pd

from study.confirm_sample import Planned, draw_sample

SMALL = Planned(planted=2, natural=3, reference=4)


def table(n_charts: int = 30) -> pd.DataFrame:
    """Return fictional judged codes: one per chart, group, and verdict."""
    rows = []
    for n in range(n_charts):
        base = {"chart_id": f"c{n}", "patient_id": f"p{n}", "valid": True}
        for rejected in (True, False):
            for group in ("negated", "unsupported"):
                rows.append({**base, "kind": "planted", "group": group, "correct": False,
                             "code": f"A{group[0]}{int(rejected)}", "V3": rejected})
            for group in ("m1", "m2"):
                rows.append({**base, "kind": "natural", "group": group, "correct": False,
                             "code": f"B{group}{int(rejected)}", "V3": rejected})
        rows.append({**base, "kind": "reference", "group": "reference", "correct": True,
                     "code": "R1", "V3": False})
        rows.append({**base, "kind": "planted", "group": "nonexistent", "correct": False,
                     "code": "XXX", "V3": True})
        rows.append({**base, "kind": "natural", "group": "m1", "correct": False, "valid": False,
                     "code": "YYY", "V3": True})
    return pd.DataFrame(rows)


def per_stratum(draws: list) -> pd.Series:
    return pd.Series([s for draw in draws for s in draw.strata]).value_counts()


def test_each_stratum_gives_the_planned_number() -> None:
    counts = per_stratum(draw_sample(table(), 20, SMALL, 1))
    by_kind = {kind: {n for s, n in counts.items() if s.kind == kind}
               for kind in ("planted", "natural", "reference")}
    assert by_kind == {"planted": {2}, "natural": {3}, "reference": {4}}
    assert len(counts) == 4 + 4 + 1


def test_structural_and_invalid_codes_are_never_drawn() -> None:
    codes = {draw.code for draw in draw_sample(table(), 30, Planned(50, 50, 50), 1)}
    assert not codes & {"XXX", "YYY"}


def test_only_the_chosen_number_of_records_is_used() -> None:
    draws = draw_sample(table(), 5, Planned(50, 50, 50), 1)
    assert len({draw.chart_id for draw in draws}) == 5


def test_a_short_stratum_gives_all_its_codes() -> None:
    assert set(per_stratum(draw_sample(table(), 5, Planned(50, 50, 50), 1))) == {5}


def test_the_same_seed_gives_the_same_draw() -> None:
    assert draw_sample(table(), 20, SMALL, 1) == draw_sample(table(), 20, SMALL, 1)
    assert draw_sample(table(), 20, SMALL, 1) != draw_sample(table(), 20, SMALL, 2)


def test_a_code_drawn_twice_is_asked_once_and_counts_twice() -> None:
    codes = table(3)
    codes.loc[codes["group"].isin(["m1", "m2"]) & codes["valid"], "code"] = "SAME"
    codes = codes.drop_duplicates(["chart_id", "kind", "group", "code"])
    same = [d for d in draw_sample(codes, 3, Planned(9, 9, 9), 1) if d.code == "SAME"]
    assert len(same) == 3
    assert all({s.group for s in draw.strata} == {"m1", "m2"} for draw in same)


def test_codes_of_one_record_stay_together() -> None:
    order = [draw.chart_id for draw in draw_sample(table(), 20, SMALL, 1)]
    changes = sum(a != b for a, b in zip(order, order[1:]))
    assert changes == len(set(order)) - 1
