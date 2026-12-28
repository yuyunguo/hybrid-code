"""Insert errors again with other seeds, to see how much the choice of codes matters."""
from typing import Sequence

import pandas as pd

from study.charts import Chart
from study.plant import STRUCTURAL, PlantContext
from study.trials import planted_trials
from study.verify.base import Verifier


def inserted_rates(
    charts: Sequence[Chart], context: PlantContext, seed: int, verifier: Verifier
) -> "pd.Series[float]":
    """Return the share of inserted semantic errors rejected, by error class."""
    by_id = {chart.chart_id: chart for chart in charts}
    rows = []
    for trial in planted_trials(charts, context, seed):
        if trial.group in STRUCTURAL:
            continue
        verdicts = {d.code: d.verdict for d in verifier.verify(by_id[trial.chart_id], trial.codes)}
        rows.append((trial.group, verdicts[str(trial.target)] == "reject"))
    return pd.DataFrame(rows, columns=["group", "rejected"]).groupby("group")["rejected"].mean()


def gaps_by_seed(
    charts: Sequence[Chart], context: PlantContext, natural: float, seeds: Sequence[int],
    verifier: Verifier,
) -> pd.DataFrame:
    """Return the mean inserted rate and its gap to the saved natural rate, one row per seed."""
    rows = []
    for seed in seeds:
        rates = inserted_rates(charts, context, seed, verifier)
        rows.append({"seed": seed, **rates.to_dict(), "inserted": float(rates.mean()),
                     "gap": float(rates.mean()) - natural})
    return pd.DataFrame(rows)
