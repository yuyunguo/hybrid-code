"""Facts about MDACE charts for the tables: codes, sizes, and patient groups. No note text."""
from typing import Mapping, Optional, Sequence

import pandas as pd
from psycopg2.extensions import connection

from study.charts import Chart

Demographics = Mapping[str, tuple[int, str, Optional[str]]]

# MIMIC-III shifts birth dates of patients over 89, so they appear about 300 years old.
AGE_STARTS = ((80, "80+"), (65, "65-79"), (45, "45-64"), (18, "18-44"))
RACE_STARTS = (
    ("WHITE", "White"), ("PORTUGUESE", "White"), ("BLACK", "Black"),
    ("HISPANIC", "Hispanic or Latino"), ("SOUTH AMERICAN", "Hispanic or Latino"),
    ("ASIAN", "Asian"), ("UNKNOWN", "Unknown"), ("UNABLE", "Unknown"), ("PATIENT DECLINED", "Unknown"),
)
_DEMOGRAPHICS = """
    SELECT a.hadm_id, extract(year FROM age(a.admittime, p.dob))::int, p.gender, a.ethnicity
    FROM mimiciii.admissions a JOIN mimiciii.patients p ON p.subject_id = a.subject_id
    WHERE a.hadm_id = ANY(%s)"""


def age_group(age: int) -> str:
    """Return the age band."""
    return next((name for start, name in AGE_STARTS if age >= start), "<18")


def race_group(raw: Optional[str]) -> str:
    """Return the race and ethnicity group for a MIMIC-III entry."""
    text = (raw or "UNKNOWN").upper()
    return next((name for start, name in RACE_STARTS if text.startswith(start)), "Other")


def load_demographics(charts: Sequence[Chart], conn: connection) -> Demographics:
    """Return age, sex, and recorded race and ethnicity by chart."""
    with conn.cursor() as cur:
        cur.execute(_DEMOGRAPHICS, ([int(chart.chart_id) for chart in charts],))
        return {str(hadm_id): (age, sex, race) for hadm_id, age, sex, race in cur}


def chart_facts(charts: Sequence[Chart], demographics: Demographics) -> pd.DataFrame:
    """Return one row per chart, without its text."""
    rows = []
    for chart in charts:
        age, sex, race = demographics[chart.chart_id]
        rows.append({
            "chart_id": chart.chart_id, "patient_id": chart.patient_id,
            "edition": max(chart.editions), "characters": len(chart.text),
            "codes": " ".join(sorted(chart.codes)), "age": age_group(age), "sex": sex,
            "race": race_group(race),
        })
    return pd.DataFrame(rows)
