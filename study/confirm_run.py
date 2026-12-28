"""Run analysis plan 2: python3 -m study.confirm_run STEP. Logs hold counts only."""
import argparse
import logging
from pathlib import Path
from typing import Any, Sequence

import numpy as np
import pandas as pd

from study.charts import Chart
from study.config import ROOT
from study.confirm_review import ConfirmSession, build_confirm_questions, make_confirm_server
from study.confirm_sample import N_CHARTS, PLANNED, Draw, draw_sample
from study.crossed import GENERATORS, PREFIX, corrected_trials, missing_trials
from study.evidence import excerpts, passages_found, search_items
from study.final import by_code, by_group, natural_errors
from study.icd import load_edition
from study.ollama import OllamaClient
from study.panel import PANEL, Item
from study.record_packet import write_packet
from study.reseed import gaps_by_seed
from study.review import Searches
from study.review_setup import all_searches
from study.run import (
    CONFIG, build_trials, judge_for, load_charts, load_mdace_charts, plant_context,
    require_unlocked,
)
from study.second_review import N_SECOND, choose_second, write_workbook
from study.trials import read_rows, run_trials
from study.verify import LlmVerifier, Symbolic
from study.verify.corrected import INSTRUCTIONS, CorrectedSymbolic

logger = logging.getLogger(__name__)
EVERY = 10_000
N_PRACTICE = 10
SEEDS = range(1, 11)
IDS = {"chart_id": str, "patient_id": str}
EVIDENCE = CONFIG.data_dir / "evidence"
DECISIONS = CONFIG.data_dir / "decisions"
REVIEW = CONFIG.data_dir / "review"


def require_plan_2(plan_dir: Path = ROOT / "plan") -> None:
    """Stop unless analysis plan 2 is locked and unchanged."""
    require_unlocked("test", plan_dir, "analysis-plan-v2")


def practice_codes(rows: Sequence[dict[str, Any]], n: int, seed: int) -> list[tuple[str, str]]:
    """Choose codes for practice from pilot codes that were already searched."""
    keys = sorted({(str(row["chart_id"]), str(row["code"])) for row in rows})
    chosen = np.random.default_rng(seed).choice(len(keys), n, replace=False)
    return [keys[int(i)] for i in chosen]


def saved_codes() -> pd.DataFrame:
    """Return the saved test verdicts of plan 1, one row per code."""
    path = CONFIG.data_dir / "tables" / "mdace_test_decisions.csv"
    return by_code(pd.read_csv(path, dtype=IDS))


def the_sample() -> list[Draw]:
    """Return the codes to review."""
    return draw_sample(saved_codes(), N_CHARTS, PLANNED, CONFIG.seed)


def codes_for(reviewer: str) -> list[Draw]:
    """Return all sampled codes for the author, or a random 60 for the second reviewer."""
    draws = the_sample()
    return draws if reviewer == "author" else choose_second(draws, N_SECOND, CONFIG.seed)


def workbook(charts: Sequence[Chart]) -> None:
    """Write the second reviewer's workbook. It holds no record text."""
    draws, by_id = codes_for("independent"), {chart.chart_id: chart for chart in charts}
    titles = {draw.code: load_edition(max(by_id[draw.chart_id].editions)).billable[draw.code]
              for draw in draws}
    path = REVIEW / "second_reviewer_codes.xlsx"
    write_workbook(draws, titles, path)
    logger.info("Saved %d codes to %s", len(draws), path)


def search(charts: Sequence[Chart]) -> None:
    """Have two models that are not verifiers list passages for each sampled code."""
    items = [Item(draw.chart_id, draw.code) for draw in the_sample()]
    for model in PANEL:
        search_items(items, charts, model, OllamaClient(), EVIDENCE / "mdace_confirm.jsonl")


def records(charts: Sequence[Chart]) -> None:
    """Write the second reviewer's records. The file holds MIMIC-III text: restricted."""
    draws = codes_for("independent")
    rows = read_rows(EVIDENCE / "mdace_confirm.jsonl")
    searches = all_searches(
        [Item(d.chart_id, d.code) for d in draws], charts, load_mdace_charts(), rows, PANEL)
    path = REVIEW / "second_reviewer_records.html"
    write_packet(build_confirm_questions([], draws, charts, searches), path)
    logger.info("Saved %d records to %s", len({d.chart_id for d in draws}), path)


def _log_recall(draws: Sequence[Draw], charts: Sequence[Chart], searches: Searches) -> None:
    by_id = {chart.chart_id: chart for chart in charts}
    found = marked = 0
    for draw in draws:
        if any(stratum.kind == "reference" for stratum in draw.strata):
            chart, key = by_id[draw.chart_id], (draw.chart_id, draw.code)
            spans = chart.evidence.get(draw.code, ())
            found += passages_found(spans, excerpts(chart.text, searches[key]))
            marked += len(spans)
    logger.info("The search shows %d of %d human-marked passages", found, marked)


def review(charts: Sequence[Chart], reviewer: str, port: int) -> None:
    """Open the local review page."""
    pilot = load_charts("mdace", "dev", EVERY)
    pilot_rows = read_rows(EVIDENCE / "mdace_dev.jsonl")
    practice, draws = practice_codes(pilot_rows, N_PRACTICE, CONFIG.seed), codes_for(reviewer)
    rows = [*pilot_rows, *read_rows(EVIDENCE / "mdace_confirm.jsonl")]
    items = [Item(*key) for key in practice] + [Item(d.chart_id, d.code) for d in draws]
    both = [*pilot, *charts]
    searches = all_searches(items, both, load_mdace_charts(), rows, PANEL)
    _log_recall(draws, charts, searches)
    session = ConfirmSession(
        build_confirm_questions(practice, draws, both, searches),
        REVIEW / f"confirm_{reviewer}.jsonl", REVIEW / f"confirm_{reviewer}_practice.jsonl")
    server = make_confirm_server(session, port)
    logger.info("Open http://127.0.0.1:%d in a browser. Press Control-C to stop.", port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logger.info("Stopped. Answers are saved.")
    finally:
        server.server_close()


def crossed(charts: Sequence[Chart]) -> None:
    """Have each model judge the code lists it has not judged."""
    trials = build_trials("mdace", "test", charts)
    for model in GENERATORS:
        run_trials(missing_trials(trials, model), charts, f"{PREFIX}{model}",
                   LlmVerifier(model, OllamaClient()), DECISIONS / "mdace_test_crossed.jsonl")


def corrected(charts: Sequence[Chart], part: str) -> None:
    """Run the corrected rules, then the corrected instructions, on one part."""
    trials = corrected_trials(build_trials("mdace", part, charts))
    path = DECISIONS / f"mdace_{part}_corrected.jsonl"
    run_trials(trials, charts, "V3c", CorrectedSymbolic(), path)
    for model in GENERATORS:
        mine = [t for t in trials if judge_for(t.group) == model]
        run_trials(mine, charts, "V4c", LlmVerifier(model, OllamaClient(), INSTRUCTIONS), path)


def reseed(charts: Sequence[Chart]) -> None:
    """Insert errors with ten new seeds and save the gap for each."""
    natural = by_group(natural_errors(saved_codes()), "V3")
    table = gaps_by_seed(charts, plant_context("test"), natural, SEEDS, Symbolic())
    path = CONFIG.data_dir / "results" / "plan2" / "seeds.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(path, index=False)
    logger.info("Saved %d seeds", len(table))


def main() -> None:
    """Run one step. Only the pilot run of the corrected verifiers works before the lock."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=[
        "search", "review", "crossed", "corrected", "reseed", "workbook", "records"])
    parser.add_argument("--part", choices=["dev", "test"], default="test")
    parser.add_argument("--reviewer", choices=["author", "independent"], default="author")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    if args.part == "dev" and args.step != "corrected":
        parser.error("only the corrected step runs on pilot records")
    if args.part == "test":
        require_plan_2()
    charts = load_charts("mdace", args.part, EVERY)
    if args.step == "corrected":
        corrected(charts, args.part)
    elif args.step == "review":
        review(charts, args.reviewer, args.port)
    else:
        {"search": search, "crossed": crossed, "reseed": reseed,
         "workbook": workbook, "records": records}[args.step](charts)


if __name__ == "__main__":
    main()
