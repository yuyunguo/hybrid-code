"""Choose the codes a physician reviews, blinded to where each came from."""
import os
from dataclasses import dataclass, replace
from typing import Literal, Optional, Sequence

import numpy as np

from study.charts import Chart
from study.icd import is_valid
from study.panel import Item
from study.plant import STRUCTURAL
from study.trials import Trial

CATEGORY = 3
Source = Literal["planted", "natural", "coded"]


@dataclass(frozen=True)
class SourceCounts:
    """How many codes to draw: per error class, per model, and human-assigned."""

    planted: int
    natural: int
    coded: int


PILOT_COUNTS = SourceCounts(planted=20, natural=20, coded=20)
# The physician judges this many of the codes above; local models judge them all.
PHYSICIAN_COUNTS = SourceCounts(planted=8, natural=10, coded=8)


@dataclass(frozen=True)
class ReviewItem:
    """One review question. Only `item_id` and `shown()` may reach the reviewer.

    Attributes:
        code: The code being studied.
        rival: A human-assigned code in the same category, shown beside it.
        swapped: Whether the rival is shown first.
    """

    item_id: int
    chart_id: str
    code: str
    source: Source
    group: str
    rival: Optional[str]
    swapped: bool

    def shown(self) -> tuple[str, ...]:
        """Return the code, or both codes in random order."""
        if self.rival is None:
            return (self.code,)
        return (self.rival, self.code) if self.swapped else (self.code, self.rival)


Draw = tuple[str, str, Optional[str]]


def _closest(code: str, codes: frozenset[str]) -> Optional[str]:
    """Return the human-assigned code sharing the longest start, at least the category."""
    same = sorted(c for c in codes if c[:CATEGORY] == code[:CATEGORY] and c != code)
    return max(same, key=lambda c: len(os.path.commonprefix([c, code])), default=None)


def _pools(
    charts: Sequence[Chart], trials: Sequence[Trial]
) -> dict[tuple[Source, str], list[Draw]]:
    by_id = {chart.chart_id: chart for chart in charts}
    pools: dict[tuple[Source, str], set[Draw]] = {}
    for trial in trials:
        chart = by_id[trial.chart_id]
        if trial.kind == "planted" and trial.target and trial.group not in STRUCTURAL:
            replaced = chart.codes - set(trial.codes)
            rival = min(replaced, default=None)
            pools.setdefault(("planted", trial.group), set()).add(
                (chart.chart_id, trial.target, rival))
        elif trial.kind == "natural":
            wrong = {
                c for c in trial.codes
                if c not in chart.codes and is_valid(c, set(chart.editions))}
            pools.setdefault(("natural", trial.group), set()).update(
                (chart.chart_id, code, _closest(code, chart.codes)) for code in wrong)
    pools[("coded", "coded")] = {(c.chart_id, code, None) for c in charts for code in c.codes}
    return {
        key: sorted(draws, key=lambda d: (d[0], d[1])) for key, draws in sorted(pools.items())}


def choose_review(
    charts: Sequence[Chart], trials: Sequence[Trial], counts: SourceCounts, seed: int
) -> list[ReviewItem]:
    """Draw codes at random from each source, then shuffle them together."""
    rng = np.random.default_rng(seed)
    sizes = {"planted": counts.planted, "natural": counts.natural, "coded": counts.coded}
    used: set[tuple[str, str]] = set()
    drawn: list[tuple[Source, str, Draw]] = []
    for (source, group), pool in _pools(charts, trials).items():
        free = [draw for draw in pool if draw[:2] not in used]
        for i in rng.permutation(len(free))[:sizes[source]]:
            used.add(free[i][:2])
            drawn.append((source, group, free[i]))
    order = rng.permutation(len(drawn))
    swaps = rng.integers(2, size=len(drawn))
    return [
        ReviewItem(n, draw[0], draw[1], source, group, draw[2], bool(swap))
        for n, ((source, group, draw), swap) in enumerate(
            zip((drawn[i] for i in order), swaps), start=1)
    ]


def physician_share(
    items: Sequence[ReviewItem], counts: SourceCounts, seed: int
) -> list[ReviewItem]:
    """Draw the physician's codes at random within each group, renumbered from 1."""
    rng = np.random.default_rng(seed)
    sizes = {"planted": counts.planted, "natural": counts.natural, "coded": counts.coded}
    kept: list[ReviewItem] = []
    for source, group in sorted({(item.source, item.group) for item in items}):
        pool = [item for item in items if (item.source, item.group) == (source, group)]
        kept += [pool[i] for i in rng.permutation(len(pool))[:sizes[source]]]
    kept.sort(key=lambda item: item.item_id)
    return [replace(item, item_id=n) for n, item in enumerate(kept, start=1)]


def with_coded(items: Sequence[ReviewItem], coded: Sequence[Item]) -> list[ReviewItem]:
    """Add human-assigned codes as single questions, skipping any already present."""
    present = {(item.chart_id, item.code) for item in items}
    extra = [c for c in coded if (c.chart_id, c.code) not in present]
    return [*items, *(
        ReviewItem(n, c.chart_id, c.code, "coded", "coded", None, False)
        for n, c in enumerate(extra, start=len(items) + 1))]


def search_list(items: Sequence[ReviewItem]) -> list[Item]:
    """Return each code to search once, grouped by chart so the server can reuse the record."""
    wanted = {(item.chart_id, code) for item in items for code in item.shown()}
    return [Item(chart_id, code) for chart_id, code in sorted(wanted)]
