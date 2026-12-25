"""Plant one known error in a chart's reference codes.

This module must stay independent of the verifiers it is used to test. Denied
and past conditions arrive as labeled mentions, not from cue-word lists here.
"""
import string
from dataclasses import dataclass
from itertools import combinations
from typing import Iterable, Literal, Mapping, Optional

from numpy.random import Generator

from study.charts import Chart
from study.icd import EDITIONS, conflicts, excludes1, is_valid, load_edition

ERROR_CLASSES = (
    "nonexistent", "excludes1", "specificity", "negated", "historical", "unsupported",
)
STRUCTURAL = frozenset({"nonexistent", "excludes1"})
MentionLabel = Literal["denied", "past", "current", "unclear"]


@dataclass(frozen=True)
class Mention:
    """A condition named in a chart, with how the chart describes it."""

    code: str
    label: MentionLabel


@dataclass(frozen=True)
class PlantContext:
    """What planting needs beyond the chart itself.

    Attributes:
        pool: Codes from real charts, repeated by frequency.
        phrases: Lower-case wording that human annotators marked for each code.
        mentions: Labeled mentions by chart ID.
    """

    pool: tuple[str, ...]
    phrases: Mapping[str, tuple[str, ...]]
    mentions: Mapping[str, tuple[Mention, ...]]


@dataclass(frozen=True)
class PlantedChart:
    """A chart whose code list contains exactly one planted error."""

    chart: Chart
    error_class: str
    code: str
    codes: frozenset[str]


def _choose(options: Iterable[str], rng: Generator) -> Optional[str]:
    ordered = sorted(options)
    return ordered[rng.integers(len(ordered))] if ordered else None


def _conflicts_with_chart(code: str, codes: Iterable[str], chart: Chart) -> bool:
    return any(conflicts(code, other, year) for other in codes for year in chart.editions)


def _nonexistent(chart: Chart, rng: Generator) -> Optional[str]:
    """Change the last character of a reference code so that no edition has it."""
    options = {
        code[:-1] + last
        for code in chart.codes if len(code) > 3
        for last in string.digits + string.ascii_uppercase
    }
    return _choose((c for c in options if not is_valid(c, set(EDITIONS))), rng)


def _excludes1(chart: Chart, rng: Generator, context: PlantContext) -> Optional[str]:
    """Add a code seen in real charts that an Excludes1 note bars."""
    year = max(chart.editions)
    if any(conflicts(a, b, year) for a, b in combinations(chart.codes, 2)):
        return None
    barred = {other for code in chart.codes for other in excludes1(code, year)}
    options = [code for code in context.pool if code in barred and code not in chart.codes]
    return _choose(options, rng)


def _from_mentions(
    chart: Chart, label: str, rng: Generator, context: PlantContext
) -> Optional[str]:
    mentions = context.mentions.get(chart.chart_id, ())
    current = {m.code[:3] for m in mentions if m.label == "current"}
    current |= {code[:3] for code in chart.codes}
    options = {m.code for m in mentions if m.label == label and m.code[:3] not in current}
    return _choose((c for c in options if _is_clean(c, chart)), rng)


def _unsupported(chart: Chart, rng: Generator, context: PlantContext) -> Optional[str]:
    """Add a frequency-matched code whose known wording never appears."""
    text = chart.text.lower()
    categories = {code[:3] for code in chart.codes}
    allowed = {
        code for code in set(context.pool)
        if code[:3] not in categories
        and not any(phrase in text for phrase in context.phrases.get(code, ()))
        and _is_clean(code, chart)
    }
    return _choose([code for code in context.pool if code in allowed], rng)


def _is_clean(code: str, chart: Chart) -> bool:
    """Return whether a code breaks no code-book rule in this chart."""
    return is_valid(code, set(chart.editions)) and not _conflicts_with_chart(
        code, chart.codes, chart
    )


def _specificity(chart: Chart, rng: Generator) -> Optional[tuple[str, str]]:
    """Swap a code for a valid sibling that differs in the last character."""
    billable = load_edition(max(chart.editions)).billable
    pairs = [
        f"{code}>{code[:-1]}{last}"
        for code in chart.codes if len(code) > 3
        for last in string.digits + string.ascii_uppercase
        if code[:-1] + last in billable and code[:-1] + last not in chart.codes
        and not _conflicts_with_chart(code[:-1] + last, chart.codes - {code}, chart)
    ]
    pair = _choose(pairs, rng)
    return (pair.split(">")[0], pair.split(">")[1]) if pair else None


def plant(
    chart: Chart, error_class: str, rng: Generator, context: PlantContext
) -> Optional[PlantedChart]:
    """Return a copy of the chart's codes with one planted error, or None.

    Raises:
        ValueError: If the error class is unknown.
    """
    if error_class == "specificity":
        pair = _specificity(chart, rng)
        if pair is None:
            return None
        removed, added = pair
        return PlantedChart(chart, error_class, added, (chart.codes - {removed}) | {added})
    makers = {
        "nonexistent": lambda: _nonexistent(chart, rng),
        "excludes1": lambda: _excludes1(chart, rng, context),
        "negated": lambda: _from_mentions(chart, "denied", rng, context),
        "historical": lambda: _from_mentions(chart, "past", rng, context),
        "unsupported": lambda: _unsupported(chart, rng, context),
    }
    if error_class not in makers:
        raise ValueError(f"Unknown error class: {error_class}")
    code = makers[error_class]()
    return PlantedChart(chart, error_class, code, chart.codes | {code}) if code else None
