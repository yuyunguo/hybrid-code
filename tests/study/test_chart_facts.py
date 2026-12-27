"""Chart facts for the tables: groups and sizes, never note text."""
import pytest

from study.chart_facts import age_group, chart_facts, race_group
from tests.study.fictional import chart


@pytest.mark.parametrize("raw,expected", [
    ("WHITE - RUSSIAN", "White"), ("PORTUGUESE", "White"), ("BLACK/HAITIAN", "Black"),
    ("HISPANIC/LATINO - CUBAN", "Hispanic or Latino"), ("SOUTH AMERICAN", "Hispanic or Latino"),
    ("ASIAN - THAI", "Asian"), ("MIDDLE EASTERN", "Other"), ("MULTI RACE ETHNICITY", "Other"),
    ("AMERICAN INDIAN/ALASKA NATIVE", "Other"), ("UNABLE TO OBTAIN", "Unknown"),
    ("UNKNOWN/NOT SPECIFIED", "Unknown"), ("PATIENT DECLINED TO ANSWER", "Unknown"),
    (None, "Unknown"),
])
def test_race_and_ethnicity_groups(raw, expected):
    assert race_group(raw) == expected


def test_age_groups_handle_shifted_birth_dates():
    assert [age_group(a) for a in (17, 18, 44, 45, 64, 65, 79, 80, 300)] == [
        "<18", "18-44", "18-44", "45-64", "45-64", "65-79", "65-79", "80+", "80+"]


def test_facts_hold_codes_and_sizes_but_no_text():
    c = chart()
    facts = chart_facts([c], {c.chart_id: (70, "F", "ASIAN")})
    row = facts.iloc[0]
    assert (row["age"], row["sex"], row["race"]) == ("65-79", "F", "Asian")
    assert row["characters"] == len(c.text) and row["codes"] == " ".join(sorted(c.codes))
    assert "text" not in facts and "pneumonia" not in facts.to_csv().lower()


def test_a_chart_without_demographics_stops_the_run():
    with pytest.raises(KeyError):
        chart_facts([chart()], {})
