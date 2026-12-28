"""Tests for expanding the manuscript's macros for the audit."""
from pathlib import Path

from study.audit_text import expand, macros, write_audit_text


def test_macros_are_read_and_expanded_as_whole_words(tmp_path: Path) -> None:
    (tmp_path / "macros.tex").write_text(
        "% Generated\n\\newcommand{\\HOneGap}{14.7}\n\\newcommand{\\HOneGapLo}{10.6}\n")
    values = macros(tmp_path / "macros.tex")
    assert values == {"HOneGap": "14.7", "HOneGapLo": "10.6"}
    got = expand(r"A difference of \HOneGap{} points (\HOneGapLo\ to \HOneGapHi).", tmp_path, values)
    assert got == "A difference of {14.7}{} points ({10.6}\\ to \\HOneGapHi)."


def test_inputs_are_followed_and_missing_files_left_out(tmp_path: Path) -> None:
    (tmp_path / "macros.tex").write_text("\\newcommand{\\MdaceCharts}{249}\n")
    (tmp_path / "table_a.tex").write_text("Records & \\MdaceCharts \\\\\n")
    values = macros(tmp_path / "macros.tex")
    got = expand(r"\input{table_a} and \input{missing}", tmp_path, values)
    assert got == "Records & {249} \\\\\n and "


def test_body_and_supplement_are_written_next_to_the_results(tmp_path: Path) -> None:
    (tmp_path / "macros.tex").write_text("\\newcommand{\\MdaceCharts}{249}\n")
    for name in ("abstract", "introduction", "methods", "results", "discussion", "endmatter"):
        (tmp_path / f"{name}.tex").write_text(f"{name} \\MdaceCharts\n")
    (tmp_path / "appendix.tex").write_text("\\input{prompts}\n")
    (tmp_path / "prompts.tex").write_text("System: judge \\MdaceCharts\n")
    (tmp_path / "table_b.tex").write_text("n & \\MdaceCharts \\\\\n")
    body, supp = write_audit_text(tmp_path, tmp_path / "out")
    assert body.read_text().count("{249}") == 6 and "abstract" in body.read_text()
    text = supp.read_text()
    assert "System: judge {249}" in text and text.count("n & {249}") == 1
