"""Write the manuscript's numbers, tables, and figure from saved results."""
import argparse
import json
import logging
import shutil
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Mapping, Optional, Sequence

import pandas as pd

from study import generate, mentions
from study.build_results import MIN_CHARTS
from study.config import StudyConfig
from study.final import VERIFIERS, by_code, by_group, semantic_plants
from study.post_hoc import doubtful, marked
from study.results import h2_test
from study.paper import (
    class_gaps, macros, rate_table, score_table, share, subgroup_rates, tex_number,
)
from study.results import tipping_point
from study.trials import read_rows
from study.verify import llm

logger = logging.getLogger(__name__)
CONFIG = StudyConfig()
IDS = {"chart_id": str, "patient_id": str}
WORDS = dict(zip(VERIFIERS, ("VZero", "VOne", "VTwo", "VThree", "VFour", "VFive")))
TITLES = dict(zip(VERIFIERS, (
    "No verification", "Code-list check", "Basic rules", "Rule-based", "Language-model", "Combined")))
SHORT = {"gemma3:27b": "Gemma", "gpt-oss:20b": "Gpt", "plm-icd": "Plm"}
NAMES = {
    "gemma3:27b": "Gemma 3", "gpt-oss:20b": "gpt-oss", "plm-icd": "PLM-ICD",
    "specificity": "Wrong specificity", "negated": "Negated", "historical": "Historical",
    "unsupported": "Unsupported", "nonexistent": "Nonexistent", "excludes1": "Excludes1 conflict",
    "reference": "Human-assigned codes",
}
KINDS = {
    "planted": "Inserted error", "natural error, valid code": "Natural error, valid code",
    "natural error, invalid code": "Natural error, invalid code",
    "natural correct": "Correct proposed code", "reference": "Reference code",
}
LAYER_KINDS = {"planted": "Inserted", "natural": "Proposed by models"}
RULES = {"catalog": "Not billable", "evidence": "No supporting mention", "negation": "Negated",
         "history": "Only historical", "excludes1": "Excludes1 conflict"}
FACTORS = {"age": "Age (y)", "sex": "Sex", "race": "Race and ethnicity", "length": "Record length"}


def percent(est: float, lo: Optional[float] = None, hi: Optional[float] = None) -> str:
    """Write a share as a percentage, with its interval if given."""
    text = [f"{100 * v:.1f}".replace("-", "$-$") for v in (est, lo, hi) if v is not None]
    return text[0] if len(text) == 1 else f"{text[0]} ({text[1]}--{text[2]})"


def latex_table(header: Sequence[str], rows: Sequence[Sequence[str]], left: int = 1) -> str:
    """Return a plain LaTeX tabular; the first `left` columns are left-aligned."""
    layout = "l" * left + "r" * (len(header) - left)
    lines = [" & ".join(row) + " \\\\" for row in rows]
    return "\n".join([
        f"\\begin{{tabular}}{{{layout}}}", "\\hline", " & ".join(header) + " \\\\", "\\hline",
        *lines, "\\hline", "\\end{tabular}", ""])


def _removals(codes: pd.DataFrame, prefix: str, kept: Any) -> dict[str, str]:
    """Return counts of what the rule-based verifier removed from one coder's codes.

    `kept` is the same coder's kept count in the score table, which must agree.
    """
    rejected = codes["V3"].astype(bool)
    removed = codes[rejected]
    right = int(removed["correct"].sum())
    assert int(kept) == len(codes) - len(removed), (prefix, kept, len(codes), len(removed))
    return {
        f"{prefix}Proposed": tex_number(len(codes)), f"{prefix}Rejected": tex_number(len(removed)),
        f"{prefix}RejectedCorrect": tex_number(right),
        f"{prefix}RejectedWrong": tex_number(len(removed) - right),
    }


def _triple(row: Any, key: str) -> str:
    return percent(row[key], row[f"{key}_lo"], row[f"{key}_hi"])


def _rates(table: pd.DataFrame, names: Sequence[str]) -> str:
    rows = []
    for kind, label in KINDS.items():
        part = table[table["kind"] == kind].set_index("group")
        for group in [g for g in part.index if g]:
            row = part.loc[group]
            rows.append([label, NAMES.get(group, group), tex_number(int(row["n"])),
                         *(_triple(row, name) for name in names)])
    return latex_table(["Codes", "Class or source", "n", *(TITLES[v] for v in names)], rows, 2)


def _scores(table: pd.DataFrame) -> str:
    return latex_table(["Source", "Verifier", "Kept", "Precision", "Recall", "$F_1$"], [
        [NAMES.get(r["group"], r["group"]), TITLES[r["verifier"]], tex_number(r["kept"]),
         *(_triple(r, key) for key in ("precision", "recall", "f1"))]
        for r in table.to_dict("records")], 2)


def _layers(path: Path) -> str:
    table = pd.read_csv(path)
    return latex_table(["Codes", "Rule", "Wrong", "Correct"], [
        [LAYER_KINDS.get(r["kind"], r["kind"].capitalize()), RULES.get(r["layer"], r["layer"]), tex_number(r["wrong"]),
         tex_number(r["correct"])] for r in table.to_dict("records")], 2)


def _subgroups(table: pd.DataFrame) -> str:
    keys = ("V3_sens", "V3_lost", "V5_sens", "V5_lost")
    rows = []
    for r in table.to_dict("records"):
        found = [r.get(key) for key in keys]
        level = str(r["level"]).replace("<", "$<$")
        rows.append([FACTORS[r["factor"]], level, str(r["charts"]), tex_number(r["errors"]),
                     tex_number(r["correct"]),
                     *(percent(*v) if isinstance(v, tuple) else "---" for v in found)])
    return latex_table(["Factor", "Group", "Records", "Errors", "Correct", "Rule: errors rejected",
                        "Rule: correct rejected", "Comb: errors rejected", "Comb: correct rejected"], rows, 2)


def _split(table: pd.DataFrame) -> pd.DataFrame:
    """Give each interval limit its own column, so every printed number can be traced."""
    found = table.copy()
    for key in [c for c in table if c.startswith(("V3_", "V5_"))]:
        for place, end in enumerate(("", "_lo", "_hi")):
            found[f"{key}{end}"] = [v[place] if isinstance(v, tuple) else None for v in table[key]]
    return found


def _cohort(cohort: Mapping[str, Any]) -> str:
    sides = [cohort["mdace"], cohort["mimiciv"]]
    rows = [["Records", *(tex_number(s["charts"]) for s in sides)],
            ["Patients", *(tex_number(s["patients"]) for s in sides)],
            ["Reference codes", *(tex_number(s["codes"]) for s in sides)],
            ["Codes per record, median", *(f"{s['median_codes']:g}" for s in sides)],
            ["Characters per record, median (IQR)", *(
                "{1:,.0f} ({0:,.0f}--{2:,.0f})".format(*s["characters_quartiles"]) for s in sides)]]
    for factor in ("age", "sex", "race"):
        for level in sorted(set(sides[0][factor]) | set(sides[1][factor])):
            counts = [s[factor].get(level, 0) for s in sides]
            rows.append([f"{FACTORS[factor]}: {level.replace('<', '$<$')}, n (\\%)", *(
                f"{c} ({100 * c / s['charts']:.1f})" for c, s in zip(counts, sides))])
    return latex_table(["Characteristic", "MDACE", "MIMIC-IV"], rows)


def interval(name: str, found: Mapping[str, float], sign: int = 1) -> dict[str, str]:
    """Return an estimate and its limits as three named numbers."""
    lo, hi = sorted((sign * found["lo"], sign * found["hi"]))
    est = sign * found["est"] if "est" in found else sign * found["gap"]
    return {name: percent(est), f"{name}Lo": percent(lo), f"{name}Hi": percent(hi)}


def _hypotheses(result: Mapping[str, Any]) -> dict[str, str]:
    h1, h2, clean = result["h1"], result["h2"], result["h2_without_unread_charts"]
    near = result["h1_sensitivity"]["category"]
    found = {"HOnePlanted": percent(h1["planted"]), "HOneNatural": percent(h1["natural"]),
             "HOneFalseReject": percent(h1["false_reject"]), **interval("HOneGap", h1),
             "HOnePlantedN": tex_number(h1["planted_n"]), "HOneNaturalN": tex_number(h1["natural_n"]),
             **interval("HOneCategory", near),
             "HOneCategoryNatural": percent(h1["planted"] - near["est"])}
    points = {"HOneTip": h1["tipping_point"], **{
        f"HOneTip{SHORT.get(k, 'Other')}": v
        for k, v in result["h1_sensitivity"]["tipping_by_generator"].items()}}
    found.update({k: "none" if v is None else f"{100 * v:.0f}" for k, v in points.items()})
    for block in result["h1_other_verifiers"]:
        word = WORDS[block["verifier"]]
        found.update({f"{word}Planted": percent(block["planted"]),
                      f"{word}Natural": percent(block["natural"]), **interval(f"{word}Gap", block)})
    for name, part in (("HTwo", h2), ("HTwoClean", clean)):
        found.update({**interval(f"{name}Gain", part["gain"]),
                      **interval(f"{name}SpecLoss", part["specificity"], -1)})
    return found


def _counts(name: str, codes: pd.DataFrame, side: Mapping[str, Any]) -> dict[str, str]:
    natural = codes[codes["kind"] == "natural"]
    wrong, right = natural[~natural["correct"]], natural[natural["correct"]]
    found = {
        f"{name}Charts": tex_number(side["charts"]), f"{name}Patients": tex_number(side["patients"]),
        f"{name}Codes": tex_number(side["codes"]), f"{name}Proposed": tex_number(len(natural)),
        f"{name}Judged": tex_number(len(codes)), f"{name}Wrong": tex_number(len(wrong)),
        f"{name}Invalid": tex_number(int((~natural["valid"]).sum())),
        f"{name}InvalidPct": percent(share(~natural["valid"], natural)),
        f"{name}WrongPct": percent(share(~natural["correct"], natural)),
        f"{name}Unread": tex_number(int(codes["unread"].sum())),
        f"{name}ExtraWrong": tex_number(int((wrong["V5"] & ~wrong["V3"]).sum())),
        f"{name}ExtraCorrect": tex_number(int((right["V5"] & ~right["V3"]).sum())),
    }
    for verifier in ("VThree", "VFour", "VFive"):
        column = {word: v for v, word in WORDS.items()}[verifier]
        if len(right) and len(wrong):
            found[f"{name}Sens{verifier}"] = percent(by_group(wrong, column))
            found[f"{name}Spec{verifier}"] = percent(1 - by_group(right, column))
    return found


def _group_facts(name: str, groups: pd.DataFrame) -> dict[str, str]:
    """Return the combined verifier's rates for the patient groups named in the text."""
    table = groups.set_index("level")
    lost = table.loc[table["factor"] == "race", "V5_lost"].dropna()
    found: dict[str, str] = {}
    if "Hispanic or Latino" in lost:
        others = [value[0] for level, value in lost.items() if level != "Hispanic or Latino"]
        est, lo, hi = lost["Hispanic or Latino"]
        found = {**interval(f"{name}LostHispanic", {"est": est, "lo": lo, "hi": hi}),
                 f"{name}LostOthersMin": percent(min(others)),
                 f"{name}LostOthersMax": percent(max(others))}
    for level, word in (("18-44", "Young"), ("80+", "Old")):
        value = table["V5_sens"].get(level)
        if isinstance(value, tuple):
            found[f"{name}Sens{word}"] = percent(value[0])
    return found


def doubtful_rates(codes: pd.DataFrame, rechecked: Sequence[Mapping[str, Any]]) -> dict[str, str]:
    """Return how often the rules rejected the inserted codes a second look made doubtful, and the rest."""
    unsure = marked(codes, doubtful(rechecked))
    planted = semantic_plants(codes).assign(doubtful=unsure)
    found: dict[str, str] = {}
    for group, part in planted.groupby("group"):
        gone, kept = part[part["doubtful"]], part[~part["doubtful"]]
        word = group.capitalize()
        if len(gone) and len(kept):
            found.update({f"Doubtful{word}N": str(len(gone)), f"Doubtful{word}Rejected": percent(gone["V3"].mean()),
                           f"Kept{word}N": str(len(kept)), f"Kept{word}Rejected": percent(kept["V3"].mean())})
    return found


def _prompts() -> str:
    """Return the exact prompts in the code, so the appendix cannot drift from it."""
    from study import evidence, panel
    from study.verify import corrected

    fixed = SimpleNamespace(SYSTEM=llm.SYSTEM, INSTRUCTIONS=corrected.INSTRUCTIONS)
    steps: dict[str, Any] = {"Code generation": generate, "Mention labeling": mentions,
             "Language-model verifier": llm,
             "Language-model verifier with the corrected instructions of Section~\\ref{sec:supporting}": fixed,
             "Passage search for the review (two models that are not verifiers in this study)": evidence,
             "Judging by the two reviewer models of Section~\\ref{sec:pilot}": panel}
    return "".join(
        f"\\paragraph{{{name}.}}\n\\begin{{Verbatim}}[breaklines=true,fontsize=\\small,"
        "breaksymbolleft={},breaksymbolright={},breakanywheresymbolpre={},breakanywheresymbolpost={}]\n"
        f"System: {step.SYSTEM}\n\nUser: {step.INSTRUCTIONS.strip()}\n\\end{{Verbatim}}\n"
        for name, step in steps.items())


def build_paper(
    tables: Path, results: Path, part: str, out: Path, n_boot: int, seed: int,
    generations: Optional[Path] = None,
) -> None:
    """Write `macros.tex`, one file per table, and the figure into the manuscript folder."""
    out.mkdir(parents=True, exist_ok=True)
    result = json.loads((results / "results.json").read_text())
    values = _hypotheses(result)
    texts = {"cohort": _cohort(result["cohort"])}
    comparisons = 0
    for name, short in (("mdace", "Mdace"), ("mimiciv", "Mimic")):
        charts = pd.read_csv(tables / f"{name}_{part}_charts.csv", dtype=IDS)
        codes = by_code(pd.read_csv(tables / f"{name}_{part}_decisions.csv", dtype=IDS))
        natural = codes[codes["kind"] == "natural"]
        names = [v for v in VERIFIERS if v in codes]
        reference = charts["codes"].str.split().str.len().groupby(charts["patient_id"]).sum()
        scores = [score_table(natural, reference, names, n_boot, seed)]
        plm = tables / f"mimiciv_plm_{part}_decisions.csv"
        if name == "mimiciv" and plm.exists():
            other = by_code(pd.read_csv(plm, dtype=IDS))
            plm_score = score_table(
                other, reference, [v for v in VERIFIERS if v in other], n_boot, seed)
            scores.append(plm_score)
            # What the rule-based verifier removed from each coder's codes (a True V-column
            # means rejected). Must agree with the score table's kept counts.
            kept = plm_score.loc[plm_score["verifier"] == "V3", "kept"].iloc[0]
            values.update(_removals(other, "Plm", kept))
        score = pd.concat(scores)
        if name == "mimiciv":
            # The same counts for the two general-purpose models, for contrast with PLM-ICD.
            for generator in sorted(natural["group"].unique()):
                mine = natural[natural["group"] == generator]
                kept = score.loc[(score["group"] == generator) & (score["verifier"] == "V3"), "kept"].iloc[0]
                values.update(_removals(mine, f"{SHORT.get(generator, 'Other')}Mimic", kept))
        rates = rate_table(codes, names[1:], n_boot, seed)
        groups = subgroup_rates(codes, charts, MIN_CHARTS, n_boot, seed)
        keys = [key for key in ("V3_sens", "V3_lost", "V5_sens", "V5_lost") if key in groups]
        comparisons += int(groups[keys].notna().sum().sum()) if keys else 0
        texts.update({
            f"rates_{name}": _rates(rates, names[1:]), f"scores_{name}": _scores(score),
            f"layers_{name}": _layers(results / f"layers_{name}.csv"),
            f"subgroups_{name}": _subgroups(groups),
        })
        for kind, table in (("rates", rates), ("scores", score), ("subgroups", _split(groups))):
            table.to_csv(results / f"paper_{kind}_{name}.csv", index=False)
        values.update(_counts(short, codes, result["cohort"][name]))
        if "V5_lost" in groups:
            values.update(_group_facts(short, groups))
        values.update({
            f"F{short}{SHORT.get(r['group'], 'Other')}{WORDS[r['verifier']]}": f"{r['f1']:.2f}"
            for r in score.to_dict("records")})
        work = pd.read_csv(results / f"workload_{name}.csv").set_index("verifier")
        values.update({f"{short}Read{WORDS[v]}": f"{work.loc[v, 'flagged_per_error']:.2f}"
                       for v in ("V3", "V5")})
        if name == "mdace":
            reference = rates[(rates["kind"] == "reference") & (rates["group"] == "reference")]
            if len(reference):
                rejected = float(reference.iloc[0]["V3"])
                tip = tipping_point(result["h1"]["planted"], result["h1"]["natural"], rejected)
                values.update({"RefRejectedVThree": percent(rejected),
                               "HOneTipRef": "none" if tip is None else f"{100 * tip:.0f}"})
            for r in rates[rates["kind"] == "planted"].to_dict("records"):
                for v in ("V3", "V4", "V5"):
                    values[f"Rate{r['group'].rstrip('1').capitalize()}{WORDS[v]}"] = percent(r[v])
            for r in class_gaps(codes, "V3", n_boot, seed).to_dict("records"):
                values.update(interval(f"Gap{r['group'].capitalize()}", r))
            values.update(doubtful_rates(codes, read_rows(results.parent.parent / "recheck" / "mdace_test.jsonl")))
        if name == "mimiciv":
            valid = h2_test(natural[natural["valid"]], n_boot, seed)
            values.update({**interval("HTwoValidGain", {"est": valid.gain.est, "lo": valid.gain.lo, "hi": valid.gain.hi}),
                           **interval("HTwoValidSpecLoss", {"est": valid.specificity.est, "lo": valid.specificity.lo,
                                                            "hi": valid.specificity.hi}, -1)})
        if generations is not None:
            for path in sorted(generations.glob(f"{name}_{part}_*.jsonl")):
                rows = read_rows(path)
                bad = sum(row["status"] != "ok" for row in rows)
                values[f"{short}Bad{SHORT[rows[0]['model']]}"] = str(bad)
    values["SubgroupComparisons"] = str(comparisons)
    added = results / "post_hoc.json"
    if added.exists():
        from study.paper_post_hoc import post_hoc_parts  # avoids a circular import
        numbers, texts["post_hoc"] = post_hoc_parts(json.loads(added.read_text()))
        values.update(numbers)
    from study.paper_plan2 import circularity_parts, plan2_parts  # avoids a circular import
    numbers, added_tables = plan2_parts(CONFIG.data_dir, n_boot, seed, out)
    values.update(numbers)
    texts.update(added_tables)
    numbers, texts["circularity"] = circularity_parts(n_boot, seed)
    values.update(numbers)
    pd.Series(values, name="value").str.replace("$-$", "-").to_csv(
        results / "paper_numbers.csv", index_label="name")
    (out / "macros.tex").write_text("% Generated by study/build_paper.py. Do not edit.\n" + macros(values))
    (out / "prompts.tex").write_text(_prompts())
    for name, text in texts.items():
        (out / f"table_{name}.tex").write_text(text)
    shutil.copy(results / "figure1.pdf", out / "figure1.pdf")
    logger.info("Wrote %d numbers and %d tables", len(values), len(texts))


def main() -> None:
    """Build the manuscript inputs from pilot or test results."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", choices=["dev", "test"], default="test")
    parser.add_argument("--n-boot", type=int, default=10_000)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    data = CONFIG.data_dir
    build_paper(data / "tables", data / "results" / args.part, args.part, Path("manuscript_v3"),
                args.n_boot, CONFIG.seed, data / "generations")


if __name__ == "__main__":
    main()
