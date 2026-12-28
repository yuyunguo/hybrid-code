"""Write every aggregate result and the main figure. Output holds no chart identifiers."""
import argparse
import json
import logging
from dataclasses import asdict
from pathlib import Path
from typing import Any

import matplotlib
import pandas as pd

matplotlib.use("Agg")
from matplotlib import pyplot as plt  # noqa: E402

from study.analyze import holm, sensitivity_difference  # noqa: E402
from study.config import StudyConfig  # noqa: E402
from study.final import (  # noqa: E402
    VERIFIERS, by_code, h1_block, layer_counts, natural_errors, rejection_rates, semantic_plants,
    subgroup_table, workload,
)
from study.results import h2_test, scores_by_verifier  # noqa: E402

logger = logging.getLogger(__name__)
CONFIG = StudyConfig()
ALPHA = 0.05
MIN_CHARTS = 20
CATEGORY = 3
IDS = {"chart_id": str, "patient_id": str}
LABELS = {
    "specificity": "Wrong specificity", "negated": "Negated", "historical": "Historical",
    "unsupported": "Unsupported", "gemma3:27b": "Gemma 3", "gpt-oss:20b": "gpt-oss",
}
# Okabe-Ito colors, readable with color vision deficiency.
COLORS = {"V3": "#0072B2", "V4": "#E69F00", "V5": "#009E73"}
NAMES = {"V3": "V3 rules", "V4": "V4 language model", "V5": "V5 rules or language model"}


def _load(folder: Path, name: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    return (pd.read_csv(folder / f"{name}_charts.csv", dtype=IDS),
            pd.read_csv(folder / f"{name}_decisions.csv", dtype=IDS))


def _cohort(charts: pd.DataFrame) -> dict[str, Any]:
    per_chart = charts["codes"].str.split().str.len()
    return {
        "charts": len(charts), "patients": int(charts["patient_id"].nunique()),
        "codes": int(per_chart.sum()), "median_codes": float(per_chart.median()),
        "characters_quartiles": charts["characters"].quantile([0.25, 0.5, 0.75]).tolist(),
        **{k: charts[k].value_counts().to_dict() for k in ("age", "sex", "race")},
    }


def _without_near_misses(codes: pd.DataFrame, charts: pd.DataFrame) -> pd.DataFrame:
    """Drop natural errors that share a category with a reference code."""
    known = {
        row.chart_id: {c[:CATEGORY] for c in row.codes.split()} for row in charts.itertuples()}
    near = [code[:CATEGORY] in known[c] for code, c in zip(codes["code"], codes["chart_id"])]
    return codes[~(pd.Series(near, index=codes.index) & (codes["kind"] == "natural")
                   & ~codes["correct"])]


def _gap(codes: pd.DataFrame, n_boot: int, seed: int) -> dict[str, float]:
    planted, natural = semantic_plants(codes), natural_errors(codes)
    return asdict(sensitivity_difference(
        planted.assign(rejected=planted["V3"]), natural.assign(rejected=natural["V3"]),
        n_boot, seed))


def build(tables: Path, part: str, out: Path, n_boot: int, seed: int) -> None:
    """Compute the results named in the plan and save them.

    Args:
        tables: Folder with the saved charts and decisions.
        part: "dev" for a rehearsal on pilot charts, or "test".
        out: Folder for `results.json` and one CSV file per table.
    """
    out.mkdir(parents=True, exist_ok=True)
    result: dict[str, Any] = {"part": part, "cohort": {}, "unread_codes": {}}
    codes_for: dict[str, pd.DataFrame] = {}
    for dataset in ("mdace", "mimiciv"):
        charts, decisions = _load(tables, f"{dataset}_{part}")
        codes = codes_for[dataset] = by_code(decisions)
        natural = codes[codes["kind"] == "natural"]
        result["cohort"][dataset] = _cohort(charts)
        result["unread_codes"][dataset] = int(codes["unread"].sum())
        names = [name for name in VERIFIERS if name in codes]
        reference = int(charts["codes"].str.split().str.len().sum())
        made = {
            "rates": rejection_rates(codes), "layers": layer_counts(decisions, "V3"),
            "workload": workload(codes, names[1:]),
            "scores": scores_by_verifier(natural, reference, names),
            "subgroups": pd.concat([
                subgroup_table(codes, charts, v, MIN_CHARTS).assign(verifier=v)
                for v in ("V3", "V5")]),
        }
        for name, table in made.items():
            table.to_csv(out / f"{name}_{dataset}.csv", index=False)
        if dataset == "mdace":
            result["h1"], *result["h1_other_verifiers"] = [
                h1_block(codes, v, n_boot, seed) for v in ("V3", "V4", "V5")]
            result["h1_sensitivity"] = {
                "category": _gap(_without_near_misses(codes, charts), n_boot, seed),
                "tipping_by_generator": _tipping_by_generator(codes)}
            draw_figure(made["rates"], out / "figure1")
        elif (tables / f"mimiciv_plm_{part}_decisions.csv").exists():
            plm = by_code(pd.read_csv(tables / f"mimiciv_plm_{part}_decisions.csv", dtype=IDS))
            scores_by_verifier(plm, reference, [v for v in VERIFIERS if v in plm]).to_csv(
                out / "scores_plm.csv", index=False)
    pairs = codes_for["mimiciv"]
    pairs = pairs[pairs["kind"] == "natural"]
    h2 = h2_test(pairs, n_boot, seed)
    unread = pairs[~pairs["chart_id"].isin(pairs.loc[pairs["unread"], "chart_id"])]
    adjusted = holm([result["h1"]["p"], h2.p])
    result["h1"].update(
        p_holm=adjusted[0], supported=result["h1"]["gap"] > 0 and adjusted[0] < ALPHA)
    result["h2"] = {**asdict(h2), "p_holm": adjusted[1], "supported": h2.met and adjusted[1] < ALPHA}
    result["h2_without_unread_charts"] = asdict(h2_test(unread, n_boot, seed))
    (out / "results.json").write_text(json.dumps(result, indent=1))
    logger.info("Results written for part %s", part)


def _tipping_by_generator(codes: pd.DataFrame) -> dict[str, Any]:
    """Return the tipping point with each generator's natural errors alone."""
    found = {}
    for name in sorted(codes.loc[codes["kind"] == "natural", "group"].unique()):
        mine = codes[(codes["kind"] == "planted") | (codes["group"] == name)]
        found[name] = h1_block(mine, "V3", 100, CONFIG.seed)["tipping_point"]
    return found


def draw_figure(rates: pd.DataFrame, path: Path) -> None:
    """Draw rejection rates: planted classes beside each generator's natural errors."""
    kinds = ("planted", "natural error, valid code")
    shown = rates[rates["kind"].isin(kinds) & rates["group"].isin(list(LABELS))]
    order = [g for g in LABELS if g in set(shown["group"])]
    shown = shown.set_index("group").loc[order]
    fig, axis = plt.subplots(figsize=(7.6, 3.8))
    width = 0.2
    present = [name for name in COLORS if name in shown]
    for i, name in enumerate(present):
        places = [x + (i - (len(present) - 1) / 2) * width for x in range(len(order))]
        axis.bar(places, 100 * shown[name], width * 0.92, color=COLORS[name], label=NAMES[name])
    split = int((shown["kind"] == kinds[0]).sum()) - 0.5
    axis.axvline(split, color="0.6", linewidth=0.8, linestyle="--")
    axis.set_xticks(range(len(order)), [f"{LABELS[g]}\n(n={shown.loc[g, 'n']})" for g in order])
    axis.set_ylim(0, 108)
    axis.set_yticks(range(0, 101, 20))
    axis.set_ylabel("Codes rejected (%)")
    for x, text in ((split / 2 - 0.25, "Planted errors"),
                    ((split + len(order) - 0.5) / 2, "Natural errors")):
        axis.text(x, 102, text, ha="center", fontweight="bold")
    axis.spines[["top", "right"]].set_visible(False)
    axis.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=4, frameon=False)
    for kind in ("pdf", "png"):
        fig.savefig(path.with_suffix(f".{kind}"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    """Build results for pilot or test charts."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", choices=["dev", "test"], required=True)
    parser.add_argument("--n-boot", type=int, default=10_000)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    out = CONFIG.data_dir / "results" / args.part
    build(CONFIG.data_dir / "tables", args.part, out, args.n_boot, CONFIG.seed)


if __name__ == "__main__":
    main()
