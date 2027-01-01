"""Run the coders' review: python3 -m study.coder_run first|settled. Logs hold counts only."""
import argparse
import json
import logging
from typing import Any

import pandas as pd
from dataclasses import asdict
from pathlib import Path
from typing import Mapping, Sequence

from study.coder_review import (
    CODERS, FOUR, RULES, TWO, Judgment, agreement, combined, cross_table, disputes,
    joint_gap, natural_shares, read_csv_answers, resolve_three, save_first, settled, settled_counts,
)
from study.coder_settle import (
    read_settlement, titles_from_workbook, write_settlement, write_third,
)
from study.config import StudyConfig
from study.confirm_run import (
    EVIDENCE, EVERY, _log_recall, codes_for, require_plan_2, saved_codes, the_sample,
)
from study.confirm_sample import N_CHARTS, PLANNED, Draw
from study.evidence import excerpts, passages_found
from study.final import natural_errors
from study.panel import PANEL, Item
from study.review_setup import all_searches
from study.run import load_charts, load_mdace_charts
from study.trials import read_rows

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
    reviewed = codes_for("independent")
    strata = 2 * (4 * PLANNED.planted + 2 * PLANNED.natural) + PLANNED.reference
    return {"planned_codes": strata, "planned_records": N_CHARTS, "drawn_codes": len(draws),
            "drawn_records": len({d.chart_id for d in draws}),
            "reviewed_records": len({d.chart_id for d in reviewed})}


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
    views["combined"]["joint"] = asdict(joint_gap(codes, draws, combined(judgments), CONFIG.n_boot, CONFIG.seed))
    _save("coders.json", {
        "rule": "agreed answers stand; a code answered differently is unclear",
        "frame": frame(), "views": views,
        "rules": {
            other: {"natural_shares": {k: asdict(v) for k, v in natural_shares(
                        codes, draws, combined(judgments, other), CONFIG.n_boot, CONFIG.seed).items()},
                    "joint": asdict(joint_gap(
                        codes, draws, combined(judgments, other), CONFIG.n_boot, CONFIG.seed))}
            for other in RULES if other != "unclear"}})
    for name, view in views.items():
        logger.info("%s: natural %s; inserted %s; human %s; reasons %s", name,
                    view["counts"]["natural"]["total"], view["counts"]["inserted"]["total"],
                    view["counts"]["human"], view["counts"]["wrong_reasons"])
        logger.info("%s: natural shares %s", name, json.dumps(view["natural_shares"]))


def recall() -> None:
    """Report how many of the annotators' marked passages the coders' evidence search showed."""
    require_plan_2()
    draws = codes_for("independent")
    charts = load_charts("mdace", "test", EVERY)
    searches = all_searches(
        [Item(d.chart_id, d.code) for d in draws], charts, load_mdace_charts(),
        read_rows(EVIDENCE / "mdace_confirm.jsonl"), PANEL)
    _log_recall(draws, charts, searches)
    by_id = {chart.chart_id: chart for chart in charts}
    human = [d for d in draws if any(s.kind == "reference" for s in d.strata)]
    found = marked = 0
    for draw in human:
        spans = by_id[draw.chart_id].evidence.get(draw.code, ())
        found += passages_found(spans, excerpts(by_id[draw.chart_id].text, searches[(draw.chart_id, draw.code)]))
        marked += len(spans)
    _save("recall.json", {"codes": len(human), "found": found, "marked": marked})
    logger.info("Evidence search showed %d of %d marked passages on %d human-assigned codes",
                found, marked, len(human))


def third() -> None:
    """Write the workbook a third coder needs: only the disputed codes, and no answer."""
    require_plan_2()
    draws = codes_for("independent")
    chosen = disputes(_judgments(draws), draws)
    titles = titles_from_workbook(REVIEW / "second_reviewer_codes.xlsx", draws)
    write_third(draws, chosen, titles, REVIEW / "third_coder_codes.xlsx")
    logger.info("Wrote %d codes for a third coder", len(chosen))


def three() -> None:
    """Compute the analyses with a third coder settling the disputes (amendment 3 and its note).

    The third coder judged all 60 codes. Two of three decide every code; the third coder's
    answers on codes the first two agreed on are reported as agreement only.
    """
    require_plan_2()
    draws = codes_for("independent")
    judgments = _judgments(draws)
    third = read_csv_answers(REVIEW / "third_coder.csv", draws)
    final = resolve_three(judgments, third)
    codes, patients = saved_codes(), chart_patients(draws)

    def shares(answers: Judgment) -> dict[str, dict[str, float]]:
        return {k: asdict(v) for k, v in natural_shares(
            codes, draws, answers, CONFIG.n_boot, CONFIG.seed).items()}

    def against(coder: str) -> dict[str, Any]:
        pair = {CODERS[0]: judgments[coder], CODERS[1]: third}
        found = agreement(pair, draws, patients, CONFIG.n_boot, CONFIG.seed)
        return {name: asdict(found[name]) for name in ("four", "error")} | {
            "table": cross_table(pair, draws, FOUR)}

    disputed = disputes(judgments, draws)
    still = sum(final[(d.chart_id, d.code)][0] == "unclear" for d in disputed)
    strata = _strata(codes, the_sample(), draws, final)
    titles = titles_from_workbook(REVIEW / "second_reviewer_codes.xlsx", draws)
    human = [d for d in draws if any(s.kind == "reference" for s in d.strata)]
    _save("three.json", {
        "strata": strata,
        "human_codes": [{"code": d.code, "title": titles[d.code], "answers": [
            list(answers[(d.chart_id, d.code)]) for answers in (*judgments.values(), third)]}
            for d in human],
        "disputed": len(disputed), "three_way": still,
        "unclear_total": sum(answer == "unclear" for answer, _ in final.values()),
        "third": {"counts": settled_counts(third, draws), "natural_shares": shares(third),
                  "joint": asdict(joint_gap(codes, draws, third, CONFIG.n_boot, CONFIG.seed))},
        "three": {"counts": settled_counts(final, draws), "natural_shares": shares(final),
                  "joint": asdict(joint_gap(codes, draws, final, CONFIG.n_boot, CONFIG.seed))},
        "agreement": {"one": against(CODERS[0]), "two": against(CODERS[1])}})
    logger.info("Three coders: %d of %d disputes remain unclear (three-way splits)", still, len(disputed))


def _strata(codes: pd.DataFrame, sample: Sequence[Draw], reviewed: Sequence[Draw],
            final: Judgment) -> list[dict[str, object]]:
    """Return, per generator and verdict of the rule-based verifier, the natural-error strata.

    `population` counts all valid natural errors of the test set, `drawn` the codes in the planned
    sample, `reviewed` the codes the coders judged, and the answers those received.
    """
    natural = natural_errors(codes)

    def in_(draws: Sequence[Draw], group: str, rejected: bool) -> list[tuple[str, str]]:
        return [(d.chart_id, d.code) for d in draws if any(
            s.kind == "natural" and s.group == group and s.rejected is rejected for s in d.strata)]

    rows = []
    for group in sorted(natural["group"].unique()):
        for rejected in (True, False):
            population = natural[(natural["group"] == group) & (natural["V3"] == rejected)]
            keys = in_(reviewed, group, rejected)
            answers = [final[key] for key in keys]
            rows.append({"generator": group, "rejected": rejected, "population": len(population),
                         "drawn": len(in_(sample, group, rejected)), "reviewed": len(keys),
                         **{label: sum(a == name for a, _ in answers) for name, label in (
                             ("not_documented", "error"), ("correct", "correct"), ("unclear", "unclear"))}})
            rows[-1]["error"] += sum(a == "wrong" for a, _ in answers)
    return rows


def _judgments(draws: Sequence[Draw]) -> dict[str, Judgment]:
    """Return both coders' sealed first answers."""
    return {coder: read_csv_answers(REVIEW / f"first_{coder}.csv", draws) for coder in CODERS}


def main() -> None:
    """Run one step of the coders' review."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["first", "settled", "as_received", "recall", "third", "three"])
    parser.add_argument("--first", type=Path, help="the first coder's exported file")
    parser.add_argument("--second", type=Path, help="the second coder's exported file")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    if args.step == "first":
        if not (args.first and args.second):
            parser.error("first needs --first and --second")
        first(dict(zip(CODERS, (args.first, args.second))))
    elif args.step == "settled":
        resolve()
    elif args.step == "recall":
        recall()
    elif args.step == "third":
        third()
    elif args.step == "three":
        three()
    else:
        as_received()


if __name__ == "__main__":
    main()
