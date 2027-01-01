"""Rejection rates among codes a physician confirmed as errors (analysis plan 2)."""
import math
from dataclasses import dataclass
from typing import Mapping, Sequence

import numpy as np
import pandas as pd

from study.confirm_sample import Draw
from study.final import natural_errors, semantic_plants

MIN_CONFIRMED = 10
BATCH = 500
Answers = Mapping[tuple[str, str], str]


class NotEstimable(RuntimeError):
    """Too few confirmed errors to compare the groups."""


@dataclass(frozen=True)
class Share:
    """A weighted share with its 95% interval."""

    est: float
    lo: float
    hi: float
    dropped: int


@dataclass(frozen=True)
class ConfirmedGap:
    """Inserted minus natural rejection rate among confirmed errors."""

    est: float
    lo: float
    hi: float
    planted: float
    natural: float
    dropped: int


@dataclass(frozen=True)
class _Group:
    """Counts by patient for one error class or model. Index 1 is rejected, 0 accepted."""

    codes: np.ndarray
    reviewed: np.ndarray
    labeled: np.ndarray

    def masses(self, weights: np.ndarray) -> np.ndarray:
        """Return the share of all codes that is (accepted, rejected) and has the label."""
        codes, reviewed, labeled = (
            np.einsum("bp,pv->bv", weights, part)
            for part in (self.codes, self.reviewed, self.labeled))
        with np.errstate(invalid="ignore", divide="ignore"):
            size = codes / codes.sum(axis=1, keepdims=True)
            return np.where(codes == 0, 0.0, size * labeled / reviewed)


def _require_answers(draws: Sequence[Draw], answers: Answers) -> None:
    missing = sum((d.chart_id, d.code) not in answers for d in draws)
    if missing:
        raise ValueError(f"{missing} codes have no answer yet")


def _groups(
    codes: pd.DataFrame, draws: Sequence[Draw], answers: Answers, kind: str,
    labels: frozenset[str], removed: frozenset[str], patients: Sequence[str],
) -> list[_Group]:
    """Count codes, reviewed codes, and labeled codes. Draws outside `codes` are ignored."""
    frame = semantic_plants(codes) if kind == "planted" else natural_errors(codes)
    row_of = {patient: i for i, patient in enumerate(patients)}
    groups = []
    for name, part in frame.groupby("group"):
        counts = np.zeros((3, len(patients), 2))
        place = {}
        for chart, code, patient, rejected in zip(
                part["chart_id"], part["code"], part["patient_id"], part["V3"]):
            place[(chart, code)] = (row_of[patient], int(rejected))
            counts[0][place[(chart, code)]] += 1
        for draw in draws:
            key = (draw.chart_id, draw.code)
            drawn = any(s.kind == kind and s.group == name for s in draw.strata)
            if drawn and key in place and answers[key] not in removed:
                counts[1][place[key]] += 1
                counts[2][place[key]] += answers[key] in labels
        groups.append(_Group(*counts))
    return groups


def _weights(n: int, n_boot: int, seed: int) -> list[np.ndarray]:
    """Return patient weights: the data as they are, then the bootstrap samples."""
    rng = np.random.default_rng(seed)
    return [np.ones((1, n))] + [
        rng.multinomial(n, np.full(n, 1 / n), size=min(BATCH, n_boot - i)).astype(float)
        for i in range(0, n_boot, BATCH)]


def _sensitivity(groups: Sequence[_Group], weights: np.ndarray) -> np.ndarray:
    rates = []
    for group in groups:
        mass = group.masses(weights)
        with np.errstate(invalid="ignore", divide="ignore"):
            rates.append(mass[:, 1] / mass.sum(axis=1))
    return np.mean(rates, axis=0)


def _interval(draws: np.ndarray) -> tuple[float, float, int]:
    good = draws[np.isfinite(draws)]
    if not len(good):
        return math.nan, math.nan, len(draws)
    lo, hi = np.percentile(good, [2.5, 97.5])
    return float(lo), float(hi), len(draws) - len(good)


def confirmed_gap(
    codes: pd.DataFrame, draws: Sequence[Draw], answers: Answers, errors: frozenset[str],
    removed: frozenset[str], n_boot: int, seed: int,
) -> ConfirmedGap:
    """H3: inserted minus natural rejection rate among codes answered as `errors`.

    Raises:
        ValueError: If a drawn code has no answer.
        NotEstimable: If either kind has fewer than 10 confirmed errors.
    """
    _require_answers(draws, answers)
    patients = sorted(codes["patient_id"].unique())
    arms = [_groups(codes, draws, answers, kind, errors, removed, patients)
            for kind in ("planted", "natural")]
    if min(sum(g.labeled.sum() for g in arm) for arm in arms) < MIN_CONFIRMED:
        raise NotEstimable("Fewer than 10 confirmed errors in a group")
    rates = np.concatenate([
        np.stack([_sensitivity(arm, weights) for arm in arms], axis=1)
        for weights in _weights(len(patients), n_boot, seed)])
    if not np.isfinite(rates[0]).all():
        raise NotEstimable("A stratum has codes but no reviewed ones")
    lo, hi, dropped = _interval(rates[1:, 0] - rates[1:, 1])
    planted, natural = map(float, rates[0])
    return ConfirmedGap(planted - natural, lo, hi, planted, natural, dropped)


def share_judged(
    codes: pd.DataFrame, draws: Sequence[Draw], answers: Answers, kind: str,
    labels: frozenset[str], n_boot: int, seed: int,
) -> Share:
    """Return the share of all inserted or natural codes that would get these answers."""
    _require_answers(draws, answers)
    patients = sorted(codes["patient_id"].unique())
    groups = _groups(codes, draws, answers, kind, labels, frozenset(), patients)
    values = np.concatenate([
        np.mean([g.masses(weights).sum(axis=1) for g in groups], axis=0)
        for weights in _weights(len(patients), n_boot, seed)])
    return Share(float(values[0]), *_interval(values[1:]))


def reviewer_check(draws: Sequence[Draw], answers: Answers) -> float:
    """Return the share of human-assigned codes the reviewer called correct."""
    _require_answers(draws, answers)
    human = [d for d in draws if any(s.kind == "reference" for s in d.strata)]
    return float(np.mean([answers[(d.chart_id, d.code)] == "correct" for d in human]))
