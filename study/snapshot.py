"""Save decisions and chart facts without note text, so results need no note database."""
import argparse
import logging
from pathlib import Path
from typing import Sequence

import pandas as pd
from psycopg2.extensions import connection

from study.chart_facts import Demographics, chart_facts, load_demographics
from study.charts import Chart
from study.db import connect
from study.icd import is_valid
from study.run import CONFIG, load_charts
from study.trials import tabulate

logger = logging.getLogger(__name__)

_MIMICIV = """
    SELECT a.hadm_id, p.anchor_age + extract(year FROM a.admittime)::int - p.anchor_year,
           p.gender, a.race
    FROM mimic_core.admissions a JOIN mimic_core.patients p ON p.subject_id = a.subject_id
    WHERE a.hadm_id = ANY(%s)"""


def load_mimiciv_demographics(charts: Sequence[Chart], conn: connection) -> Demographics:
    """Return age, sex, and recorded race and ethnicity by MIMIC-IV chart."""
    with conn.cursor() as cur:
        cur.execute(_MIMICIV, ([int(chart.chart_id) for chart in charts],))
        return {str(hadm_id): (age, sex, race) for hadm_id, age, sex, race in cur}


def _with_validity(charts: Sequence[Chart], decisions: pd.DataFrame) -> pd.DataFrame:
    """Mark which codes are valid in the chart's plausible editions."""
    editions = {chart.chart_id: set(chart.editions) for chart in charts}
    valid = [is_valid(code, editions[c]) for code, c in zip(decisions["code"], decisions["chart_id"])]
    return decisions.assign(valid=valid)


def save_plm(charts: Sequence[Chart], source: Path, folder: Path, part: str) -> None:
    """Write PLM-ICD decisions, which are kept apart from the generators' decisions."""
    decisions = _with_validity(charts, tabulate(charts, source))
    decisions.to_csv(folder / f"mimiciv_plm_{part}_decisions.csv", index=False)


def save_tables(
    charts: Sequence[Chart], demographics: Demographics, decisions: pd.DataFrame,
    folder: Path, name: str,
) -> None:
    """Write one table of charts and one of decisions."""
    folder.mkdir(parents=True, exist_ok=True)
    chart_facts(charts, demographics).to_csv(folder / f"{name}_charts.csv", index=False)
    _with_validity(charts, decisions).to_csv(folder / f"{name}_decisions.csv", index=False)
    logger.info("%s: %d charts, %d decisions", name, len(charts), len(decisions))


def main() -> None:
    """Save the tables for one dataset and part."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", choices=["mimiciv", "mdace"], required=True)
    parser.add_argument("--part", choices=["dev", "confirm", "test"], required=True)
    parser.add_argument("--n", type=int, required=True)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    charts = load_charts(args.dataset, args.part, args.n)
    is_mdace = args.dataset == "mdace"
    conn = connect("mimiciii" if is_mdace else "mimiciv")
    try:
        groups = (load_demographics if is_mdace else load_mimiciv_demographics)(charts, conn)
    finally:
        conn.close()
    name = f"{args.dataset}_{args.part}"
    decisions = tabulate(charts, CONFIG.data_dir / "decisions" / f"{name}.jsonl")
    save_tables(charts, groups, decisions, CONFIG.data_dir / "tables", name)
    plm = CONFIG.data_dir / "plm_icd" / f"decisions_{args.part}.jsonl"
    if not is_mdace and plm.exists():
        save_plm(charts, plm, CONFIG.data_dir / "tables", args.part)


if __name__ == "__main__":
    main()
