"""Which inserted errors test a verifier (post hoc, from plan 1's class-level results).

An inserted class is *circular* when its insertion criterion overlaps a rule of the verifier
under test: the verifier then catches the class by the same signal that placed it. The
unsupported, negated, and historical classes were built from the absence of wording, a denied
mention, and a past mention, which are what the rule-based verifier's mention, negation, and
history rules look for. The wrong-specificity class changes a reference code in its last
character, which no rule of the verifier resolves, so it is *independent*.

Which class is which is a fact about the design, written down before the test; comparing
verifiers by it was not planned and is labeled post hoc in the manuscript.
"""
from typing import Any, Sequence

import pandas as pd

from study.analyze import sensitivity_difference
from study.config import StudyConfig
from study.crossed import PREFIX, by_judge
from study.final import KEY, by_code, natural_errors, semantic_plants

CIRCULAR = ("unsupported", "negated", "historical")
INDEPENDENT = ("specificity",)
CLASSES = (*CIRCULAR, *INDEPENDENT)
NAMES = {"specificity": "Wrong specificity", "negated": "Negated", "historical": "Historical",
         "unsupported": "Unsupported"}
VERDICTS = {"V2": "Basic rules", "V3": "Rule-based", "V3c": "Rule-based, corrected",
            "V4:gemma3:27b": "Language model (Gemma 3)",
            "V4:gpt-oss:20b": "Language model (gpt-oss)",
            "V4c": "Language model, corrected"}
PROSE = {"V2": "the basic rules", "V3": "the rule-based verifier", "V3c": "the corrected rules",
         "V4:gemma3:27b": "Gemma 3 as judge", "V4:gpt-oss:20b": "gpt-oss as judge",
         "V4c": "the language model with corrected instructions"}


def listed(verifiers: Sequence[str]) -> str:
    """Return the prose names of verifiers, joined with an Oxford comma."""
    names = [PROSE[v] for v in verifiers]
    if len(names) < 2:
        return names[0] if names else "none"
    return ", ".join(names[:-1]) + " and " + names[-1]
ORDER = ("V2", "V3", "V3c", "V4:gemma3:27b", "V4:gpt-oss:20b", "V4c")
IDS = {"chart_id": str, "patient_id": str}
JOIN = ["chart_id", "kind", "group", "code"]


def every_verdict(
    codes: pd.DataFrame, corrected: pd.DataFrame, judged: pd.DataFrame
) -> pd.DataFrame:
    """Return one row per code and verifier: saved verdicts, the corrected run, and both judges.

    `codes` is the saved table of plan 1 (V0 to V5 per code), `corrected` the table of the
    corrected run (V3c and V4c per code), `judged` the output of `by_judge`, with a verdict of
    each model on every list.
    """
    frames = []
    for name, wide in (("V2", codes), ("V3", codes), ("V3c", corrected), ("V4c", corrected)):
        frames.append(wide[KEY + [name]].rename(columns={name: "rejected"}).assign(verifier=name))
    for judge in sorted(judged["judge"].unique()):
        part = judged[judged["judge"] == judge].drop_duplicates(JOIN)
        part = codes[KEY].merge(part[JOIN + ["verdict"]], on=JOIN, how="inner")
        frames.append(part.assign(rejected=part["verdict"] == "reject", verifier=f"V4:{judge}"))
    return pd.concat(frames, ignore_index=True).drop(columns=["verdict"], errors="ignore")


def class_table(long: pd.DataFrame, n_boot: int, seed: int) -> pd.DataFrame:
    """Return, per verifier, the rejection rate of each inserted class and of natural errors.

    Also the circular classes' mean and the independent class, each minus the natural rate,
    and the independent class minus the circular classes' mean (a contrast between two groups
    of inserted codes, with no natural errors), each with 95% CIs from `n_boot` bootstrap
    samples of patients. Classes and generators are weighted equally, as in the main analysis.
    """
    rows = []
    for name, part in long.groupby("verifier"):
        planted, natural = semantic_plants(part), natural_errors(part)
        circular = planted[planted["group"].isin(CIRCULAR)]
        independent = planted[planted["group"].isin(INDEPENDENT)]
        row: dict[str, Any] = {"verifier": name, "natural_n": len(natural)}
        for group in CLASSES:
            mine = planted[planted["group"] == group]
            row[group] = float(mine["rejected"].mean())
            row[f"{group}_n"] = len(mine)
        row["natural"] = float(natural.groupby("group")["rejected"].mean().mean())
        for label, groups in (("circular", CIRCULAR), ("independent", INDEPENDENT)):
            found = sensitivity_difference(
                planted[planted["group"].isin(groups)], natural, n_boot, seed)
            row.update({f"{label}_gap": found.est, f"{label}_lo": found.lo, f"{label}_hi": found.hi})
        contrast = sensitivity_difference(independent, circular, n_boot, seed)
        row.update({"contrast_gap": contrast.est, "contrast_lo": contrast.lo,
                    "contrast_hi": contrast.hi})  # independent minus circular
        rows.append(row)
    return pd.DataFrame(rows).set_index("verifier").loc[list(ORDER)].reset_index()


def load() -> pd.DataFrame:
    """Return every verdict from the saved files of the study data folder."""
    from study.paper_plan2 import corrected_table, verdict_rows  # avoids a circular import

    root = StudyConfig().data_dir
    codes = by_code(pd.read_csv(root / "tables" / "mdace_test_decisions.csv", dtype=IDS))
    old = pd.read_csv(root / "tables" / "mdace_test_decisions.csv", dtype=IDS)
    decisions = root / "decisions"
    corrected = corrected_table(
        codes, verdict_rows(decisions / "mdace_test_corrected.jsonl", ["V3c", "V4c"]))
    judged = by_judge(old[old["verifier"] == "V4"], verdict_rows(
        decisions / "mdace_test_crossed.jsonl", [f"{PREFIX}gemma3:27b", f"{PREFIX}gpt-oss:20b"]))
    return every_verdict(codes, corrected, judged)


__all__ = ["CIRCULAR", "CLASSES", "INDEPENDENT", "NAMES", "ORDER", "PROSE", "VERDICTS", "class_table",
           "every_verdict", "listed", "load"]
