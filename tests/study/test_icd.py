"""ICD-10-CM editions, validity, and Excludes1 rules."""
import pytest

from study.icd import (
    conflicts, editions_for, excludes1, is_valid, load_edition, normalize, parse_targets,
)
from study.config import StudyConfig

ALL = set(range(2016, 2024))
has_files = pytest.mark.skipif(
    not (StudyConfig().data_dir / "icd/raw/2023/order.txt").exists(),
    reason="CDC files not downloaded",
)


def test_normalize_ignores_dot_case_and_space():
    assert normalize(" e11.9 ") == normalize("E119") == "E119"


def test_window_maps_to_every_overlapping_fiscal_year():
    # Shifted 2180 is anchored to 2014-2016; two years later is 2016-2018.
    assert editions_for(2180, "2014 - 2016", 2182) == {2016, 2017, 2018, 2019}


def test_window_is_clipped_to_available_editions():
    assert editions_for(2180, "2020 - 2022", 2182) == {2022, 2023}


def test_window_before_icd10_returns_all_editions(caplog):
    assert editions_for(2180, "2008 - 2010", 2180) == ALL
    assert "no overlapping edition" in caplog.text.lower()


@pytest.mark.parametrize("note,expected", [
    ("cholera (A00.-)", [("A00", "A00")]),
    ("neoplasm (C43.2-,C44.2-)", [("C432", "C432"), ("C442", "C442")]),
    ("infection (A04.0-A04.4)", [("A040", "A044")]),
    ("lymphoma (C82-C85)", [("C82", "C85")]),
    ("sequelae (of) stroke (I69.-, Z86.73)", [("I69", "I69"), ("Z8673", "Z8673")]),
])
def test_exclusion_targets_are_parsed(note, expected):
    assert parse_targets(note) == expected


@pytest.mark.parametrize("note", [
    "confirmed infection - code to infection",
    "poisoning (T36-T50 with final character 5)",
    "malignant neoplasm of cartilage (of):",
])
def test_unclear_exclusion_note_is_not_guessed(note):
    assert parse_targets(note) == []


@has_files
def test_header_is_not_billable():
    assert is_valid("E11.9", {2020})
    assert not is_valid("E11", {2020})
    assert not is_valid("Z99.999", ALL)


@has_files
def test_code_valid_in_any_plausible_edition_is_valid():
    # I21.A1 was introduced in fiscal year 2018.
    assert not is_valid("I21.A1", {2016, 2017})
    assert is_valid("I21.A1", {2017, 2018})


@has_files
def test_parent_exclusion_applies_to_children():
    # The Excludes1 note sits on category E11 and lists E10.-.
    assert "E109" in excludes1("E11.65", 2020)
    assert "E1165" not in excludes1("E11.65", 2020)


@has_files
def test_exclusion_range_expands_to_billable_codes():
    # The I10 note lists hypertensive disease complicating pregnancy (O10-O11, O13-O16).
    excluded = excludes1("I10", 2020)
    assert {"O10011", "O1500"} <= excluded
    assert not any(code.startswith("O12") for code in excluded)


@has_files
def test_conflict_is_symmetric():
    assert conflicts("E11.9", "E10.9", 2020) and conflicts("E10.9", "E11.9", 2020)
    assert not conflicts("E11.9", "I10", 2020)


@has_files
@pytest.mark.parametrize("year", sorted(ALL))
def test_every_edition_loads_completely(year):
    edition = load_edition(year)
    assert 69_000 < len(edition.billable) < 75_000
    assert edition.parsed_notes / edition.total_notes > 0.9
