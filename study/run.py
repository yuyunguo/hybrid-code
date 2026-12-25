"""Command line for study runs. Logs show counts only, never note text."""
import argparse
import hashlib
import logging
from pathlib import Path

from study.charts import Chart, split
from study.cohort import load_mimiciv
from study.config import ROOT, StudyConfig
from study.db import connect
from study.generate import GENERATORS, run_generation
from study.mdace import load_mdace
from study.ollama import OllamaClient

logger = logging.getLogger(__name__)
CONFIG = StudyConfig()
MDACE_DEV_PATIENTS = 50
MDACE_FOLDER = CONFIG.data_dir / "external" / "mdace" / "MDACE-main"


class LockedTestSet(RuntimeError):
    """Test charts were requested before the analysis plan was frozen."""


def require_unlocked(part: str, plan_dir: Path = ROOT / "plan") -> None:
    """Allow test charts only if the approved plan exists and is unchanged."""
    if part != "test":
        return
    plan, seal = plan_dir / "analysis-plan-v1.md", plan_dir / "analysis-plan-v1.sha256"
    if not (plan.exists() and seal.exists()):
        raise LockedTestSet("Test charts are locked until the analysis plan is approved")
    if hashlib.sha256(plan.read_bytes()).hexdigest() != seal.read_text().split()[0]:
        raise LockedTestSet("The analysis plan changed after approval")


def load_charts(dataset: str, part: str, n: int) -> list[Chart]:
    """Load development or test charts from one dataset."""
    require_unlocked(part)
    if dataset == "mimiciv":
        return load_mimiciv("train" if part == "dev" else "test", n, CONFIG.seed)
    conn = connect("mimiciii")
    try:
        charts = load_mdace(MDACE_FOLDER, conn)
    finally:
        conn.close()
    parts = split([c.patient_id for c in charts], MDACE_DEV_PATIENTS, CONFIG.seed)
    return [c for c in charts if parts[c.patient_id] == part][:n]


def main() -> None:
    """Run code generation for one dataset, part, and model."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["generate"])
    parser.add_argument("--dataset", choices=["mimiciv", "mdace"], required=True)
    parser.add_argument("--part", choices=["dev", "test"], default="dev")
    parser.add_argument("--n", type=int, default=100)
    parser.add_argument("--model", choices=GENERATORS, required=True)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    charts = load_charts(args.dataset, args.part, args.n)
    name = f"{args.dataset}_{args.part}_{args.model.replace(':', '-')}.jsonl"
    run_generation(charts, args.model, OllamaClient(), CONFIG.data_dir / "generations" / name)


if __name__ == "__main__":
    main()
