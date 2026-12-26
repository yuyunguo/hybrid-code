"""Join the evidence searches and check them before the review opens."""
import logging
from functools import lru_cache
from typing import Any, Sequence

from study.charts import Chart
from study.evidence import excerpts, keyword_lines, passages_found
from study.mentions import phrases_by_code
from study.panel import Item
from study.review import Searches, require_recall

logger = logging.getLogger(__name__)
CATEGORY = 3


class MissingSearch(RuntimeError):
    """A model has not searched for a code that is about to be shown."""


def all_searches(
    items: Sequence[Item], charts: Sequence[Chart], every: Sequence[Chart],
    rows: Sequence[dict[str, Any]], models: Sequence[str],
) -> dict[tuple[str, str], list[list[int]]]:
    """Return the lines from the keyword search and each model, by chart and code.

    Wording borrowed from annotators comes only from other patients. A failed
    model reply counts as no lines, and is logged by count.
    """
    by_id = {chart.chart_id: chart for chart in charts}
    saved = {(r["model"], r["chart_id"], r["code"]): r["lines"] for r in rows}

    @lru_cache(maxsize=None)
    def borrowed(patient_id: str) -> dict[str, tuple[str, ...]]:
        return phrases_by_code([c for c in every if c.patient_id != patient_id])

    found, failed = {}, 0
    for item in items:
        chart = by_id[item.chart_id]
        phrases = sorted({
            phrase for code, wording in borrowed(chart.patient_id).items()
            if code[:CATEGORY] == item.code[:CATEGORY] for phrase in wording})
        searches = [keyword_lines(chart, item.code, phrases)]
        for model in models:
            key = (model, item.chart_id, item.code)
            if key not in saved:
                raise MissingSearch(f"{model} has not searched every code; run the search step")
            failed += saved[key] is None
            searches.append(saved[key] or [])
        found[(item.chart_id, item.code)] = searches
    logger.info("Model searches with no usable reply: %d", failed)
    return found


def check_search(
    items: Sequence[Item], charts: Sequence[Chart], searches: Searches
) -> tuple[int, int]:
    """Return marked passages found and marked in total; stop if too few were found."""
    by_id = {chart.chart_id: chart for chart in charts}
    found = marked = 0
    for item in items:
        chart = by_id[item.chart_id]
        shown = excerpts(chart.text, searches[(item.chart_id, item.code)])
        found += passages_found(chart.evidence[item.code], shown)
        marked += len(chart.evidence[item.code])
    logger.info("Evidence search shows %d of %d human-marked passages", found, marked)
    require_recall(found, marked)
    return found, marked
