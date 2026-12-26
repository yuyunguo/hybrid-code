"""Find the chart lines a reviewer needs to judge one code.

The search lists lines; it gives no opinion. Two local models and a keyword
search each contribute, and the search is tested against the passages that
MDACE's human annotators marked. Only line numbers are saved, never text.
"""
import json
import logging
import re
from collections import Counter
from pathlib import Path
from typing import Any, Optional, Protocol, Sequence

from study.charts import Chart, Span
from study.icd import load_edition
from study.ollama import ModelTimeout, Reply
from study.panel import Item
from study.terms import terms_for, tokens, weight
from study.trials import append_row, read_rows

logger = logging.getLogger(__name__)

CONTEXT_LINES = 2
MAX_EXCERPTS = 12
MIN_WORDING = 0.5
MAX_LISTED = 30
# Leaves room for line numbers and the reply in a 32,768-token context.
PART_CHARS = 60_000
SYSTEM = "You find passages in hospital records. You do not judge whether a code is right."
INSTRUCTIONS = (
    "<record>\n{record}\n</record>\n\n"
    "Diagnosis code: {code}, {title}\n\n"
    "List the numbers of all lines a reviewer should read to decide whether this code fits the "
    "patient. Include lines that name the condition or a synonym or abbreviation of it; lines "
    "that deny it, rule it out, or describe it as past; lines that state a different type, site, "
    "or severity; and its key findings, test results, and treatments. Put the most relevant "
    "lines first. Return an empty list if no line is relevant."
)
SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {"lines": {
        "type": "array", "items": {"type": "integer"}, "maxItems": MAX_LISTED}},
    "required": ["lines"],
}


class ChatClient(Protocol):
    """What the search needs from a model client."""

    def chat(self, model: str, system: str, user: str, schema: dict[str, Any]) -> Reply:
        """Send one request."""


def chart_lines(text: str) -> list[Span]:
    """Return the position of every line that is not blank."""
    return [m.span() for m in re.finditer(r"[^\n]*\S[^\n]*", text)]


def keyword_lines(chart: Chart, code: str, phrases: Sequence[str]) -> list[int]:
    """Return lines holding official wording for the code, or the given phrases.

    Each line is read with the next one, because notes wrap mid-sentence.
    """
    spans = chart_lines(chart.text)
    texts = [chart.text[b:e].lower() for b, e in spans]
    words = [set(tokens(text)) for text in texts]
    terms = [
        (term, sum(map(weight, term))) for term in terms_for(code, max(chart.editions))]
    patterns = [re.compile(rf"\b{re.escape(phrase)}\b") for phrase in phrases]
    found = []
    for i, own in enumerate(words):
        both = own | (words[i + 1] if i + 1 < len(words) else set())
        joined = " ".join(" ".join(texts[i:i + 2]).split())
        worded = any(
            term & own and sum(weight(w) for w in term & both) >= MIN_WORDING * total
            for term, total in terms)
        if worded or any(
            m.start() < len(" ".join(texts[i].split()))
            for p in patterns for m in p.finditer(joined)
        ):
            found.append(i)
    return found


def _parts(chart: Chart) -> list[str]:
    """Return the numbered record, split between lines only if it is too long."""
    parts: list[list[str]] = [[]]
    size = 0
    for number, (begin, end) in enumerate(chart_lines(chart.text), start=1):
        line = f"{number}| {chart.text[begin:end]}"
        if parts[-1] and size + len(line) > PART_CHARS:
            parts.append([])
            size = 0
        parts[-1].append(line)
        size += len(line) + 1
    return ["\n".join(part) for part in parts]


def model_lines(
    chart: Chart, code: str, model: str, client: ChatClient
) -> Optional[list[int]]:
    """Return the lines a model lists, best first, or None if a reply was unusable."""
    title = load_edition(max(chart.editions)).billable.get(code, "no official title")
    count = len(chart_lines(chart.text))
    found: list[int] = []
    for part in _parts(chart):
        try:
            reply = client.chat(
                model, SYSTEM, INSTRUCTIONS.format(record=part, code=code, title=title), SCHEMA)
            if not reply.finished:
                return None
            found += [int(number) - 1 for number in json.loads(reply.content)["lines"]]
        except (ModelTimeout, ValueError, KeyError, TypeError):
            return None
    return [i for i in dict.fromkeys(found) if 0 <= i < count]


def excerpts(text: str, searches: Sequence[Sequence[int]]) -> list[Span]:
    """Return up to MAX_EXCERPTS passages in chart order, from lines listed by any search.

    Lines listed by more searches come first, then lines ranked higher by a search.
    """
    spans = chart_lines(text)
    votes = Counter(i for lines in searches for i in set(lines))
    rank = {i: min(list(s).index(i) for s in searches if i in s) for i in votes}
    chosen: list[Span] = []
    for i in sorted(votes, key=lambda i: (-votes[i], rank[i], i)):
        first, last = max(0, i - CONTEXT_LINES), min(len(spans) - 1, i + CONTEXT_LINES)
        merged = _merge([*chosen, (spans[first][0], spans[last][1])])
        if len(merged) <= MAX_EXCERPTS:
            chosen = merged
    return chosen


def _merge(spans: Sequence[Span]) -> list[Span]:
    merged: list[Span] = []
    for begin, end in sorted(spans):
        if merged and begin <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((begin, end))
    return merged


def passages_found(marked: Sequence[Span], shown: Sequence[Span]) -> int:
    """Count human-marked passages that overlap an excerpt."""
    return sum(any(b < end and begin < e for begin, end in shown) for b, e in marked)


def search_items(
    items: Sequence[Item], charts: Sequence[Chart], model: str, client: ChatClient, path: Path
) -> None:
    """Search for each code with one model, saving line numbers as it goes."""
    by_id = {chart.chart_id: chart for chart in charts}
    done = {(r["chart_id"], r["code"]) for r in read_rows(path) if r["model"] == model}
    for item in items:
        if (item.chart_id, item.code) not in done:
            lines = model_lines(by_id[item.chart_id], item.code, model, client)
            append_row(path, {"model": model, "chart_id": item.chart_id, "code": item.code,
                              "lines": lines})
    logger.info("%s: %d codes searched", model, len(items))
