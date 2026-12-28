"""Analyses added after the test results were seen. None of them replaces H1 or H2."""
import json
import logging
from dataclasses import asdict
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

import pandas as pd

from study.analyze import Estimate, _bootstrap, sensitivity_difference, verifier_difference
from study.config import StudyConfig
from study.final import by_code, by_group, natural_errors, semantic_plants
from study.icd import EDITIONS, load_edition
from study.results import tipping_point
from study.trials import read_rows

logger = logging.getLogger(__name__)
CONFIG = StudyConfig()
IDS = {"chart_id": str, "patient_id": str}
STATUS = ("Z85", "Z86", "Z87", "Z90", "Z98")
STEPS = 12
Key = tuple[str, str, str]


def is_status(codes: pd.Series) -> pd.Series:
    """Mark codes for personal history, absent organs, and postprocedural states."""
    return codes.str[:3].isin(STATUS)


def all_natural(codes: pd.DataFrame) -> pd.DataFrame:
    """Return every proposed code outside the reference, valid or not."""
    return codes[(codes["kind"] == "natural") & ~codes["correct"]]


def billable_ever() -> set[str]:
    """Return codes that are billable in any edition the study covers."""
    return set().union(*(load_edition(year).billable for year in EDITIONS))


def is_heading(codes: pd.Series) -> pd.Series:
    """Mark codes that are headings above billable codes, not billable themselves."""
    billable = billable_ever()
    headings = {code[:n] for code in billable for n in range(3, len(code))}
    return codes.isin(headings - billable)


def doubtful(rows: Iterable[Mapping[str, Any]]) -> set[Key]:
    """Return inserted codes that the second look at the record may support.

    A negated or historical code is doubtful if any mention was labeled current,
    and an unsupported code if any annotated wording for it was found.
    """
    return {(r["chart_id"], r["group"], r["code"]) for r in rows
            if r.get("current", 0) > 0 or r.get("found", False)}


def marked(codes: pd.DataFrame, keys: set[Key]) -> pd.Series:
    """Mark inserted codes that are in `keys`."""
    found = [key in keys for key in zip(codes["chart_id"], codes["group"], codes["code"])]
    return pd.Series(found, index=codes.index) & (codes["kind"] == "planted")


def _judged(codes: pd.DataFrame, verifier: str) -> pd.DataFrame:
    return codes.assign(rejected=codes[verifier])


def gap(planted: pd.DataFrame, natural: pd.DataFrame, verifier: str, n_boot: int,
        seed: int) -> Estimate:
    """Return the inserted-minus-natural difference for one verifier."""
    return sensitivity_difference(
        _judged(planted, verifier), _judged(natural, verifier), n_boot, seed)


def gap_without(codes: pd.DataFrame, dropped: pd.Series, verifier: str, n_boot: int,
                seed: int) -> Estimate:
    """Return the difference after leaving out some inserted codes."""
    return gap(semantic_plants(codes[~dropped]), natural_errors(codes), verifier, n_boot, seed)


def generator_changes(codes: pd.DataFrame, n_boot: int, seed: int) -> dict[str, dict[str, Estimate]]:
    """Return, by generator, what the combined verifier gains and loses against the rules."""
    natural = codes[codes["kind"] == "natural"].rename(columns={"V3": "first", "V5": "second"})
    return {
        str(name): {"gain": verifier_difference(part[~part["correct"]], n_boot, seed),
                    "lost": verifier_difference(part[part["correct"]], n_boot, seed)}
        for name, part in natural.groupby("group")}


def fragile_share(codes: pd.DataFrame, n_boot: int, seed: int) -> dict[str, float]:
    """Return the share of acceptable natural "errors" at which H1 weakens.

    `interval` is where the 95% interval first reaches 0, and `estimate` where the
    difference itself does. Acceptable codes are assumed to be rejected as often
    as correct proposed codes.
    """
    planted, natural = (_judged(f(codes), "V3") for f in (semantic_plants, natural_errors))
    right = _judged(codes[(codes["kind"] == "natural") & codes["correct"]], "V3")
    top = tipping_point(*(by_group(part, "V3") for part in (planted, natural, right)))
    if not top:
        return {"interval": 0.0, "estimate": top or 0.0}
    low, high = 0.0, top
    for _ in range(STEPS):
        share = (low + high) / 2
        found = _bootstrap([planted, natural, right], [1 - share, -1, share], n_boot, seed)
        low, high = (share, high) if found.lo > 0 else (low, share)
    return {"interval": low, "estimate": top}


def build(mdace: pd.DataFrame, mimic: pd.DataFrame, rechecked: Sequence[Mapping[str, Any]],
          n_boot: int, seed: int) -> dict[str, Any]:
    """Compute every post hoc estimate that the paper reports."""
    planted, natural = semantic_plants(mdace), natural_errors(mdace)
    group, wrong = mdace["group"], all_natural(mdace)
    status = (group == "historical") & is_status(mdace["code"])
    kept = planted[(planted["group"] == "historical") & ~is_status(planted["code"])]
    unsure = marked(mdace, doubtful(rechecked))
    easy = group.isin(["negated", "unsupported"])
    gaps = {
        "all_natural": gap(planted, wrong, "V3", n_boot, seed),
        "any_edition": gap(planted, wrong[wrong["code"].isin(billable_ever())], "V3", n_boot, seed),
        "no_status": gap_without(mdace, status, "V3", n_boot, seed),
        "historical_no_status": gap(kept, natural, "V3", n_boot, seed),
        "no_unsupported": gap_without(mdace, group == "unsupported", "V3", n_boot, seed),
        "no_negated": gap_without(mdace, group == "negated", "V3", n_boot, seed),
        "no_easy": gap_without(mdace, easy, "V3", n_boot, seed),
        "no_doubtful": gap_without(mdace, unsure, "V3", n_boot, seed),
        "no_doubtful_or_status": gap_without(mdace, unsure | status, "V3", n_boot, seed),
        "basic_rules": gap(planted, natural, "V2", n_boot, seed),
    }
    return {
        "gaps": {name: asdict(found) for name, found in gaps.items()},
        "rechecked": len(rechecked), "doubtful": group[unsure].value_counts().to_dict(),
        "headings": {name: int(is_heading(codes.loc[
            (codes["kind"] == "natural") & ~codes["valid"], "code"]).sum())
            for name, codes in (("mdace", mdace), ("mimiciv", mimic))},
        "all_natural_rate": by_group(wrong, "V3"),
        "status_n": int(status.sum()), "status_rejected": int(mdace.loc[status, "V3"].sum()),
        "historical_kept_n": len(kept), "historical_kept_rate": float(kept["V3"].mean()),
        "fragile": fragile_share(mdace, n_boot, seed),
        "by_generator": {
            name: {key: asdict(found) for key, found in pair.items()}
            for name, pair in generator_changes(mimic, n_boot, seed).items()},
    }


def main() -> None:
    """Save the post hoc estimates beside the planned results."""
    logging.basicConfig(level=logging.INFO)
    tables: Path = CONFIG.data_dir / "tables"
    mdace, mimic = (
        by_code(pd.read_csv(tables / f"{name}_test_decisions.csv", dtype=IDS))
        for name in ("mdace", "mimiciv"))
    rows = read_rows(CONFIG.data_dir / "recheck" / "mdace_test.jsonl")
    path = CONFIG.data_dir / "results" / "test" / "post_hoc.json"
    path.write_text(json.dumps(build(mdace, mimic, rows, 10_000, CONFIG.seed), indent=1))
    logger.info("Wrote %s", path.name)


if __name__ == "__main__":
    main()
