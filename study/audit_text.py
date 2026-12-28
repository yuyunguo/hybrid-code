"""Expand the manuscript's macros for the mechanical audit (RIGOR-9, layer L3).

The audit compares every number in the text with the saved results, so it must see the
numbers, not the macros. This writes `study_data/audit/body.txt` (abstract to end matter)
and `study_data/audit/supp.txt` (appendix with its prompts, then every table), with every
\\input followed and every macro replaced by its value.
"""
import argparse
import logging
import re
from pathlib import Path
from typing import Mapping

from study.config import StudyConfig

logger = logging.getLogger(__name__)
BODY = ("abstract", "introduction", "methods", "results", "discussion", "endmatter")
MACRO = re.compile(r"\\newcommand\{\\([A-Za-z]+)\}\{(.*)\}\s*$")
INPUT = re.compile(r"\\input\{([^}]+)\}")


def macros(path: Path) -> dict[str, str]:
    """Return each macro's value from a macros.tex file."""
    found = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        match = MACRO.match(line)
        if match:
            found[match[1]] = match[2]
    return found


def expand(text: str, folder: Path, values: Mapping[str, str], depth: int = 0) -> str:
    """Return the text with every \\input followed and every macro replaced by its value.

    A macro name is matched as a whole word, so \\HOneGap never replaces part of \\HOneGapLo.
    """
    if depth < 6:
        def follow(match: re.Match[str]) -> str:
            path = folder / f"{match[1]}.tex"
            return expand(path.read_text(encoding="utf-8"), folder, values, depth + 1) if path.exists() else ""
        text = INPUT.sub(follow, text)

    def put(match: re.Match[str]) -> str:
        return "{" + values[match[1]] + "}" if match[1] in values else match[0]

    return re.sub(r"\\([A-Za-z]+)(?![A-Za-z])", put, text)


def write_audit_text(manuscript: Path, out: Path) -> tuple[Path, Path]:
    """Write the expanded main text and supplement; return their paths."""
    values = macros(manuscript / "macros.tex")
    out.mkdir(parents=True, exist_ok=True)
    body = out / "body.txt"
    body.write_text("\n\n".join(expand((manuscript / f"{name}.tex").read_text(encoding="utf-8"), manuscript,
                                       values) for name in BODY), encoding="utf-8")
    tables = "\n\n".join(expand(path.read_text(encoding="utf-8"), manuscript, values)
                         for path in sorted(manuscript.glob("table_*.tex")))
    supp = out / "supp.txt"
    supp.write_text(expand((manuscript / "appendix.tex").read_text(encoding="utf-8"), manuscript, values)
                    + "\n\n" + tables, encoding="utf-8")
    logger.info("Wrote %s and %s with %d macros", body, supp, len(values))
    return body, supp


def main() -> None:
    """Write the expanded texts next to the results."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manuscript", type=Path, default=Path("manuscript_v3"))
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    write_audit_text(args.manuscript, StudyConfig().data_dir / "audit")


if __name__ == "__main__":
    main()
