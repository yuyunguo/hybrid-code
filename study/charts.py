"""Charts and patient-level splits."""
from dataclasses import dataclass
from typing import Mapping, Sequence

import numpy as np

Span = tuple[int, int]


@dataclass(frozen=True, repr=False)
class Chart:
    """One admission. Printing it shows sizes only, never text or identifiers."""

    chart_id: str
    patient_id: str
    text: str
    codes: frozenset[str]
    evidence: Mapping[str, tuple[Span, ...]]
    editions: frozenset[int]

    def __repr__(self) -> str:
        return f"Chart({len(self.codes)} codes, {len(self.text)} characters)"


def split(patients: Sequence[str], n_dev: int, seed: int) -> dict[str, str]:
    """Assign each distinct patient to "dev" or "test", independent of input order."""
    unique = sorted(set(patients))
    order = np.random.default_rng(seed).permutation(len(unique))
    dev = {unique[i] for i in order[:n_dev]}
    return {patient: "dev" if patient in dev else "test" for patient in unique}
