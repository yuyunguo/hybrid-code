"""Invented charts for tests. No real patient text."""
from study.charts import Chart

TEXT = (
    "Chief complaint: cough. Patient has pneumonia and type 2 diabetes. "
    "Denies chest pain. Past medical history: appendicitis, resolved in childhood."
)


def chart(codes=("J189", "E119"), chart_id="c1", patient_id="p1", text=TEXT) -> Chart:
    return Chart(chart_id, patient_id, text, frozenset(codes), {}, frozenset({2020}))
