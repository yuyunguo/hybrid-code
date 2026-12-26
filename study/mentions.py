"""Find and label mentions of uncoded conditions, to place denied and past errors.

Wording comes from what human annotators marked in other patients' MDACE charts.
A local model that is neither a generator nor a verifier labels each mention.
No cue-word list is used, so planting shares no rules with V3.
"""
import json
import logging
import re
from dataclasses import dataclass
from typing import Any, Optional, Protocol, Sequence

import numpy as np

from study.charts import Chart
from study.ollama import ModelTimeout, Reply
from study.plant import Mention

logger = logging.getLogger(__name__)

LABELER = "phi4:latest"
MIN_PHRASE = 5
WINDOW = 220
LABELS = ("denied", "past", "current", "unclear")
SYSTEM = "You read hospital records and state how a record describes a condition."
INSTRUCTIONS = (
    "Each numbered excerpt names one condition in [[double brackets]]. Label how the record "
    "describes that condition in this patient:\n"
    "denied: the patient does not have it, or it was ruled out.\n"
    "past: the patient had it before, and it is fully over now.\n"
    "current: the patient has it now, including long-term conditions.\n"
    "unclear: anything else, such as a family member's condition, a risk, or a possibility.\n\n"
)

def _schema(count: int) -> dict[str, Any]:
    """Require one label per mention; without this, some replies are empty lists."""
    label = {
        "type": "object",
        "properties": {"id": {"type": "integer"}, "label": {"type": "string", "enum": LABELS}},
        "required": ["id", "label"],
    }
    labels = {"type": "array", "items": label, "minItems": count, "maxItems": count}
    return {"type": "object", "properties": {"labels": labels}, "required": ["labels"]}


class ChatClient(Protocol):
    """What labeling needs from a model client."""

    def chat(self, model: str, system: str, user: str, schema: dict[str, Any]) -> Reply:
        """Send one request."""


@dataclass(frozen=True)
class Candidate:
    """A place where a chart uses another chart's wording for an uncoded condition."""

    code: str
    begin: int
    end: int


def phrases_by_code(charts: Sequence[Chart]) -> dict[str, tuple[str, ...]]:
    """Return the lower-case wording that annotators marked for each code."""
    found: dict[str, set[str]] = {}
    for chart in charts:
        for code, spans in chart.evidence.items():
            for begin, end in spans:
                phrase = " ".join(chart.text[begin:end].lower().split())
                if MIN_PHRASE <= len(phrase) <= 60 and re.search("[a-z]{4}", phrase):
                    found.setdefault(code, set()).add(phrase)
    return {code: tuple(sorted(phrases)) for code, phrases in sorted(found.items())}


def find_candidates(
    chart: Chart, charts: Sequence[Chart], limit: Optional[int], seed: int
) -> list[Candidate]:
    """Return up to `limit` mentions (None for all), one per code, whose category the chart lacks."""
    others = [c for c in charts if c.patient_id != chart.patient_id]
    coded = {code[:3] for code in chart.codes}
    text = chart.text.lower()
    rng = np.random.default_rng(seed)
    found = []
    for code, phrases in phrases_by_code(others).items():
        if code[:3] in coded:
            continue
        places = [
            m.span() for phrase in phrases
            for m in re.finditer(r"\b" + r"\s+".join(map(re.escape, phrase.split())) + r"\b", text)
        ]
        if places:
            found.append(Candidate(code, *places[rng.integers(len(places))]))
    chosen = rng.permutation(len(found))[:limit]
    return [found[i] for i in sorted(chosen)]


def _excerpt(chart: Chart, candidate: Candidate) -> str:
    before = chart.text[max(0, candidate.begin - WINDOW): candidate.begin]
    after = chart.text[candidate.end: candidate.end + WINDOW]
    return f"{before}[[{chart.text[candidate.begin: candidate.end]}]]{after}"


def _labels(
    chart: Chart, candidates: Sequence[Candidate], model: str, client: ChatClient
) -> Optional[dict[int, Any]]:
    """Return labels by number, or None if the reply was unusable."""
    excerpts = [f"{i}. {_excerpt(chart, c)}" for i, c in enumerate(candidates, start=1)]
    try:
        reply = client.chat(
            model, SYSTEM, INSTRUCTIONS + "\n\n".join(excerpts), _schema(len(candidates)))
        rows = json.loads(reply.content)["labels"] if reply.finished else []
        return {int(row["id"]): row["label"] for row in rows} or None
    except (ModelTimeout, ValueError, KeyError, TypeError):
        return None


def label_mentions(
    chart: Chart, candidates: Sequence[Candidate], model: str, client: ChatClient
) -> tuple[Mention, ...]:
    """Label each candidate, retrying a failed reply in halves.

    Candidates that still have no usable label are dropped, and logged by count.
    """
    if not candidates:
        return ()
    labels = _labels(chart, candidates, model, client)
    if labels is None:
        logger.warning("Labeling reply unusable for %d mentions", len(candidates))
        if len(candidates) == 1:
            return ()
        middle = len(candidates) // 2
        return (label_mentions(chart, candidates[:middle], model, client)
                + label_mentions(chart, candidates[middle:], model, client))
    return tuple(
        Mention(c.code, labels[i]) for i, c in enumerate(candidates, start=1)
        if labels.get(i) in LABELS
    )
