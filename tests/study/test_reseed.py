"""Tests for repeating the insertion of errors with new seeds."""
import pandas as pd
import pytest

from study.plant import PlantContext
from study.reseed import gaps_by_seed, inserted_rates
from study.trials import planted_trials
from study.verify import AcceptAll, Catalog
from tests.study.fictional import chart

CHARTS = [chart(chart_id=f"c{n}", patient_id=f"p{n}") for n in range(12)]
CONTEXT = PlantContext(pool=("I10", "K219", "N179", "J449", "I509"), phrases={}, mentions={})


def test_seeds_change_the_inserted_codes() -> None:
    first, again, other = (
        [t.target for t in planted_trials(CHARTS, CONTEXT, seed)] for seed in (42, 42, 1))
    assert first == again != other


def test_rates_leave_out_structural_errors() -> None:
    rates = inserted_rates(CHARTS, CONTEXT, 1, Catalog())
    assert set(rates.index) == {"unsupported", "specificity"}
    assert (rates == 0).all()


def test_one_row_per_seed_with_the_gap_to_natural_errors() -> None:
    table = gaps_by_seed(CHARTS, CONTEXT, 0.25, [1, 2, 3], AcceptAll())
    assert isinstance(table, pd.DataFrame) and list(table["seed"]) == [1, 2, 3]
    assert list(table["gap"]) == pytest.approx([-0.25] * 3)
