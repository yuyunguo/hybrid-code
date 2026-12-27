"""Preset calculations for the results section (analysis plan, version 1)."""
from dataclasses import dataclass
from math import erfc, sqrt
from typing import Optional, Sequence

import pandas as pd

from study.analyze import Estimate, verifier_difference

MARGIN = 0.05
WIDTH = 2 * 1.959964


@dataclass(frozen=True)
class H2Result:
    """Change from V3 to V5 in sensitivity and specificity. P is the larger of both tests."""

    gain: Estimate
    specificity: Estimate
    p: float

    @property
    def met(self) -> bool:
        """Tell whether both conditions hold before correction for multiple tests."""
        return self.gain.lo > 0 and self.specificity.lo > -MARGIN


def h2_test(codes: pd.DataFrame, n_boot: int, seed: int) -> H2Result:
    """Test H2: more wrong codes rejected, and specificity loss below 5 points.

    Args:
        codes: One row per proposed code, with `patient_id`, `group`, `correct`,
            and whether `V3` and `V5` rejected it.
    """
    pairs = codes.rename(columns={"V3": "first", "V5": "second"})
    gain = verifier_difference(pairs[~pairs["correct"]], n_boot, seed)
    lost = verifier_difference(pairs[pairs["correct"]], n_boot, seed)
    change = Estimate(0.0 - lost.est, 0.0 - lost.hi, 0.0 - lost.lo, lost.p)
    error = (change.hi - change.lo) / WIDTH
    above = change.est + MARGIN
    if error > 0:
        margin_p = min(1.0, erfc(above / error / sqrt(2)))
    else:
        margin_p = 0.0 if above > 0 else 1.0
    gain_p = gain.p if gain.est > 0 else 1.0
    return H2Result(gain, change, max(gain_p, margin_p))


def tipping_point(planted: float, natural: float, false_reject: float) -> Optional[float]:
    """Return the share of "wrong" natural codes that must be acceptable to erase the gap.

    It assumes that acceptable but unlisted codes are rejected as often as
    listed correct codes, and that every planted code is wrong.

    Returns:
        The share, 0 if there is no gap, or None if no share could erase it.
    """
    if planted <= natural:
        return 0.0
    if false_reject >= natural:
        return None
    return (planted - natural) / (planted - false_reject)


def scores_by_verifier(
    codes: pd.DataFrame, reference_codes: int, verifiers: Sequence[str]
) -> pd.DataFrame:
    """Return micro precision, recall, and F1 of the codes each verifier keeps."""
    rows = []
    for group, part in codes.groupby("group"):
        for name in verifiers:
            kept = part[~part[name].astype(bool)]
            hits = int(kept["correct"].sum())
            rows.append({
                "group": group, "verifier": name, "kept": len(kept),
                "precision": hits / len(kept) if len(kept) else 0.0,
                "recall": hits / reference_codes,
                "f1": 2 * hits / (len(kept) + reference_codes),
            })
    return pd.DataFrame(rows)
