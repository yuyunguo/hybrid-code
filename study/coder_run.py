"""Run the coders' review: python3 -m study.coder_run first|settled. Logs hold counts only."""
import argparse
import json
import logging
from dataclasses import asdict
from pathlib import Path
from typing import Mapping, Sequence

from study.coder_review import (
    CODERS, FOUR, TWO, agreement, combined, cross_table, disputes, natural_shares, read_csv_answers,
    save_first, settled, settled_counts,
)
from study.coder_settle import read_settlement, titles_from_workbook, write_settlement
from study.config import StudyConfig
from study.confirm_run import codes_for, require_plan_2, saved_codes, the_sample
from study.confirm_sample import N_CHARTS, PLANNED, Draw

logger = logging.getLogger(__name__)
CONFIG = StudyConfig()
REVIEW = CONFIG.data_dir / "review"
RESULTS = CONFIG.data_dir / "results" / "plan2"


def _save(name: str, payload: Mapping[str, object]) -> None:
    """Write one result file of plan 2."""
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / name).write_text(json.dumps(payload, indent=2), encoding="utf-8")


def chart_patients(draws: Sequence[Draw]) -> list[str]:
    """Return the patient of each drawn record, from the saved test table."""
    pairs = saved_codes()[["chart_id", "patient_id"]].drop_duplicates()
    patient_of = dict(zip(pairs["chart_id"], pairs["patient_id"]))
    return [str(patient_of[d.chart_id]) for d in draws]


def first(sources: Mapping[str, Path]) -> None:
    """Save both coders' first answers, compute their agreement, and write the codes to discuss."""
    require_plan_2()
    draws = codes_for("independent")
    digests = save_first(sources, REVIEW)
    judgments = {coder: read_csv_answers(REVIEW / f"first_{coder}.csv", draws) for coder in CODERS}
    result = agreement(judgments, draws, chart_patients(draws), CONFIG.n_boot, CONFIG.seed)
    chosen = disputes(judgments, draws)
    titles = titles_from_workbook(REVIEW / "second_reviewer_codes.xlsx", draws)
    write_settlement(draws, chosen, judgments, titles, REVIEW / "settlement.xlsx")
    _save("agreement.json", {
        "digests": digests, "coders": list(CODERS),
        "agreement": {k: asdict(v) for k, v in result.items()},
        "tables": {"four": cross_table(judgments, draws, FOUR),
                   "error": cross_table(judgments, draws, TWO)},
        "disputes": len(chosen)})
    for name, got in result.items():
        logger.info("%s answers: %.1f%% agree (95%% CI %.1f to %.1f), kappa %.2f (%.2f to %.2f)",
                    name, 100 * got.percent, 100 * got.percent_lo, 100 * got.percent_hi,
                    got.kappa, got.kappa_lo, got.kappa_hi)
    logger.info("%d codes to discuss; workbook at %s", len(chosen), REVIEW / "settlement.xlsx")


def resolve() -> None:
    """Read the settled answers and compute the descriptive analyses of amendment 1."""
    require_plan_2()
    draws = codes_for("independent")
    judgments = {coder: read_csv_answers(REVIEW / f"first_{coder}.csv", draws) for coder in CODERS}
    final = settled(
        judgments, read_settlement(REVIEW / "settlement.xlsx", draws, disputes(judgments, draws)))
    counts = settled_counts(final, draws)
    shares = natural_shares(saved_codes(), draws, final, CONFIG.n_boot, CONFIG.seed)
    _save("settled.json", {"counts": counts,
                           "natural_shares": {k: asdict(v) for k, v in shares.items()}})
    logger.info("Settled answers: %s", json.dumps(counts))
    logger.info("Natural shares: %s", json.dumps({k: asdict(v) for k, v in shares.items()}))


def frame() -> dict[str, int]:
    """Return the review's sampling frame: what plan 2 planned and what it drew."""
    draws = the_sample()
    strata = 2 * (4 * PLANNED.planted + 2 * PLANNED.natural) + PLANNED.reference
    return {"planned_codes": strata, "planned_records": N_CHARTS, "drawn_codes": len(draws),
            "drawn_records": len({d.chart_id for d in draws})}


def as_received() -> None:
    """Compute analyses 2 to 5 from each coder's answers and from both combined (amendment 2)."""
    require_plan_2()
    draws = codes_for("independent")
    judgments = {coder: read_csv_answers(REVIEW / f"first_{coder}.csv", draws) for coder in CODERS}
    codes = saved_codes()
    views = {}
    for name, final in {**judgments, "combined": combined(judgments)}.items():
        shares = natural_shares(codes, draws, final, CONFIG.n_boot, CONFIG.seed)
        views[name] = {"counts": settled_counts(final, draws),
                       "natural_shares": {k: asdict(v) for k, v in shares.items()}}
    _save("coders.json", {
        "rule": "agreed answers stand; a code answered differently is unclear",
        "frame": frame(), "views": views})
    for name, view in views.items():
        logger.info("%s: natural %s; inserted %s; human %s; reasons %s", name,
                    view["counts"]["natural"]["total"], view["counts"]["inserted"]["total"],
                    view["counts"]["human"], view["counts"]["wrong_reasons"])
        logger.info("%s: natural shares %s", name, json.dumps(view["natural_shares"]))


def main() -> None:
    """Run one step of the coders' review."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["first", "settled", "as_received"])
    parser.add_argument("--JD", type=Path, help="the first coder's exported file")
    parser.add_argument("--NS", type=Path, help="the second coder's exported file")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    if args.step == "first":
        if not (args.JD and args.NS):
            parser.error("first needs --JD and --NS")
        first({"JD": args.JD, "NS": args.NS})
    elif args.step == "settled":
        resolve()
    else:
        as_received()


if __name__ == "__main__":
    main()
