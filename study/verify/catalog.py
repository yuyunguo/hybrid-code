"""V1: reject codes that are not billable in the chart's edition."""
from typing import Sequence

from study.charts import Chart
from study.icd import is_valid
from study.verify.base import Decision


class Catalog:
    """Code list lookup."""

    def verify(self, chart: Chart, codes: Sequence[str]) -> list[Decision]:
        """Accept only codes that are valid in a plausible edition."""
        return [
            Decision(code, "accept") if is_valid(code, set(chart.editions))
            else Decision(code, "reject", "catalog")
            for code in codes
        ]
