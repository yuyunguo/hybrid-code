"""Estimates with patient-level bootstrap intervals.

A rejected code counts as detected. Codes with no verdict count as not rejected.
Groups (error classes or generators) are weighted equally.
"""
from dataclasses import dataclass
from math import erfc, sqrt
from typing import Sequence

import numpy as np
import pandas as pd

BATCH = 1_000


@dataclass(frozen=True)
class Estimate:
    """A point estimate with its 95% interval and two-sided P value against zero."""

    est: float
    lo: float
    hi: float
    p: float


def _tables(frame: pd.DataFrame, patients: pd.Index) -> tuple[np.ndarray, np.ndarray]:
    """Return rejected and total counts by patient (rows) and group (columns)."""
    grouped = frame.astype({"rejected": float}).groupby(["patient_id", "group"])["rejected"]
    hits = grouped.sum().unstack(fill_value=0.0).reindex(patients, fill_value=0.0)
    totals = grouped.size().unstack(fill_value=0).reindex(patients, fill_value=0)
    return hits.to_numpy(float), totals.to_numpy(float)


def _mean_rate(weights: np.ndarray, table: tuple[np.ndarray, np.ndarray]) -> np.ndarray:
    hits, totals = (np.einsum("bp,pg->bg", weights, part) for part in table)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.nanmean(hits / totals, axis=1)


def _bootstrap(
    frames: Sequence[pd.DataFrame], signs: Sequence[float], n_boot: int, seed: int
) -> Estimate:
    """Estimate a signed sum of rates, resampling the same patients in every frame."""
    patients = pd.Index(sorted(set().union(*(f["patient_id"] for f in frames))), name="patient_id")
    tables = [_tables(frame, patients) for frame in frames]
    n = len(patients)

    def value(weights: np.ndarray) -> np.ndarray:
        return sum(
            (sign * _mean_rate(weights, table) for sign, table in zip(signs, tables)),
            start=np.zeros(len(weights)),
        )

    rng = np.random.default_rng(seed)
    draws = np.concatenate([
        value(rng.multinomial(n, np.full(n, 1 / n), size=min(BATCH, n_boot - i)).astype(float))
        for i in range(0, n_boot, BATCH)
    ])
    est = float(value(np.ones((1, n)))[0])
    lo, hi = np.nanpercentile(draws, [2.5, 97.5])
    error = float(np.nanstd(draws, ddof=1))
    p = erfc(abs(est) / error / sqrt(2)) if error > 0 else float(est == 0)
    return Estimate(est, float(lo), float(hi), p)


def rate(frame: pd.DataFrame, n_boot: int, seed: int) -> Estimate:
    """Return the share rejected, averaged over groups."""
    return _bootstrap([frame], [1], n_boot, seed)


def sensitivity_difference(
    planted: pd.DataFrame, natural: pd.DataFrame, n_boot: int, seed: int
) -> Estimate:
    """H1: planted minus natural sensitivity, resampling the same patients in both."""
    return _bootstrap([planted, natural], [1, -1], n_boot, seed)


def verifier_difference(decisions: pd.DataFrame, n_boot: int, seed: int) -> Estimate:
    """H2: second minus first verifier's rejection rate on the same codes."""
    group = decisions["group"] if "group" in decisions else "all"
    base = decisions[["patient_id"]].assign(group=group)
    frames = [base.assign(rejected=decisions[name]) for name in ("second", "first")]
    return _bootstrap(frames, [1, -1], n_boot, seed)


def specificity_and_sensitivity(
    decisions: pd.DataFrame, n_boot: int, seed: int
) -> dict[str, Estimate]:
    """Return both rates for rows with `correct` and `verdict` columns."""
    group = decisions["group"] if "group" in decisions else "all"
    rows = decisions.assign(rejected=decisions["verdict"] == "reject", group=group)
    wrong = rate(rows[~rows["correct"]], n_boot, seed)
    right = rate(rows[rows["correct"]], n_boot, seed)
    return {
        "sensitivity": wrong,
        "specificity": Estimate(1 - right.est, 1 - right.hi, 1 - right.lo, right.p),
    }


def layer_unique_detections(caught: pd.DataFrame) -> pd.Series:
    """Count wrong codes caught by exactly one layer. Columns are layers, rows codes."""
    alone = caught.astype(bool)
    return alone[alone.sum(axis=1) == 1].sum().astype(int)


def holm(p: Sequence[float]) -> list[float]:
    """Return Holm-adjusted P values in the original order."""
    order = np.argsort(p)
    adjusted, running = [0.0] * len(p), 0.0
    for rank, index in enumerate(order):
        running = max(running, min(1.0, (len(p) - rank) * p[index]))
        adjusted[index] = running
    return adjusted
