"""V3: the repaired rule-based auditor."""
from functools import lru_cache
from typing import Sequence

from study.charts import Chart
from study.context import Sentence, Support, find_support, read_sentences
from study.icd import conflicts, is_valid
from study.terms import is_acute, needs_wording, terms_for
from study.verify.base import Decision


class Symbolic:
    """Catalog, evidence, negation, history, and Excludes1 rules, in that order."""

    def __init__(self) -> None:
        self._read = lru_cache(maxsize=4)(read_sentences)

    def verify(self, chart: Chart, codes: Sequence[str]) -> list[Decision]:
        """Judge each code alone, then settle Excludes1 conflicts among those kept."""
        edition = max(chart.editions)
        sentences = self._read(chart.text)
        support: dict[str, Support] = {}
        layers = {code: self._judge(code, chart, edition, sentences, support) for code in codes}
        kept = [code for code in codes if layers[code] == "none"]
        for code in self._conflicting(kept, edition, support):
            layers[code] = "excludes1"
        return [
            Decision(code, "accept" if layers[code] == "none" else "reject", layers[code])
            for code in codes
        ]

    @staticmethod
    def _judge(
        code: str, chart: Chart, edition: int, sentences: list[Sentence],
        support: dict[str, Support],
    ) -> str:
        if not is_valid(code, set(chart.editions)):
            return "catalog"
        found = find_support(terms_for(code, edition), sentences)
        support[code] = found
        if found.current:
            return "none"
        if found.past:
            return "history" if is_acute(code) else "none"
        if found.negated:
            return "negation"
        return "evidence" if needs_wording(code) else "none"

    @staticmethod
    def _conflicting(kept: list[str], edition: int, support: dict[str, Support]) -> set[str]:
        """Of two codes that exclude each other, reject the less supported, or both if tied."""
        rejected: set[str] = set()
        for i, first in enumerate(kept):
            for second in kept[i + 1:]:
                if conflicts(first, second, edition):
                    a, b = support[first].current, support[second].current
                    rejected |= {first} if a < b else {second} if b < a else {first, second}
        return rejected
