"""Build the Word files for submission from the LaTeX sources, with every macro expanded.

    python3 -m study.build_docx

Writes `submission/jmir/manuscript.docx` (main text, tables inline, figures, references),
`multimedia_appendix_1.docx` (supplement), `multimedia_appendix_2.docx` (reporting
checklist), and figures no wider than 1200 pixels. Pandoc and a reference docx are not needed.
"""
import logging
import re
import subprocess
from pathlib import Path
from typing import Mapping

from study.audit_text import BODY, expand, macros
from study.config import ROOT

logger = logging.getLogger(__name__)
MANUSCRIPT = ROOT / "manuscript_v3"
OUT = ROOT / "submission" / "jmir"
CSL = OUT / "vancouver.csl"
PREAMBLE = ("\\documentclass{article}\n\\usepackage{graphicx,booktabs,hyperref,amsmath}\n"
            "\\newcommand{\\pending}[1]{}\n\\newcommand{\\supptable}[3]{}\n"
            "\\title{%s}\n\\author{%s}\n\\date{}\n\\begin{document}\n\\maketitle\n")
SUPPTABLE = re.compile(r"\\supptable\{(.*?)\}\{(\w+)\}\{(table_\w+)\}\n")
GRAPHICS = re.compile(r"\\includegraphics\[[^\]]*\]\{(figure\d)\}")


def title_and_author() -> tuple[str, str]:
    """Return the title and the author as main.tex states them."""
    text = (MANUSCRIPT / "main.tex").read_text(encoding="utf-8")
    title, author = re.search(r"\\title\{(.*)\}", text), re.search(r"\\author\{(.*)\}", text)
    if not (title and author):
        raise ValueError("main.tex states no title or author")
    return title.group(1), author.group(1)


def keywords() -> str:
    """Return the keywords paragraph of main.tex, or an empty string."""
    text = (MANUSCRIPT / "main.tex").read_text(encoding="utf-8")
    found = re.search(r"(\\noindent\\textbf\{Keywords:\}[^\n]*)", text)
    return found.group(1) + "\n\n" if found else ""


def supplement(values: Mapping[str, str], folder: Path) -> str:
    """Return the supplement as LaTeX whose tables pandoc can read (no resizing box)."""
    text = (folder / "appendix.tex").read_text(encoding="utf-8")
    text = text.replace("\\appendix\n", "").replace("\\renewcommand{\\thetable}{S\\arabic{table}}\n", "")
    text = re.sub(r"\\newcommand\{\\supptable\}.*?\n", "", text, flags=re.S)
    text = SUPPTABLE.sub(
        r"\\begin{table}[ht]\n\\centering\n\\caption{\1}\\label{tab:\2}\n\\small\n\\input{\3}\n\\end{table}\n",
        text)
    return expand(text, folder, values)


def main_text(values: Mapping[str, str], folder: Path) -> str:
    """Return the main text from the abstract to the end matter as expanded LaTeX."""
    parts = [keywords()] + [expand((folder / f"{name}.tex").read_text(encoding="utf-8"), folder, values)
                            for name in BODY]
    text = "\n\n".join(parts) + "\n\n\\bibliography{references}\n"
    return GRAPHICS.sub(lambda m: f"\\includegraphics[width=6in]{{{m.group(1)}.png}}", text)


NUMBERED = re.compile(r"\\(section|subsection|label)\{([^}]*)\}")
REF = re.compile(r"\\ref\{([a-z]+:[a-z0-9]+)\}")
LABEL = re.compile(r"\\label\{[a-z]+:[a-z0-9]+\}\n?")
ENVIRONMENT = re.compile(r"\\begin\{(table|figure)\}.*?\\end\{\1\}", re.S)


def numbers(text: str, appendix: bool = False) -> dict[str, str]:
    """Return the printed token of every label in a text, numbered in order of appearance.

    Starred sections are not counted. In an appendix, sections are lettered and tables
    carry an S.
    """
    found: dict[str, str] = {}
    section = subsection = table = figure = 0
    for kind, name in NUMBERED.findall(text):
        if kind == "section":
            section, subsection = section + 1, 0
        elif kind == "subsection":
            subsection += 1
        elif name.startswith("tab:"):
            table += 1
            found[name] = f"S{table}" if appendix else str(table)
        elif name.startswith("fig:"):
            figure += 1
            found[name] = str(figure)
        else:
            if appendix:
                found[name] = chr(64 + section)
            else:
                found[name] = f"{section}.{subsection}" if subsection else str(section)
    return found


def resolve(text: str, other: Mapping[str, str], appendix: bool = False) -> str:
    """Replace every reference by its printed token, using the other document's numbers too."""
    own = numbers(text, appendix)

    def token(match: re.Match[str]) -> str:
        return own.get(match.group(1)) or other.get(match.group(1)) or match.group(0)

    text = REF.sub(token, text)
    text = re.sub(r"Sections?~([A-Z])\b", r"Appendix \1", text)
    return LABEL.sub("", text)


def prefix_captions(text: str, appendix: bool = False) -> str:
    """Write ``Table N.`` or ``Figure N.`` at the start of each caption."""
    found = numbers(text, appendix)

    def caption(match: re.Match[str]) -> str:
        block = match.group(0)
        label = re.search(r"\\label\{((?:tab|fig):[a-z0-9]+)\}", block)
        if not label:
            return block
        kind = "Table" if label.group(1).startswith("tab:") else "Figure"
        return block.replace("\\caption{", f"\\caption{{{kind} {found[label.group(1)]}. ", 1)

    return ENVIRONMENT.sub(caption, text)


def to_docx(name: str, latex: str, bibliography: bool) -> Path:
    """Run pandoc on one expanded text; return the path of the Word file written."""
    OUT.mkdir(parents=True, exist_ok=True)
    source, target = OUT / f"{name}.tex", OUT / f"{name}.docx"
    title, author = title_and_author() if name == "manuscript" else (name.replace("_", " ").capitalize(), "")
    source.write_text((PREAMBLE % (title, author)) + latex + "\n\\end{document}\n", encoding="utf-8")
    command = ["pandoc", str(source), "-f", "latex", "-t", "docx", "-o", str(target),
               "--resource-path", str(MANUSCRIPT)]
    if bibliography:
        command += ["--citeproc", "--bibliography", str(MANUSCRIPT / "references.bib"), "--csl", str(CSL)]
    subprocess.run(command, check=True, capture_output=True, text=True)
    return target


def tidy_panels(path: Path) -> None:
    """Put a two-panel table's caption first and drop the caption pandoc repeats.

    Pandoc turns a float that holds two tabulars into [panel label, caption, table] twice.
    The Word version should read [caption, panel label, table, panel label, table].
    """
    import docx
    from docx.oxml.ns import qn

    document = docx.Document(str(path))
    body = document.element.body
    changed = False
    nodes = list(body.iterchildren())
    for i in range(len(nodes) - 5):
        label, caption, table, label2, caption2, table2 = nodes[i:i + 6]
        if not all(node.tag == qn("w:p") for node in (label, caption, label2, caption2)):
            continue
        if not (table.tag == qn("w:tbl") and table2.tag == qn("w:tbl")):
            continue
        text = lambda node: "".join(t.text or "" for t in node.iter(qn("w:t")))  # noqa: E731
        if not (text(label).startswith("Panel ") and text(label2).startswith("Panel ")
                and text(caption).startswith("Table ") and text(caption) == text(caption2)):
            continue
        # Move the first panel label after the caption, and remove the second caption.
        caption.addnext(label)
        caption2.getparent().remove(caption2)
        changed = True
    if changed:
        document.save(str(path))


def small_figures(width: int = 1200) -> list[Path]:
    """Return copies of the figures in the submission folder, no wider than `width` pixels."""
    from PIL import Image

    OUT.mkdir(parents=True, exist_ok=True)
    written = []
    for number in (1, 2):
        image = Image.open(MANUSCRIPT / f"figure{number}.png").convert("RGB")
        if image.width > width:
            image = image.resize((width, round(image.height * width / image.width)), Image.Resampling.LANCZOS)
        target = OUT / f"figure{number}.png"
        image.save(target, optimize=True)
        written.append(target)
    return written


def main() -> None:
    """Write the Word files and the figures of the submission package."""
    logging.basicConfig(level=logging.INFO)
    values = macros(MANUSCRIPT / "macros.tex")
    body, extra = main_text(values, MANUSCRIPT), supplement(values, MANUSCRIPT)
    main_numbers, supp_numbers = numbers(body), numbers(extra, appendix=True)
    # Captions are numbered while the labels are still present; the labels go last.
    main_docx = to_docx("manuscript", resolve(prefix_captions(body), supp_numbers), bibliography=True)
    tidy_panels(main_docx)
    supplement_docx = to_docx(
        "multimedia_appendix_1", resolve(prefix_captions(extra, appendix=True), main_numbers, appendix=True),
        bibliography=False)
    checklist = OUT / "multimedia_appendix_2.docx"
    subprocess.run(["pandoc", str(ROOT / "plan" / "cremls-checklist.md"), "-o", str(checklist),
                    "--metadata", "title=Reporting checklist (CREMLS)"], check=True, capture_output=True)
    figures = small_figures()
    for path in (main_docx, supplement_docx, checklist, *figures):
        logger.info("Wrote %s (%d bytes)", path.name, path.stat().st_size)


if __name__ == "__main__":
    main()
