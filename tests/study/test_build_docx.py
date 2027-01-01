"""Tests for assembling the Word package from the LaTeX sources. No pandoc is run."""
from pathlib import Path

from study import build_docx


def folder(tmp_path: Path) -> Path:
    """Return a small manuscript folder with one macro, one table, and one figure."""
    (tmp_path / "macros.tex").write_text("\\newcommand{\\MdaceCharts}{249}\n")
    for name in build_docx.BODY:
        (tmp_path / f"{name}.tex").write_text(f"{name} sees \\MdaceCharts{{}} records.\n")
    (tmp_path / "main.tex").write_text(
        "\\title{A Title}\n\\author{An Author}\n\\input{macros}\n\\noindent\\textbf{Keywords:} coding; verification\n")
    (tmp_path / "results.tex").write_text(
        "Results see \\MdaceCharts{} records.\n\\begin{table}[ht]\\centering\\caption{A table}\\label{tab:x}\n"
        "\\input{table_x}\n\\end{table}\n\\begin{figure}[ht]\\centering"
        "\\includegraphics[width=0.8\\linewidth]{figure2}\\caption{A figure}\\label{fig:y}\\end{figure}\n")
    (tmp_path / "table_x.tex").write_text("\\begin{tabular}{lr}\\hline n & 1 \\\\ \\hline\\end{tabular}\n")
    (tmp_path / "appendix.tex").write_text(
        "\\appendix\n\\renewcommand{\\thetable}{S\\arabic{table}}\n"
        "\\newcommand{\\supptable}[3]{\\begin{table}[ht]\\centering\\caption{#1}\\label{tab:#2}\\resizebox{\\linewidth}{!}{\\input{#3}}\\end{table}}\n"
        "\\section{Supplementary Tables}\n\\supptable{Rates, \\% (95\\% CI).}{rates}{table_x}\n")
    return tmp_path


def test_main_text_has_every_section_expanded_and_png_figures(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(build_docx, "MANUSCRIPT", tmp_path)
    values = {"MdaceCharts": "249"}
    folder(tmp_path)
    text = build_docx.main_text(values, tmp_path)
    assert "249" in text and "\\MdaceCharts" not in text
    assert "abstract sees" in text and "endmatter sees" in text and "Results see" in text
    assert "Keywords:} coding" in text and "\\bibliography{references}" in text
    assert "\\includegraphics[width=6in]{figure2.png}" in text and "linewidth" not in text
    assert "\\begin{tabular}{lr}" in text  # the table was followed


def test_supplement_turns_supptables_into_plain_tables(tmp_path: Path) -> None:
    text = build_docx.supplement({"MdaceCharts": "249"}, folder(tmp_path))
    assert "\\supptable" not in text and "resizebox" not in text and "\\appendix" not in text
    assert "\\caption{Rates, \\% (95\\% CI).}\\label{tab:rates}" in text
    assert "\\begin{tabular}{lr}" in text


def test_title_and_keywords_come_from_main_tex(tmp_path: Path) -> None:
    build_docx.MANUSCRIPT = folder(tmp_path)
    assert build_docx.title_and_author() == ("A Title", "An Author")
    assert build_docx.keywords().startswith("\\noindent\\textbf{Keywords:} coding")


def test_references_and_captions_get_printed_numbers_across_both_documents() -> None:
    main = ("\\section{Methods}\n\\subsection{Data}\\label{sec:data}\nSee Table~\\ref{tab:cohort} and "
            "Table~\\ref{tab:strata}.\n\\begin{table}[ht]\\centering\\caption{Records}\\label{tab:cohort}\n"
            "\\begin{tabular}{l}\\hline n \\\\ \\hline\\end{tabular}\n\\end{table}\n"
            "\\section*{Data Availability}\n\\begin{figure}[ht]\\centering\\includegraphics[width=6in]{figure2.png}"
            "\\caption{Labels}\\label{fig:labels}\\end{figure}\n")
    extra = ("\\section{Supplementary Tables}\n\\begin{table}[ht]\\centering\\caption{Strata}\\label{tab:strata}\n"
             "n \\\\\n\\end{table}\n\\section{Settings}\\label{sec:settings}\nAs in Section~\\ref{sec:data}.\n")
    body_numbers, extra_numbers = build_docx.numbers(main), build_docx.numbers(extra, appendix=True)
    assert body_numbers == {"sec:data": "1.1", "tab:cohort": "1", "fig:labels": "1"}
    assert extra_numbers == {"tab:strata": "S1", "sec:settings": "B"}
    text = build_docx.resolve(build_docx.prefix_captions(main), extra_numbers)
    assert "See Table~1 and Table~S1." in text and "\\ref" not in text and "\\label" not in text
    assert "\\caption{Table 1. Records}" in text and "\\caption{Figure 1. Labels}" in text
    appendix = build_docx.resolve(build_docx.prefix_captions(extra, appendix=True), body_numbers, appendix=True)
    assert "As in Section~1.1." in appendix and "\\caption{Table S1. Strata}" in appendix
    # A section of the appendix is cited as an appendix, not as a section number.
    assert build_docx.resolve("See Section~\\ref{sec:settings}.", extra_numbers) == "See Appendix B."
