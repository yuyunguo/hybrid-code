"""Shared types, V0 (accept everything), and V5 (either verifier rejects)."""
from dataclasses import dataclass, field
from typing import Literal, Optional, Protocol, Sequence

from study.charts import Chart

Verdict = Literal["accept", "reject", "missing"]


@dataclass(frozen=True)
class Decision:
    """One verdict. The quote is chart text, so it is hidden when printed."""

    code: str
    verdict: Verdict
    layer: str = "none"
    quote: Optional[str] = field(default=None, repr=False)
    score: Optional[float] = None


class Verifier(Protocol):
    """Judges each proposed code for one chart, in order."""

    def verify(self, chart: Chart, codes: Sequence[str]) -> list[Decision]:
        """Return exactly one decision per code."""


class AcceptAll:
    """V0."""

    def verify(self, chart: Chart, codes: Sequence[str]) -> list[Decision]:
        """Accept every code."""
        return [Decision(code, "accept") for code in codes]


class Combined:
    """V5: reject if either part rejects; missing if one part gave no verdict."""

    def __init__(self, first: Verifier, second: Verifier) -> None:
        self.first, self.second = first, second

    def verify(self, chart: Chart, codes: Sequence[str]) -> list[Decision]:
        """Merge the two verdicts for each code."""
        pairs = zip(self.first.verify(chart, codes), self.second.verify(chart, codes))
        return [self._merge(a, b) for a, b in pairs]

    @staticmethod
    def _merge(first: Decision, second: Decision) -> Decision:
        for verdict in ("reject", "missing"):
            for decision in (first, second):
                if decision.verdict == verdict:
                    return decision
        return first
