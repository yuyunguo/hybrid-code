"""Build every result named in analysis plan v1 from the saved tables."""
from typing import Any, Sequence

import pandas as pd

from study.analyze import sensitivity_difference
from study.plant import STRUCTURAL
from study.results import tipping_point

KEY = ["patient_id", "chart_id", "kind", "group", "code", "correct", "valid"]
VERIFIERS = ("V0", "V1", "V2", "V3", "V4", "V5")


def by_code(decisions: pd.DataFrame) -> pd.DataFrame:
    """Return one row per code, telling which verifiers rejected it.

    A missing verdict is not a rejection. `unread` marks codes V4 gave no verdict for.
    """
    verdicts = decisions.drop_duplicates(KEY + ["verifier"]).pivot(
        index=KEY, columns="verifier", values="verdict").reset_index()
    verdicts.columns.name = None
    names = [name for name in VERIFIERS if name in verdicts]
    codes = verdicts[KEY].copy()
    for name in names:
        codes[name] = verdicts[name] == "reject"
    if "V4" in verdicts:
        codes["unread"] = verdicts["V4"] == "missing"
        codes["V5"] = codes["V3"] | codes["V4"]
    return codes


def by_group(codes: pd.DataFrame, verifier: str) -> float:
    """Return the rejection rate averaged over groups with equal weight."""
    return float(codes.groupby("group")[verifier].mean().mean())


def semantic_plants(codes: pd.DataFrame) -> pd.DataFrame:
    """Return planted errors that are real codes but clinically wrong."""
    return codes[(codes["kind"] == "planted") & ~codes["group"].isin(STRUCTURAL)]


def natural_errors(codes: pd.DataFrame) -> pd.DataFrame:
    """Return proposed valid codes that human coders did not assign."""
    return codes[(codes["kind"] == "natural") & ~codes["correct"] & codes["valid"]]


def h1_block(codes: pd.DataFrame, verifier: str, n_boot: int, seed: int) -> dict[str, Any]:
    """Return the planted-minus-natural gap and its tipping point for one verifier."""
    planted, natural = semantic_plants(codes), natural_errors(codes)
    right = codes[(codes["kind"] == "natural") & codes["correct"]]
    gap = sensitivity_difference(
        planted.assign(rejected=planted[verifier]), natural.assign(rejected=natural[verifier]),
        n_boot, seed)
    rates = [by_group(part, verifier) for part in (planted, natural, right)]
    return {
        "verifier": verifier, "planted_n": len(planted), "natural_n": len(natural),
        "planted": rates[0], "natural": rates[1], "false_reject": rates[2],
        "gap": gap.est, "lo": gap.lo, "hi": gap.hi, "p": gap.p,
        "tipping_point": tipping_point(*rates),
    }


def rejection_rates(codes: pd.DataFrame) -> pd.DataFrame:
    """Return the share rejected by verifier for each kind and group of codes."""
    natural = codes["kind"] == "natural"
    kind = codes["kind"].mask(natural & codes["correct"], "natural correct")
    kind = kind.mask(natural & ~codes["correct"] & codes["valid"], "natural error, valid code")
    kind = kind.mask(natural & ~codes["correct"] & ~codes["valid"], "natural error, invalid code")
    names = [name for name in VERIFIERS if name in codes]
    grouped = codes.assign(kind=kind).groupby(["kind", "group"])
    return grouped[names].mean().assign(n=grouped.size()).reset_index()


def layer_counts(decisions: pd.DataFrame, verifier: str) -> pd.DataFrame:
    """Count wrong and correct codes rejected by each rule. A code has one rejecting rule."""
    rows = decisions[(decisions["verifier"] == verifier) & (decisions["verdict"] == "reject")]
    rows = rows.drop_duplicates(KEY)
    grouped = rows.groupby(["kind", "layer"])["correct"]
    return pd.DataFrame({
        "wrong": grouped.apply(lambda c: int((~c.astype(bool)).sum())),
        "correct": grouped.apply(lambda c: int(c.astype(bool).sum())),
    }).reset_index()


def workload(codes: pd.DataFrame, verifiers: Sequence[str]) -> pd.DataFrame:
    """Return how many flagged codes a reviewer reads for each natural error found."""
    natural = codes[codes["kind"] == "natural"]
    rows = []
    for name in verifiers:
        flagged = natural[natural[name]]
        found = int((~flagged["correct"]).sum())
        rows.append({"verifier": name, "flagged": len(flagged), "errors_found": found,
                     "flagged_per_error": len(flagged) / found if found else None})
    return pd.DataFrame(rows)


def subgroup_table(
    codes: pd.DataFrame, charts: pd.DataFrame, verifier: str, min_charts: int
) -> pd.DataFrame:
    """Return sensitivity and specificity by patient group. Small groups show counts only."""
    half = charts["characters"].median()
    length = charts["characters"].gt(half).map({True: "longer half", False: "shorter half"})
    facts = charts.assign(length=length)[["chart_id", "age", "sex", "race", "length"]]
    natural = codes[codes["kind"] == "natural"].merge(facts, on="chart_id")
    rows = []
    for factor in ("age", "sex", "race", "length"):
        for name, part in natural.groupby(factor):
            wrong, right = part[~part["correct"] & part["valid"]], part[part["correct"]]
            n = int((facts[factor] == name).sum())
            large = n >= min_charts
            rows.append({
                "factor": factor, "group": name, "charts": n,
                "errors": len(wrong), "correct_codes": len(right),
                "sensitivity": wrong[verifier].mean() if large else None,
                "specificity": 1 - right[verifier].mean() if large else None,
            })
    return pd.DataFrame(rows)
