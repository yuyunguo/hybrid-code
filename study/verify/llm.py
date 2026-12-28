"""V4: a local LLM that must quote the chart to accept a code."""
import json
import re
from typing import Any, Protocol, Sequence

from study.charts import Chart
from study.icd import load_edition, normalize
from study.ollama import ModelTimeout, Reply, fit_note
from study.verify.base import Decision

MIN_RUN = 3
# Smallest quote match that counts as evidence. Chosen by the preset rule on 100 MIMIC-IV
# development charts (plan amendment 11).
MIN_QUOTE_MATCH = 0.7
SYSTEM = (
    "You audit ICD-10-CM diagnosis codes for a hospital. You check each proposed code "
    "against the record and accept it only if the record supports it."
)
INSTRUCTIONS = (
    "<record>\n{note}\n</record>\n\n"
    "Proposed codes:\n{codes}\n\n"
    "Judge every proposed code. Mark it supported only if the record documents that the patient "
    "has the condition during this admission, at the level of detail the code states. Mark it "
    "not supported if the condition is denied, ruled out, only in the past, only in the family, "
    "or not documented. For each supported code, copy a short exact quote from the record. "
    "For each unsupported code, leave the quote empty."
)
SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {"decisions": {"type": "array", "items": {
        "type": "object",
        "properties": {"code": {"type": "string"}, "quote": {"type": "string"},
                       "supported": {"type": "boolean"}},
        "required": ["code", "quote", "supported"],
    }}},
    "required": ["decisions"],
}


class ChatClient(Protocol):
    """What the verifier needs from a model client."""

    def chat(self, model: str, system: str, user: str, schema: dict[str, Any]) -> Reply:
        """Send one request."""


def _plain(text: str) -> str:
    return re.sub(r"\W+", " ", text.lower()).strip()


def quote_match(quote: str, record: str) -> float:
    """Return the share of quote words found in the record in runs of at least MIN_RUN words.

    A quote copied exactly scores 1, whatever its length. Both texts are compared
    without case or punctuation.
    """
    quote, record = _plain(quote), _plain(record)
    if not quote:
        return 0.0
    if quote in record:
        return 1.0
    words, padded = quote.split(), f" {record} "
    found = [False] * len(words)
    for start in range(len(words) - MIN_RUN + 1):
        if f" {' '.join(words[start:start + MIN_RUN])} " in padded:
            found[start:start + MIN_RUN] = [True] * MIN_RUN
    return sum(found) / len(words)


class LlmVerifier:
    """Asks one local model about all codes in a chart at once."""

    def __init__(self, model: str, client: ChatClient, instructions: str = INSTRUCTIONS) -> None:
        self.model, self.client, self.instructions = model, client, instructions

    def verify(self, chart: Chart, codes: Sequence[str]) -> list[Decision]:
        """Return the model's verdicts; a code it skips is missing, never accepted."""
        if not codes:
            return []
        titles = load_edition(max(chart.editions)).billable
        listing = "\n".join(f"- {c}: {titles.get(c, 'no official title')}" for c in codes)
        note, _ = fit_note(chart.text)
        try:
            reply = self.client.chat(
                self.model, SYSTEM, self.instructions.format(note=note, codes=listing), SCHEMA)
            rows = json.loads(reply.content)["decisions"] if reply.finished else []
            answers = {normalize(row["code"]): row for row in rows}
        except (ModelTimeout, ValueError, KeyError, TypeError, AttributeError):
            answers = {}
        record = _plain(note)
        return [self._decide(code, answers.get(code), record) for code in codes]

    @staticmethod
    def _decide(code: str, answer: dict[str, Any] | None, record: str) -> Decision:
        if answer is None or not isinstance(answer.get("supported"), bool):
            return Decision(code, "missing", "llm")
        if not answer["supported"]:
            return Decision(code, "reject", "llm")
        quote = str(answer.get("quote", ""))
        score = quote_match(quote, record)
        if score < MIN_QUOTE_MATCH:
            return Decision(code, "reject", "quote", score=score)
        return Decision(code, "accept", quote=quote, score=score)
