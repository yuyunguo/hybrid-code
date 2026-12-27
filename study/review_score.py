"""Score the review by rules fixed before any answer was saved (plan, amendments 13 and 14)."""
from typing import Literal, Mapping, Sequence

import numpy as np

MIN_CONFIRMED = 0.9
Verdict = Literal["wrong", "correct", "unsure"]
POINTS: dict[Verdict, float] = {"wrong": 1.0, "unsure": 0.5, "correct": 0.0}


def verdict(code: str, shown: Sequence[str], answer: str) -> Verdict:
    """Return what an answer says about the studied code. "Both" accepts it."""
    if answer in ("correct", "both"):
        return "correct"
    if answer in ("incorrect", "neither"):
        return "wrong"
    if answer in ("first", "second"):
        return "correct" if shown[answer == "second"] == code else "wrong"
    return "unsure"


def model_score(verdicts: Sequence[Verdict]) -> float:
    """Return the models' mean score for one code: 1 is wrong, 0 is correct."""
    return float(np.mean([POINTS[v] for v in verdicts]))


def agreed(verdicts: Sequence[Verdict]) -> Verdict:
    """Return the verdict all models share, or "unsure" if they differ."""
    return verdicts[0] if len(set(verdicts)) == 1 else "unsure"


def passes_gate(verdicts: Sequence[Verdict], expected: Verdict = "wrong") -> bool:
    """Tell whether at least 90% of codes with a known answer got that answer."""
    return sum(v == expected for v in verdicts) >= MIN_CONFIRMED * len(verdicts)


def adjusted_share(
    groups: Sequence[str], scores: Sequence[float], reviewed: Mapping[int, float]
) -> float:
    """Estimate the share of wrong codes from a reviewed part and model scores for all.

    This is the regression estimator for double sampling. The slope is fitted
    within groups and kept between 0 and 1, so uninformative models add nothing.

    Args:
        groups: The sampling group of every code.
        scores: The model score of every code.
        reviewed: The physician's value (1 if wrong) by position, for reviewed codes.
    """
    group, score = np.asarray(groups), np.asarray(scores, dtype=float)
    seen = np.array(sorted(reviewed))
    truth = np.array([reviewed[i] for i in seen], dtype=float)
    names = sorted(set(groups))
    cross = spread = 0.0
    for name in names:
        part = group[seen] == name
        if not part.any():
            raise ValueError(f"No reviewed code in group {name}")
        gap = score[seen][part] - score[seen][part].mean()
        cross += float(gap @ truth[part])
        spread += float(gap @ gap)
    slope = min(max(cross / spread, 0.0), 1.0) if spread > 0 else 0.0
    total = 0.0
    for name in names:
        part = group[seen] == name
        gap_in_means = score[seen][part].mean() - score[group == name].mean()
        total += (group == name).mean() * (truth[part].mean() - slope * gap_in_means)
    return float(total)
