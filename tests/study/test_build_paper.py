"""The manuscript folder gets every number and table from saved results."""
import re

from study.build_paper import build_paper, latex_table, percent
from study.paper_post_hoc import POST_HOC_ROWS, post_hoc_parts
from study.build_results import build
from tests.study.test_build_results import _tables


def test_percent_shows_interval_when_given():
    assert percent(0.473) == "47.3"
    assert percent(0.5, 0.4, 0.61) == "50.0 (40.0--61.0)"
    assert percent(-0.099) == "$-$9.9"


def test_table_has_header_rule_and_rows():
    text = latex_table(["Class", "n"], [["Negated", "10"]])
    assert "Class & n \\\\" in text and "Negated & 10 \\\\" in text


def test_paper_folder_is_complete_and_has_no_identifiers(tmp_path):
    for name in ("mdace_dev", "mimiciv_dev"):
        _tables(tmp_path, name)
    build(tmp_path, "dev", tmp_path / "out", n_boot=50, seed=1)
    paper = tmp_path / "paper"
    build_paper(tmp_path, tmp_path / "out", "dev", paper, n_boot=50, seed=1)
    text = (paper / "macros.tex").read_text()
    assert "\\newcommand{\\HOneGap}{50.0}" in text and "\\HTwoSpecLoss" in text
    assert "\\newcommand{\\HOneCategoryNatural}{" in text
    for name in ("rates_mdace", "rates_mimiciv", "scores_mdace", "scores_mimiciv",
                 "layers_mdace", "layers_mimiciv", "subgroups_mdace", "subgroups_mimiciv", "cohort"):
        assert (paper / f"table_{name}.tex").read_text().startswith("\\begin{tabular}")
    assert (paper / "figure1.pdf").exists()
    # V5 adds one wrong code (I10) for each generator and rejects no correct code.
    assert "\\newcommand{\\MdaceExtraWrong}{2}" in text and "\\MdaceExtraCorrect}{0}" in text
    for name in ("rates", "scores", "subgroups"):
        assert (tmp_path / "out" / f"paper_{name}_mdace.csv").exists()
    assert (tmp_path / "out" / "paper_numbers.csv").exists()
    printed = "".join(p.read_text() for p in paper.glob("table_*.tex")) + (paper / "prompts.tex").read_text()
    assert not re.search(r"\bV[0-5]\b", printed) and "Rule-based" in printed
    assert "Inserted error" in printed and "lanted" not in printed
    prompts = (paper / "prompts.tex").read_text()
    assert "Judge every proposed code" in prompts and "denied: the patient" in prompts
    assert not any("c1" in p.read_text() for p in paper.glob("*.tex"))


def test_post_hoc_results_become_numbers_and_a_table():
    one = {"est": 0.1, "lo": -0.05, "hi": 0.2, "p": 0.1}
    pair = {"gain": one, "lost": one}
    found = {
        "gaps": {name: one for name in POST_HOC_ROWS}, "all_natural_rate": 0.547, "status_n": 31,
        "status_rejected": 0, "historical_kept_n": 69, "historical_kept_rate": 0.464,
        "rechecked": 511, "doubtful": {"negated": 3, "historical": 2, "unsupported": 1},
        "headings": {"mdace": 7, "mimiciv": 1234}, "fragile": {"interval": 0.26, "estimate": 0.34},
        "by_generator": {"gemma3:27b": pair, "gpt-oss:20b": pair}}
    values, table = post_hoc_parts(found)
    assert values["PostAllNaturalRate"] == "54.7" and values["PostFragile"] == "26"
    assert values["PostNoEasyLo"] == "$-$5.0" and values["HTwoGemmaLoss"] == "10.0"
    assert values["PostDoubtful"] == "6" and values["MimicHeadings"] == "1,234"
    assert table.count("10.0 ($-$5.0 to 20.0)") == len(POST_HOC_ROWS)
    assert "lanted" not in table
