"""Command line for study runs. Logs show counts only, never note text."""
import argparse
import hashlib
import logging
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable, Sequence

from study.charts import Chart, split
from study.cohort import load_mimiciv
from study.config import ROOT, StudyConfig
from study.db import connect
from study.evidence import search_items
from study.excerpt_judge import judge_questions
from study.generate import GENERATORS, run_generation
from study.mdace import load_mdace
from study.mentions import LABELER, find_candidates, label_mentions, phrases_by_code
from study.ollama import OllamaClient
from study.panel import PANEL, Item, choose_items, judge_items
from study.plant import Mention, PlantContext
from study.review import Question, Session, build_questions, make_server
from study.review_sample import (
    PHYSICIAN_COUNTS, PILOT_COUNTS, ReviewItem, choose_review, physician_share, search_list,
    with_coded,
)
from study.review_setup import all_searches, check_search
from study.trials import (
    Trial, append_row, natural_trials, planted_trials, read_rows, reference_trials, run_trials,
)
from study.verify import AcceptAll, Catalog, Legacy, LlmVerifier, Symbolic, Verifier

logger = logging.getLogger(__name__)
CONFIG = StudyConfig()
MDACE_DEV_PATIENTS = 50
LABEL_BATCH = 25
# Pilot panel sample: codes per chart, and per chart and model.
PANEL_REFERENCES, PANEL_NATURALS = 4, 2
# V3 was tuned on the first 300 sampled development charts, so checks start after them.
TUNING_CHARTS = 300
MDACE_FOLDER = CONFIG.data_dir / "external" / "mdace" / "MDACE-main"


class LockedTestSet(RuntimeError):
    """Test charts were requested before the analysis plan was frozen."""


def require_unlocked(
    part: str, plan_dir: Path = ROOT / "plan", name: str = "analysis-plan-v1"
) -> None:
    """Allow test charts only if the approved plan exists and is unchanged."""
    if part != "test":
        return
    plan, seal = plan_dir / f"{name}.md", plan_dir / f"{name}.sha256"
    if not (plan.exists() and seal.exists()):
        raise LockedTestSet("Test charts are locked until the analysis plan is approved")
    if hashlib.sha256(plan.read_bytes()).hexdigest() != seal.read_text().split()[0]:
        raise LockedTestSet("The analysis plan changed after approval")


@lru_cache(maxsize=1)
def load_mdace_charts() -> tuple[Chart, ...]:
    """Load all MDACE charts once. Their annotated wording and code mix are shared."""
    conn = connect("mimiciii")
    try:
        return tuple(load_mdace(MDACE_FOLDER, conn))
    finally:
        conn.close()


def load_charts(dataset: str, part: str, n: int) -> list[Chart]:
    """Load development or test charts from one dataset."""
    require_unlocked(part)
    if dataset == "mimiciv" and part == "confirm":
        return load_mimiciv("train", TUNING_CHARTS + n, CONFIG.seed)[TUNING_CHARTS:]
    if dataset == "mimiciv":
        return load_mimiciv("train" if part == "dev" else "test", n, CONFIG.seed)
    charts = load_mdace_charts()
    parts = split([c.patient_id for c in charts], MDACE_DEV_PATIENTS, CONFIG.seed)
    return [c for c in charts if parts[c.patient_id] == part][:n]


def judge_for(group: str) -> str:
    """Return the LLM that judges a trial: never the model that produced the codes."""
    return GENERATORS[1] if group == GENERATORS[0] else GENERATORS[0]


def labeled_charts(rows: Sequence[dict[str, Any]]) -> set[str]:
    """Return charts that need no labeling: labeled, retried in halves, or without candidates."""
    return {
        row["chart_id"] for row in rows
        if row["mentions"] or not row["candidates"] or row.get("retried")
    }


def label_mdace(charts: Sequence[Chart], client: OllamaClient, path: Path) -> None:
    """Label mentions of uncoded conditions, saving as it goes."""
    done = labeled_charts(read_rows(path))
    every = load_mdace_charts()
    for chart in charts:
        if chart.chart_id in done:
            continue
        candidates = find_candidates(chart, every, None, CONFIG.seed)
        mentions = [
            mention for start in range(0, len(candidates), LABEL_BATCH)
            for mention in label_mentions(
                chart, candidates[start:start + LABEL_BATCH], LABELER, client)
        ]
        row = {"chart_id": chart.chart_id, "candidates": len(candidates),
               "mentions": [[m.code, m.label] for m in mentions], "retried": True}
        append_row(path, row)


def plant_context(part: str) -> PlantContext:
    """Return what inserting errors into MDACE charts needs, from the saved labels."""
    every = load_mdace_charts()
    labels = read_rows(CONFIG.data_dir / "mentions" / f"mdace_{part}.jsonl")
    return PlantContext(
        pool=tuple(code for c in every for code in sorted(c.codes)),
        phrases=phrases_by_code(every),
        mentions={row["chart_id"]: tuple(Mention(*m) for m in row["mentions"]) for row in labels},
    )


def build_trials(dataset: str, part: str, charts: Sequence[Chart]) -> list[Trial]:
    """Return natural and reference trials, plus planted ones for MDACE."""
    rows = [
        row for path in sorted((CONFIG.data_dir / "generations").glob(f"{dataset}_{part}_*.jsonl"))
        for row in read_rows(path)
    ]
    trials = natural_trials(charts, rows) + reference_trials(charts)
    if dataset != "mdace":
        return trials
    return trials + planted_trials(charts, plant_context(part), CONFIG.seed)


def verify(
    dataset: str, part: str, charts: Sequence[Chart], names: Sequence[str], kinds: Sequence[str]
) -> None:
    """Run the named verifiers. V5 is derived later from V3 and V4."""
    trials = [t for t in build_trials(dataset, part, charts) if t.kind in kinds]
    path = CONFIG.data_dir / "decisions" / f"{dataset}_{part}.jsonl"
    makers: dict[str, Callable[[], Verifier]] = {
        "V0": AcceptAll, "V1": Catalog, "V2": Legacy, "V3": Symbolic}
    for name in names:
        if name != "V4":
            run_trials(trials, charts, name, makers[name](), path)
            continue
        for model in GENERATORS:
            mine = [t for t in trials if judge_for(t.group) == model]
            run_trials(mine, charts, "V4", LlmVerifier(model, OllamaClient()), path)


def panel(dataset: str, part: str, charts: Sequence[Chart]) -> None:
    """Have each panel model judge the same blinded codes, one model after the other."""
    items = choose_items(
        charts, build_trials(dataset, part, charts), PANEL_REFERENCES, PANEL_NATURALS, CONFIG.seed)
    logger.info("Panel sample: %d codes", len(items))
    for model in PANEL:
        path = CONFIG.data_dir / "panel" / f"{dataset}_{part}.jsonl"
        judge_items(items, charts, model, OllamaClient(), path)


def gate_items(charts: Sequence[Chart], trials: Sequence[Trial]) -> list[Item]:
    """Return the human-assigned codes sampled for the panel, used to test the search."""
    codes = {chart.chart_id: chart.codes for chart in charts}
    items = choose_items(charts, trials, PANEL_REFERENCES, PANEL_NATURALS, CONFIG.seed)
    return [item for item in items if item.code in codes[item.chart_id]]


def search(dataset: str, part: str, charts: Sequence[Chart]) -> None:
    """Have two models list evidence lines for the test codes and the review codes."""
    trials = build_trials(dataset, part, charts)
    review = search_list(choose_review(charts, trials, PILOT_COUNTS, CONFIG.seed))
    wanted = {(i.chart_id, i.code) for i in [*gate_items(charts, trials), *review]}
    items = [Item(chart_id, code) for chart_id, code in sorted(wanted)]
    logger.info("Evidence search: %d codes", len(items))
    for model in PANEL:
        path = CONFIG.data_dir / "evidence" / f"{dataset}_{part}.jsonl"
        search_items(items, charts, model, OllamaClient(), path)


def questions_for(
    dataset: str, part: str, charts: Sequence[Chart], items: Sequence[ReviewItem],
    trials: Sequence[Trial],
) -> list[Question]:
    """Join codes to their excerpts, if the evidence search passed its test."""
    gate = gate_items(charts, trials)
    rows = read_rows(CONFIG.data_dir / "evidence" / f"{dataset}_{part}.jsonl")
    wanted = [*gate, *search_list(items)]
    searches = all_searches(wanted, charts, load_mdace_charts(), rows, PANEL)
    check_search(gate, charts, searches)
    return build_questions(items, charts, searches)


def judge(dataset: str, part: str, charts: Sequence[Chart]) -> None:
    """Have each local model judge the review codes and the human-assigned test codes."""
    trials = build_trials(dataset, part, charts)
    items = with_coded(
        choose_review(charts, trials, PILOT_COUNTS, CONFIG.seed), gate_items(charts, trials))
    questions = questions_for(dataset, part, charts, items, trials)
    for model in PANEL:
        path = CONFIG.data_dir / "excerpt_judge" / f"{dataset}_{part}.jsonl"
        judge_questions(questions, model, OllamaClient(), path)


def review(dataset: str, part: str, charts: Sequence[Chart], reviewer: str, port: int) -> None:
    """Open the local page with the physician's part of the review questions."""
    trials = build_trials(dataset, part, charts)
    items = physician_share(
        choose_review(charts, trials, PILOT_COUNTS, CONFIG.seed), PHYSICIAN_COUNTS, CONFIG.seed)
    questions = questions_for(dataset, part, charts, items, trials)
    path = CONFIG.data_dir / "review" / f"{dataset}_{part}_{reviewer}.jsonl"
    server = make_server(Session(questions, path), port)
    logger.info("Open http://127.0.0.1:%d in a browser. Press Control-C to stop.", port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logger.info("Stopped. Answers are saved.")
    finally:
        server.server_close()


def main() -> None:
    """Run one step for one dataset and part."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "step", choices=["generate", "mentions", "verify", "panel", "search", "judge", "review"])
    parser.add_argument("--dataset", choices=["mimiciv", "mdace"], required=True)
    parser.add_argument("--part", choices=["dev", "confirm", "test"], default="dev")
    parser.add_argument("--n", type=int, default=100)
    parser.add_argument("--model", choices=GENERATORS)
    parser.add_argument("--verifiers", nargs="+", default=["V0", "V1", "V2", "V3"])
    parser.add_argument("--kinds", nargs="+", default=["natural", "reference", "planted"])
    parser.add_argument("--reviewer", choices=["author", "independent"], default="author")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    charts = load_charts(args.dataset, args.part, args.n)
    if args.step == "generate":
        if not args.model:
            parser.error("generate needs --model")
        name = f"{args.dataset}_{args.part}_{args.model.replace(':', '-')}.jsonl"
        run_generation(charts, args.model, OllamaClient(), CONFIG.data_dir / "generations" / name)
    elif args.step == "mentions":
        path = CONFIG.data_dir / "mentions" / f"mdace_{args.part}.jsonl"
        label_mdace(charts, OllamaClient(), path)
    elif args.step == "panel":
        panel(args.dataset, args.part, charts)
    elif args.step == "search":
        search(args.dataset, args.part, charts)
    elif args.step == "judge":
        judge(args.dataset, args.part, charts)
    elif args.step == "review":
        review(args.dataset, args.part, charts, args.reviewer, args.port)
    else:
        verify(args.dataset, args.part, charts, args.verifiers, args.kinds)


if __name__ == "__main__":
    main()
