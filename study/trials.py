"""Build the code lists that verifiers judge, run them, and tabulate verdicts."""
import json
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Literal, Optional, Sequence

import numpy as np
import pandas as pd

from study.charts import Chart
from study.icd import is_valid
from study.plant import ERROR_CLASSES, STRUCTURAL, PlantContext, plant
from study.verify.base import Verifier
from study.verify.llm import MIN_QUOTE_MATCH


@dataclass(frozen=True)
class Trial:
    """One code list for one chart.

    Attributes:
        kind: Where the codes came from.
        group: Error class for planted trials, model for natural ones.
        target: The planted code; only it is scored.
    """

    chart_id: str
    kind: Literal["planted", "natural", "reference"]
    group: str
    codes: tuple[str, ...]
    target: Optional[str] = None

    @property
    def key(self) -> tuple[str, str, str, Optional[str]]:
        """Identify the trial within one verifier's results."""
        return (self.chart_id, self.kind, self.group, self.target)


def natural_trials(charts: Sequence[Chart], rows: Iterable[dict[str, Any]]) -> list[Trial]:
    """Return one trial per successful, non-empty model reply."""
    known = {chart.chart_id for chart in charts}
    return [
        Trial(row["chart_id"], "natural", row["model"], tuple(row["codes"]))
        for row in rows
        if row["status"] == "ok" and row["codes"] and row["chart_id"] in known
    ]


def planted_trials(charts: Sequence[Chart], context: PlantContext, seed: int) -> list[Trial]:
    """Return up to one trial per chart and error class."""
    trials = []
    for chart in charts:
        for number, name in enumerate(ERROR_CLASSES):
            # Seeding by chart keeps each plant the same if other charts change.
            rng = np.random.default_rng([seed, zlib.crc32(chart.chart_id.encode()), number])
            planted = plant(chart, name, rng, context)
            if planted:
                codes = tuple(sorted(planted.codes))
                trials.append(Trial(chart.chart_id, "planted", name, codes, planted.code))
    return trials


def reference_trials(charts: Sequence[Chart]) -> list[Trial]:
    """Return each chart's own codes, to measure how many correct codes are kept."""
    return [Trial(c.chart_id, "reference", "reference", tuple(sorted(c.codes))) for c in charts]


def read_rows(path: Path) -> list[dict[str, Any]]:
    """Return saved rows, or none if the file does not exist."""
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def append_row(path: Path, row: dict[str, Any]) -> None:
    """Add one row, so an interrupted run keeps its finished work."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as out:
        out.write(json.dumps(row) + "\n")


def run_trials(
    trials: Sequence[Trial], charts: Sequence[Chart], name: str, verifier: Verifier, path: Path
) -> None:
    """Judge each trial, saving as it goes. Quotes are not saved, only verdicts."""
    by_id = {chart.chart_id: chart for chart in charts}
    done = {
        (r["chart_id"], r["kind"], r["group"], r["target"])
        for r in read_rows(path) if r["verifier"] == name
    }
    for trial in trials:
        if trial.key in done:
            continue
        decisions = verifier.verify(by_id[trial.chart_id], trial.codes)
        row = {
            "verifier": name, "chart_id": trial.chart_id, "kind": trial.kind,
            "group": trial.group, "target": trial.target,
            "decisions": [[d.code, d.verdict, d.layer, d.score] for d in decisions],
        }
        append_row(path, row)


def tabulate(charts: Sequence[Chart], path: Path) -> pd.DataFrame:
    """Return one row per scored code. In planted trials only the target is scored.

    Quote rejections are read under the current cutoff, because some rows were
    saved under a stricter one.
    """
    by_id = {chart.chart_id: chart for chart in charts}
    rows = []
    for row in read_rows(path):
        chart = by_id[row["chart_id"]]
        for code, verdict, layer, score in row["decisions"]:
            if row["kind"] == "planted" and code != row["target"]:
                continue
            if layer == "quote" and score is not None and score >= MIN_QUOTE_MATCH:
                verdict, layer = "accept", "none"
            rows.append({
                "verifier": row["verifier"], "patient_id": chart.patient_id,
                "chart_id": chart.chart_id, "kind": row["kind"], "group": row["group"],
                "code": code, "verdict": verdict, "layer": layer, "score": score,
                "correct": row["kind"] != "planted" and code in chart.codes,
            })
    return pd.DataFrame(rows)


def h1_arms(
    charts: Sequence[Chart], table: pd.DataFrame, verifier: str
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return planted semantic errors and natural errors that are valid codes.

    Semantic plants are always valid codes, so invalid proposals are left out of
    the natural arm too. They are reported separately.
    """
    editions = {chart.chart_id: set(chart.editions) for chart in charts}
    rows = table[(table["verifier"] == verifier) & ~table["correct"].astype(bool)]
    rows = rows.assign(rejected=rows["verdict"] == "reject")
    valid = [is_valid(code, editions[c]) for code, c in zip(rows["code"], rows["chart_id"])]
    planted = rows[(rows["kind"] == "planted") & ~rows["group"].isin(STRUCTURAL)]
    natural = rows[(rows["kind"] == "natural") & np.array(valid, dtype=bool)]
    return planted, natural
