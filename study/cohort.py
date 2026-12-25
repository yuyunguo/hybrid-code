"""MIMIC-IV charts with native ICD-10-CM codes."""
from typing import Collection, Optional

import numpy as np
import pandas as pd
from psycopg2.extensions import connection

from study.charts import Chart
from study.config import StudyConfig
from study.db import connect
from study.icd import editions_for, normalize

CONFIG = StudyConfig()
SPLIT_FILE = CONFIG.data_dir / "external" / "mimiciv_icd10_split.feather"

_MIXED = """
    SELECT hadm_id FROM mimic_hosp.diagnoses_icd
    GROUP BY hadm_id HAVING count(DISTINCT icd_version) > 1"""
_CHARTS = """
    SELECT n.hadm_id, n.subject_id, n.text, p.anchor_year, p.anchor_year_group,
           extract(year FROM a.admittime)::int,
           array(SELECT DISTINCT trim(d.icd_code) FROM mimic_hosp.diagnoses_icd d
                 WHERE d.hadm_id = n.hadm_id AND d.icd_version = 10)
    FROM mimiciv_note.discharge n
    JOIN mimic_core.admissions a ON a.hadm_id = n.hadm_id
    JOIN mimic_core.patients p ON p.subject_id = n.subject_id
    WHERE n.hadm_id = ANY(%s)"""


def sample_ids(
    splits: pd.DataFrame, split: str, n: int, seed: int, exclude: Collection[int]
) -> list[int]:
    """Return up to n admission IDs in random order from one published split."""
    if split not in set(splits["split"]):
        raise ValueError(f"Unknown split: {split}")
    ids = np.sort(splits.loc[splits["split"] == split, "_id"].to_numpy())
    ids = ids[~np.isin(ids, list(exclude))]
    return [int(i) for i in np.random.default_rng(seed).permutation(ids)[:n]]


def mixed_version_ids(conn: connection) -> set[int]:
    """Return admissions coded with both ICD-9 and ICD-10."""
    with conn.cursor() as cur:
        cur.execute(_MIXED)
        return {row[0] for row in cur}


def load_mimiciv(split: str, n: int, seed: int, conn: Optional[connection] = None) -> list[Chart]:
    """Load n charts from a published split, in sampled order."""
    own = conn is None
    conn = conn or connect("mimiciv")
    try:
        ids = sample_ids(pd.read_feather(SPLIT_FILE), split, n, seed, mixed_version_ids(conn))
        with conn.cursor() as cur:
            cur.execute(_CHARTS, (ids,))
            rows = {row[0]: row for row in cur}
    finally:
        if own:
            conn.close()
    return [_to_chart(rows[i]) for i in ids if i in rows and rows[i][6]]


def _to_chart(row: tuple) -> Chart:
    hadm_id, subject_id, text, anchor_year, group, admit_year, codes = row
    return Chart(
        chart_id=str(hadm_id),
        patient_id=str(subject_id),
        text=text,
        codes=frozenset(normalize(code) for code in codes),
        evidence={},
        editions=frozenset(editions_for(anchor_year, group, admit_year)),
    )
