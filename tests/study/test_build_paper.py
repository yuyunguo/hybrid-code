"""The manuscript folder gets every number and table from saved results."""
import re

from study.build_paper import build_paper, latex_table, percent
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
