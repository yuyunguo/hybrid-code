"""Planted errors change one code and depend on no verifier."""
import ast
import re
from pathlib import Path

import numpy as np
import pytest

import study.plant
from study.icd import EDITIONS, conflicts, is_valid
from study.plant import ERROR_CLASSES, Mention, PlantContext, plant
from tests.study.fictional import chart

CONTEXT = PlantContext(
    pool=("I10", "E109", "N179", "E119", "J189", "K3580", "R079"),
    phrases={"N179": ("acute kidney injury",), "I10": ("cough",)},
    mentions={"c1": (Mention("R079", "denied"), Mention("K3580", "past"))},
)


def _plant(name, **kwargs):
    return plant(chart(**kwargs), name, np.random.default_rng(1), CONTEXT)


@pytest.mark.parametrize("name", ERROR_CLASSES)
def test_exactly_one_new_code_that_the_reference_lacks(name):
    planted = _plant(name)
    assert planted.code not in planted.chart.codes
    kept = planted.codes - {planted.code}
    assert len(planted.chart.codes - kept) == (1 if name == "specificity" else 0)
    assert kept <= planted.chart.codes


def test_nonexistent_code_is_absent_from_every_edition_but_well_formed():
    code = _plant("nonexistent").code
    assert not is_valid(code, set(EDITIONS))
    assert re.fullmatch(r"[A-Z]\d[0-9A-Z]{1,5}", code)


def test_excludes1_plant_conflicts_with_the_chart():
    planted = _plant("excludes1")
    assert any(conflicts(planted.code, code, 2020) for code in planted.chart.codes)


def test_excludes1_skips_charts_that_already_conflict():
    assert _plant("excludes1", codes=("E119", "E109")) is None


def test_wrong_specificity_is_a_valid_sibling():
    planted = _plant("specificity")
    removed, = planted.chart.codes - planted.codes
    assert planted.code[:-1] == removed[:-1] and is_valid(planted.code, {2020})


def test_denied_and_past_conditions_come_from_labeled_mentions():
    assert _plant("negated").code == "R079"
    assert _plant("historical").code == "K3580"


def test_no_site_returns_none():
    assert _plant("negated", chart_id="other") is None


@pytest.mark.parametrize("seed", range(20))
def test_unsupported_code_has_no_phrase_in_the_chart_and_no_conflict(seed):
    planted = plant(chart(), "unsupported", np.random.default_rng(seed), CONTEXT)
    # I10 has a phrase in the text; E109 conflicts with E119.
    assert planted.code not in {"I10", "E109"}


def test_planting_code_imports_no_verifier():
    tree = ast.parse(Path(study.plant.__file__).read_text())
    names = [a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names]
    names += [n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
    assert not [name for name in names if "verify" in name]
