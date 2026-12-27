"""Descriptive comparison: PLM-ICD codes on MIMIC-IV, before and after the rules.

Its output has its own folder. In the main folder, the LLM verifier would pick
it up, which the analysis plan does not include.
"""
import argparse
import logging
from dataclasses import asdict
from pathlib import Path
from typing import Protocol, Sequence

from study.charts import Chart
from study.generate import Generation
from study.run import CONFIG, load_charts
from study.trials import append_row, natural_trials, read_rows, run_trials
from study.verify import AcceptAll, Catalog, Symbolic, Verifier

logger = logging.getLogger(__name__)

NAME = "plm-icd"
FOLDER = CONFIG.data_dir / "plm_icd"
VERIFIERS = ("V0", "V1", "V3")


class Coder(Protocol):
    """A model that proposes codes for one chart."""

    def generate(self, chart: Chart) -> Generation:
        """Propose codes."""


def propose(charts: Sequence[Chart], model: Coder, path: Path) -> None:
    """Save proposed codes for each chart that has none yet."""
    done = {row["chart_id"] for row in read_rows(path)}
    for chart in charts:
        if chart.chart_id not in done:
            append_row(path, {
                "chart_id": chart.chart_id, "model": NAME, **asdict(model.generate(chart))})
    logger.info("%s: %d charts on file", NAME, len(charts))


def main() -> None:
    """Propose codes with PLM-ICD, then check them with the rules."""
    from study.plm_icd import PlmIcd

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", choices=["confirm", "test"], required=True)
    parser.add_argument("--n", type=int, required=True)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    charts = load_charts("mimiciv", args.part, args.n)
    codes, decisions = (FOLDER / f"{kind}_{args.part}.jsonl" for kind in ("codes", "decisions"))
    propose(charts, PlmIcd(), codes)
    trials = natural_trials(charts, read_rows(codes))
    makers: dict[str, type[Verifier]] = {"V0": AcceptAll, "V1": Catalog, "V3": Symbolic}
    for name in VERIFIERS:
        run_trials(trials, charts, name, makers[name](), decisions)


if __name__ == "__main__":
    main()
