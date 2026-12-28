"""Turn saved results into the numbers and tables of the manuscript."""
import re
from typing import Mapping, Sequence

import numpy as np
import pandas as pd

from study.analyze import rate, sensitivity_difference
from study.final import natural_errors, semantic_plants

LEVELS = [2.5, 97.5]


def tex_number(value: int) -> str:
    """Write a whole number with thousands separators."""
    return f"{value:,}"


def share(flags: pd.Series, among: pd.DataFrame) -> float:
    """Return the share of rows in `among` that are flagged. The base is always explicit."""
    return float(flags.loc[among.index].mean())


def macros(values: Mapping[str, str]) -> str:
    """Return LaTeX commands, one per number.

    Raises:
        ValueError: When a name is not made of letters only, as LaTeX requires.
    """
    for name in values:
        if not re.fullmatch(r"[A-Za-z]+", name):
            raise ValueError(f"not a LaTeX command name: {name}")
    return "".join(f"\\newcommand{{\\{name}}}{{{text}}}\n" for name, text in values.items())


def _dot(weights: np.ndarray, counts: np.ndarray) -> np.ndarray:
    """Multiply without BLAS, which raises false floating-point warnings on macOS."""
    return np.einsum("bp,p->b", weights, counts)


def _kinds(codes: pd.DataFrame) -> pd.Series:
    natural, right, valid = codes["kind"] == "natural", codes["correct"], codes["valid"]
    kind = codes["kind"].mask(natural & right, "natural correct")
    kind = kind.mask(natural & ~right & valid, "natural error, valid code")
    return kind.mask(natural & ~right & ~valid, "natural error, invalid code")


def rate_table(
    codes: pd.DataFrame, verifiers: Sequence[str], n_boot: int, seed: int
) -> pd.DataFrame:
    """Return the share rejected with 95% intervals, by kind and group of codes."""
    rows = []
    for (kind, group), part in codes.assign(kind=_kinds(codes)).groupby(["kind", "group"]):
        row = {"kind": kind, "group": group, "n": len(part)}
        for name in verifiers:
            found = rate(part.assign(rejected=part[name]), n_boot, seed)
            row.update({name: found.est, f"{name}_lo": found.lo, f"{name}_hi": found.hi})
        rows.append(row)
    return pd.DataFrame(rows)


def class_gaps(codes: pd.DataFrame, verifier: str, n_boot: int, seed: int) -> pd.DataFrame:
    """Compare each semantic class with natural errors. This analysis is post hoc."""
    natural = natural_errors(codes)
    natural = natural.assign(rejected=natural[verifier])
    rows = []
    for group, part in semantic_plants(codes).groupby("group"):
        gap = sensitivity_difference(
            part.assign(rejected=part[verifier]), natural, n_boot, seed)
        rows.append({"group": group, "est": gap.est, "lo": gap.lo, "hi": gap.hi})
    return pd.DataFrame(rows)


def score_table(
    codes: pd.DataFrame, reference: pd.Series, verifiers: Sequence[str], n_boot: int, seed: int
) -> pd.DataFrame:
    """Return micro precision, recall, and F1 with 95% intervals over patients.

    Args:
        codes: Natural codes, one row each.
        reference: Number of reference codes by patient, including patients without proposals.
    """
    n = len(reference)
    weights = np.random.default_rng(seed).multinomial(n, np.full(n, 1 / n), size=n_boot)
    weights = np.vstack([np.ones(n), weights])
    total = _dot(weights, reference.to_numpy(float))
    rows = []
    for group, part in codes.groupby("group"):
        for name in verifiers:
            kept = part[~part[name].astype(bool)]
            by_patient = kept.groupby("patient_id")["correct"]
            hits = _dot(weights, by_patient.sum().reindex(reference.index, fill_value=0).to_numpy(float))
            size = _dot(weights, by_patient.size().reindex(reference.index, fill_value=0).to_numpy(float))
            row = {"group": group, "verifier": name, "kept": len(kept)}
            found = {"precision": hits / size, "recall": hits / total, "f1": 2 * hits / (size + total)}
            for key, values in found.items():
                lo, hi = np.percentile(values[1:], LEVELS)
                row.update({key: values[0], f"{key}_lo": lo, f"{key}_hi": hi})
            rows.append(row)
    return pd.DataFrame(rows)


def subgroup_rates(
    codes: pd.DataFrame, charts: pd.DataFrame, min_charts: int, n_boot: int, seed: int
) -> pd.DataFrame:
    """Return V3 and V5 detection and wrongful rejection by patient group, with intervals.

    Codes of both generators are pooled. Small groups show counts only.
    """
    half = charts["characters"].median()
    facts = charts.assign(
        length=charts["characters"].gt(half).map({True: "longer half", False: "shorter half"}))
    natural = codes[codes["kind"] == "natural"]
    rows = []
    for factor in ("age", "sex", "race", "length"):
        for level, members in facts.groupby(factor):
            part = natural[natural["chart_id"].isin(members["chart_id"])].assign(group="all")
            parts = {"sens": part[~part["correct"] & part["valid"]], "lost": part[part["correct"]]}
            row = {"factor": factor, "level": level, "charts": len(members),
                   "errors": len(parts["sens"]), "correct": len(parts["lost"])}
            if len(members) >= min_charts:
                for verifier in ("V3", "V5"):
                    for key, some in parts.items():
                        found = rate(some.assign(rejected=some[verifier]), n_boot, seed)
                        row[f"{verifier}_{key}"] = (found.est, found.lo, found.hi)
            rows.append(row)
    return pd.DataFrame(rows)
