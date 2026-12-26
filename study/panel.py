"""A panel of local LLMs that judges single codes, blinded to where each came from.

This is not human or expert review. Its accuracy is measured against MDACE's
human annotations before its verdicts are used.
"""
import json
import logging
import zlib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol, Sequence

import numpy as np

from study.charts import Chart
from study.icd import is_valid, load_edition
from study.ollama import ModelTimeout, Reply, fit_note
from study.trials import Trial, append_row, read_rows

logger = logging.getLogger(__name__)

# Neither model generates codes, verifies them, or labels mentions.
PANEL = ("qwen3.8:latest", "llama3.1:8b-instruct-q8_0")
VERDICTS = ("correct", "incorrect", "unsure")
SYSTEM = "You are an experienced ICD-10-CM coding reviewer for a hospital."
# The record comes first so the server can reuse it for every code in a chart.
INSTRUCTIONS = (
    "<record>\n{note}\n</record>\n\n"
    "Diagnosis code under review: {code}, {title}\n\n"
    "Decide whether this code belongs on the final code list for this admission.\n"
    "correct: the record documents that the patient has this condition or status, and nothing "
    "in the record contradicts the type, site, severity, or other detail in the code's title.\n"
    "incorrect: the condition is not documented, is denied or ruled out, is fully in the past "
    "while the title describes a current condition, belongs to someone else, or differs from "
    "the record in type, site, severity, or other detail.\n"
    "unsure: the record does not settle it.\n"
    "First give a reason in one short sentence, then the verdict."
)
SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "reason": {"type": "string"},
        "verdict": {"type": "string", "enum": list(VERDICTS)},
    },
    "required": ["reason", "verdict"],
}


class ChatClient(Protocol):
    """What the panel needs from a model client."""

    def chat(self, model: str, system: str, user: str, schema: dict[str, Any]) -> Reply:
        """Send one request."""


@dataclass(frozen=True)
class Item:
    """One code to judge in one chart. It carries no hint of its source."""

    chart_id: str
    code: str


def _sample(codes: Sequence[str], size: int, rng: np.random.Generator) -> list[str]:
    ordered = sorted(set(codes))
    return [ordered[i] for i in rng.permutation(len(ordered))[:size]]


def choose_items(
    charts: Sequence[Chart], trials: Sequence[Trial], references: int, naturals: int, seed: int
) -> list[Item]:
    """Return every planted real code, plus samples of reference and wrong proposed codes.

    Samples are per chart, and per model for proposed codes. Codes that do not
    exist are left out: the code book settles those. Order within a chart is random.
    """
    items = []
    for chart in charts:
        rng = np.random.default_rng([seed, zlib.crc32(chart.chart_id.encode())])
        editions = set(chart.editions)
        codes = set(_sample(sorted(chart.codes), references, rng))
        for trial in (t for t in trials if t.chart_id == chart.chart_id):
            if trial.target and is_valid(trial.target, editions):
                codes.add(trial.target)
            elif trial.kind == "natural":
                wrong = [c for c in trial.codes if c not in chart.codes and is_valid(c, editions)]
                codes.update(_sample(wrong, naturals, rng))
        items += [Item(chart.chart_id, code) for code in _sample(sorted(codes), len(codes), rng)]
    return items


def _judge(item: Item, chart: Chart, model: str, client: ChatClient) -> str:
    title = load_edition(max(chart.editions)).billable.get(item.code, "no official title")
    note, _ = fit_note(chart.text)
    prompt = INSTRUCTIONS.format(note=note, code=item.code, title=title)
    try:
        reply = client.chat(model, SYSTEM, prompt, SCHEMA)
        verdict = json.loads(reply.content)["verdict"] if reply.finished else "missing"
    except (ModelTimeout, ValueError, KeyError, TypeError):
        return "missing"
    return verdict if verdict in VERDICTS else "missing"


def judge_items(
    items: Sequence[Item], charts: Sequence[Chart], model: str, client: ChatClient, path: Path
) -> None:
    """Judge each code in its own request, saving verdicts only, never reasons."""
    by_id = {chart.chart_id: chart for chart in charts}
    done = {(r["chart_id"], r["code"]) for r in read_rows(path) if r["model"] == model}
    for item in items:
        if (item.chart_id, item.code) in done:
            continue
        verdict = _judge(item, by_id[item.chart_id], model, client)
        append_row(path, {"model": model, "chart_id": item.chart_id, "code": item.code,
                          "verdict": verdict})
    logger.info("%s: %d codes on file", model, len(items))


def outcome(verdicts: Sequence[str]) -> str:
    """Return the shared verdict, or "unresolved" unless all models clearly agree."""
    first = verdicts[0]
    agreed = first in ("correct", "incorrect") and all(v == first for v in verdicts)
    return first if agreed else "unresolved"


def cohen_kappa(first: Sequence[str], second: Sequence[str]) -> float:
    """Return agreement between two models beyond chance."""
    n = len(first)
    observed = sum(a == b for a, b in zip(first, second)) / n
    left, right = Counter(first), Counter(second)
    expected = sum(left[label] * right[label] for label in left) / n**2
    return (observed - expected) / (1 - expected) if expected < 1 else 1.0
