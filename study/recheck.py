"""Check inserted codes against the record again, after the test (post hoc).

Insertion labeled one mention per condition and searched for longer wording only.
This step labels every mention of a negated or historical code's category, and
searches the record for any annotated wording of an unsupported code. It prints
and saves counts only, never record text.
"""
import argparse
import logging
import re
from collections import Counter
from pathlib import Path
from typing import Any, Collection, Mapping, Sequence

import pandas as pd

from study.charts import Chart
from study.config import StudyConfig
from study.mentions import LABELER, LABELS, Candidate, ChatClient, label_mentions
from study.ollama import OllamaClient
from study.run import LABEL_BATCH, load_charts, load_mdace_charts
from study.trials import append_row, read_rows

logger = logging.getLogger(__name__)
CONFIG = StudyConfig()
FOLDER = CONFIG.data_dir / "recheck"
MENTIONED = ("negated", "historical")


def every_phrase(charts: Sequence[Chart]) -> dict[str, set[str]]:
    """Return all annotated wording for each code in lower case, whatever its length."""
    found: dict[str, set[str]] = {}
    for chart in charts:
        for code, spans in chart.evidence.items():
            for begin, end in spans:
                phrase = " ".join(chart.text[begin:end].lower().split())
                if re.search("[a-z]", phrase):
                    found.setdefault(code, set()).add(phrase)
    return found


def _pattern(phrase: str) -> str:
    return r"(?<!\w)" + r"\s+".join(map(re.escape, phrase.split())) + r"(?!\w)"


def wording_found(text: str, phrases: Collection[str]) -> bool:
    """Return whether any phrase appears as whole words, even across a line break."""
    text = text.lower()
    return any(re.search(_pattern(phrase), text) for phrase in phrases)


def all_places(chart: Chart, code: str, charts: Sequence[Chart]) -> list[Candidate]:
    """Return every place that uses other patients' wording for the code's category."""
    others = [c for c in charts if c.patient_id != chart.patient_id]
    phrases = {
        phrase for other, found in every_phrase(others).items() if other[:3] == code[:3]
        for phrase in found}
    spans = {
        m.span() for phrase in phrases for m in re.finditer(_pattern(phrase), chart.text.lower())}
    kept: list[tuple[int, int]] = []
    for begin, end in sorted(spans, key=lambda s: (s[0], -s[1])):
        if not kept or begin >= kept[-1][1]:
            kept.append((begin, end))
    return [Candidate(code, begin, end) for begin, end in kept]


def recheck_mentions(
    chart: Chart, code: str, charts: Sequence[Chart], model: str, client: ChatClient, batch: int
) -> dict[str, int]:
    """Label every mention of the code's category and count the labels."""
    places = all_places(chart, code, charts)
    mentions = [
        m for start in range(0, len(places), batch)
        for m in label_mentions(chart, places[start:start + batch], model, client)]
    counts: Counter[str] = Counter(m.label for m in mentions)
    return {**{label: counts[label] for label in LABELS}, "unlabeled": len(places) - len(mentions)}


def _rows(decisions: pd.DataFrame, charts: Mapping[str, Chart], every: Sequence[Chart],
          client: ChatClient, path: Path) -> None:
    done = {(r["chart_id"], r["group"]) for r in read_rows(path)}
    phrases = every_phrase(every)
    for row in decisions.itertuples():
        if (row.chart_id, row.group) in done:
            continue
        chart = charts[row.chart_id]
        found: dict[str, Any] = {"chart_id": row.chart_id, "group": row.group, "code": row.code}
        if row.group in MENTIONED:
            found.update(recheck_mentions(chart, row.code, every, LABELER, client, LABEL_BATCH))
        else:
            wording = phrases.get(row.code, set())
            found.update(found=wording_found(chart.text, wording),
                         long_found=wording_found(chart.text, {p for p in wording if len(p) >= 5}))
        append_row(path, found)


def main() -> None:
    """Recheck the inserted codes of the MDACE test or pilot records."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", choices=["dev", "test"], default="test")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    table = pd.read_csv(CONFIG.data_dir / "tables" / f"mdace_{args.part}_decisions.csv",
                        dtype={"chart_id": str, "patient_id": str})
    wanted = table[(table["kind"] == "planted") & (table["verifier"] == "V3")
                   & table["group"].isin([*MENTIONED, "unsupported"])]
    charts = {c.chart_id: c for c in load_charts("mdace", args.part, 1_000)}
    FOLDER.mkdir(parents=True, exist_ok=True)
    path = FOLDER / f"mdace_{args.part}.jsonl"
    _rows(wanted, charts, load_mdace_charts(), OllamaClient(), path)
    logger.info("Rechecked %d inserted codes", len(read_rows(path)))


if __name__ == "__main__":
    main()
