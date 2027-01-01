"""Turn the supporting experiments of analysis plan 2 into numbers, tables, and a chart.

Experiments whose runs are not finished yield red \\pending{} macros, so the manuscript
shows what is missing instead of a stale or made-up number.
"""
import json
from pathlib import Path
from typing import Any, Mapping, Optional, Sequence

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
from matplotlib import pyplot as plt  # noqa: E402

from study.analyze import _bootstrap, rate, sensitivity_difference  # noqa: E402
from study.build_paper import interval, latex_table, percent  # noqa: E402
from study.config import StudyConfig  # noqa: E402
from study.paper import tex_number  # noqa: E402
from study.crossed import PREFIX, by_judge  # noqa: E402
from study.run import judge_for  # noqa: E402
from study.final import by_code, h1_block, natural_errors, semantic_plants  # noqa: E402
from study.paper_coders import CLASSES, REASONS, coder_parts  # noqa: E402
from study.coder_review import RULES as CODER_RULES, display, label_gap  # noqa: E402
from study.circularity import CLASSES as ALL_CLASSES  # noqa: E402
from study.second_review import ANSWERS as ANSWER_TEXT, REASONS as REASON_TEXT  # noqa: E402
from study.review import dotted  # noqa: E402
from study.plant import STRUCTURAL  # noqa: E402
from study.post_hoc import STATUS  # noqa: E402
from study.trials import read_rows  # noqa: E402
from study.verify.llm import MIN_QUOTE_MATCH  # noqa: E402

JUDGES = {"gemma3:27b": "Gemma", "gpt-oss:20b": "Gpt"}
JUDGE_NAMES = {"gemma3:27b": "Gemma 3", "gpt-oss:20b": "gpt-oss"}
JOIN = ["chart_id", "kind", "group", "code"]
TRIAL = ["chart_id", "kind", "group", "target"]
IDS = {"chart_id": str, "patient_id": str}
RULES = (("V3", "Rules", "Rules, as tested"), ("V3c", "RulesFixed", "Rules, corrected"),
         ("V4", "Llm", "Language model, as tested"), ("V4c", "LlmFixed", "Language model, corrected"))
SHADES = ("#0072B2", "#E69F00", "#D55E00")
CONFIG_DATA = StudyConfig().data_dir


def verdict_rows(path: Path, verifiers: Sequence[str]) -> pd.DataFrame:
    """Return one row per scored code from a saved verdict file, scored as `tabulate` does."""
    rows = []
    for row in read_rows(path):
        if row["verifier"] not in verifiers:
            continue
        for code, verdict, layer, score in row["decisions"]:
            if row["kind"] == "planted" and code != row["target"]:
                continue
            if layer == "quote" and score is not None and score >= MIN_QUOTE_MATCH:
                verdict = "accept"
            rows.append({"verifier": row["verifier"], "chart_id": row["chart_id"], "kind": row["kind"],
                         "group": row["group"], "code": code, "verdict": verdict})
    return pd.DataFrame(rows, columns=["verifier", *JOIN, "verdict"])


def finished(path: Path, verifier: str, expected: int) -> bool:
    """Return whether a run has judged every code list it must."""
    keys = {tuple(row[k] for k in TRIAL) for row in read_rows(path) if row["verifier"] == verifier}
    return len(keys) >= expected


def _with_facts(rows: pd.DataFrame, codes: pd.DataFrame) -> pd.DataFrame:
    """Add patient, correctness, and validity from the saved table, keeping codes in both."""
    return rows[["verdict", *JOIN]].merge(
        codes[JOIN + ["patient_id", "correct", "valid"]], on=JOIN, how="inner")


def _missing(codes: pd.DataFrame, judge: str) -> int:
    """Return how many code lists plan 1 gave to the other model, which `judge` now judges."""
    frame = _semantic(codes)
    return _trials(frame[[judge_for(str(group)) != judge for group in frame["group"]]])


def _trials(frame: pd.DataFrame) -> int:
    """Return how many code lists a frame holds: one per inserted code, model reply, or record."""
    planted = int((frame["kind"] == "planted").sum())
    natural = len(frame[frame["kind"] == "natural"].drop_duplicates(["chart_id", "group"]))
    reference = frame.loc[frame["kind"] == "reference", "chart_id"].nunique()
    return planted + natural + int(reference)


def _status(codes: pd.DataFrame) -> pd.Series:
    """Flag inserted historical codes for personal history or past procedures."""
    planted = codes["kind"] == "planted"
    return planted & codes["group"].eq("historical") & codes["code"].str[:3].isin(STATUS)


def _semantic(codes: pd.DataFrame) -> pd.DataFrame:
    """Return the codes whose lists a model judged: semantic inserts, proposals, and references."""
    return codes[(codes["kind"] != "planted") | ~codes["group"].isin(STRUCTURAL)]


def crossed_table(codes: pd.DataFrame, judged: pd.DataFrame, n_boot: int, seed: int) -> pd.DataFrame:
    """Return what each model rejected, by where the codes came from (plan 2, experiment A).

    `judged` is `by_judge` output: every model's verdict on every list, with a `judge` column.
    "Other" is natural errors of the other generator; "own" is the model's own codes.
    """
    rows = []
    for judge in JUDGES:
        part = _with_facts(judged[judged["judge"] == judge], codes)
        part = part.assign(rejected=part["verdict"] == "reject")
        planted, natural = semantic_plants(part), natural_errors(part)
        groups = {"inserted": planted, "other": natural[natural["group"] != judge],
                  "own": natural[natural["group"] == judge], "reference": part[part["kind"] == "reference"]}
        row: dict[str, Any] = {"judge": judge}
        for name, frame in groups.items():
            if len(frame):
                found = rate(frame, n_boot, seed)
                row.update({name: found.est, f"{name}_lo": found.lo, f"{name}_hi": found.hi,
                            f"{name}_n": len(frame)})
        for name in ("other", "own"):
            if len(groups[name]) and len(planted):
                found = sensitivity_difference(planted, groups[name], n_boot, seed)
                row.update({f"gap_{name}": found.est, f"gap_{name}_lo": found.lo,
                            f"gap_{name}_hi": found.hi})
        rows.append(row)
    return pd.DataFrame(rows)


def _crossed_parts(table: pd.DataFrame) -> tuple[dict[str, str], str]:
    values: dict[str, str] = {}
    for row in table.to_dict("records"):
        word = JUDGES[row["judge"]]
        for name in ("inserted", "other", "own", "reference"):
            if name in row and pd.notna(row[name]):
                values[f"Cross{word}{name.capitalize()}"] = percent(row[name])
                values[f"Cross{word}{name.capitalize()}N"] = str(int(row[f"{name}_n"]))
        for name in ("other", "own"):
            if f"gap_{name}" in row and pd.notna(row[f"gap_{name}"]):
                values.update(interval(f"Cross{word}Gap{name.capitalize()}", {
                    "est": row[f"gap_{name}"], "lo": row[f"gap_{name}_lo"],
                    "hi": row[f"gap_{name}_hi"]}))
    return values, _crossed_text(table)


def _crossed_text(table: pd.DataFrame) -> str:
    def cells(row: Any, name: str) -> str:
        return (percent(row[name], row[f"{name}_lo"], row[f"{name}_hi"]).replace("--", " to ")
                if name in row and pd.notna(row[name]) else "---")

    rows = []
    for row in table.to_dict("records"):
        for name, label in (("inserted", "Inserted errors"), ("other", "Natural errors of the other model"),
                            ("own", "Natural errors of its own"), ("reference", "Human-assigned codes")):
            rows.append([JUDGE_NAMES[row["judge"]], label, str(int(row.get(f"{name}_n", 0))),
                         cells(row, name), "---"])
        for name, label in (("other", "Inserted minus the other model's natural errors"),
                            ("own", "Inserted minus its own natural errors")):
            rows.append([JUDGE_NAMES[row["judge"]], f"\\quad {label}", "", "---",
                         percent(row[f"gap_{name}"], row[f"gap_{name}_lo"], row[f"gap_{name}_hi"]).replace(
                             "--", " to ") if f"gap_{name}" in row and pd.notna(row[f"gap_{name}"]) else "---"])
    return latex_table(["Judge", "Codes", "n", "Rejected, \\% (95\\% CI)", "Difference, points (95\\% CI)"],
                       rows, 2)


def _keep(codes: pd.DataFrame) -> pd.DataFrame:
    """Return the codes the corrected run judges: no structural or personal-history inserts."""
    semantic = _semantic(codes)
    return semantic[~_status(semantic)]


def corrected_table(codes: pd.DataFrame, rows: pd.DataFrame) -> pd.DataFrame:
    """Return the corrected trial set with the original and the corrected verdicts."""
    wide = rows.pivot(index=JOIN, columns="verifier", values="verdict").reset_index()
    for name in ("V3c", "V4c"):
        wide[name] = wide[name] == "reject"
    return _keep(codes).merge(wide, on=JOIN, how="inner")


def _corrected_parts(table: pd.DataFrame, n_boot: int, seed: int, dropped: int) -> tuple[dict[str, str], str]:
    values = {"CorrDroppedN": str(dropped)}
    blocks = {}
    for verifier, word, label in RULES:
        blocks[verifier] = block = h1_block(table, verifier, n_boot, seed)
        values.update({f"Corr{word}Planted": percent(block["planted"]),
                       f"Corr{word}Natural": percent(block["natural"]),
                       f"Corr{word}FalseReject": percent(block["false_reject"]),
                       f"Corr{word}Tip": "none" if block["tipping_point"] is None else f"{100 * block['tipping_point']:.0f}",
                       **interval(f"Corr{word}Gap", block)})

    def cells(verifier: str) -> list[str]:
        block = blocks[verifier]
        tip = block["tipping_point"]
        return [percent(block["planted"]), percent(block["natural"]), percent(block["gap"]),
                f"{percent(block['lo'])} to {percent(block['hi'])}", percent(block["false_reject"]),
                "none" if tip is None else percent(tip)]

    text = latex_table(["Verifier", "Inserted", "Natural", "Difference", "95\\% CI",
                        "Correct rejected", "Tipping point"],
                       [[label, *cells(v)] for v, _, label in RULES], 1)
    return values, text


def corrected_changes(table: pd.DataFrame, n_boot: int, seed: int) -> dict[str, str]:
    """Return how many verdicts each correction changed and the paired change in the difference.

    The change is (corrected minus original) on inserted errors minus the same on natural errors,
    with a 95% CI from resampling patients, so both verifiers are compared on the same lists.
    """
    values: dict[str, str] = {"CorrVerdicts": tex_number(len(table))}
    for fixed, original, word in (("V3c", "V3", "Rules"), ("V4c", "V4", "Llm")):
        changed = int((table[fixed] != table[original]).sum())
        values[f"Corr{word}Changed"] = str(changed)
        values[f"Corr{word}ChangedPct"] = percent(changed / len(table))
        parts = []
        for frame in (semantic_plants(table), natural_errors(table)):
            parts.append(frame.assign(rejected=(frame[fixed].astype(int) - frame[original].astype(int)).astype(float)))
        found = _bootstrap(parts, [1, -1], n_boot, seed)
        values[f"Corr{word}Change"] = percent(found.est)
        values[f"Corr{word}ChangeLo"] = percent(found.lo)
        values[f"Corr{word}ChangeHi"] = percent(found.hi)
    return values


def seeds_parts(seeds: pd.DataFrame, natural: float) -> tuple[dict[str, str], str]:
    """Return the ten-seed experiment's numbers and table (plan 2, experiment B)."""
    gap, inserted = seeds["gap"], seeds["inserted"]
    values = {"SeedsN": str(len(seeds)), "SeedsNatural": percent(natural),
              "SeedsMeanGap": percent(gap.mean()), "SeedsMinGap": percent(gap.min()),
              "SeedsMaxGap": percent(gap.max()), "SeedsSdGap": percent(gap.std(ddof=1)),
              "SeedsMeanInserted": percent(inserted.mean()), "SeedsMinInserted": percent(inserted.min()),
              "SeedsMaxInserted": percent(inserted.max())}
    for group, cls, _ in CLASSES:
        values[f"SeedsMean{cls}"] = percent(seeds[group].mean())
    rows = [[str(r["seed"]), *(percent(r[g]) for g, _, _ in CLASSES), percent(r["inserted"]),
             percent(r["gap"])] for r in seeds.to_dict("records")]
    labels = [label for _, _, label in CLASSES]
    return values, latex_table(["Seed", *labels, "Inserted", "Difference"], rows)


def gap_at_review(h1: Mapping[str, Any], judged: Mapping[str, float]) -> dict[str, float]:
    """Return the H1 difference at the share of natural errors the coders judged correct.

    The acceptable codes are assumed to be rejected as often as correct codes. The difference
    shrinks as the share grows, so the interval of the share gives the interval of the difference.
    """
    return {key: float(label_gap(judged[key], h1["false_reject"], h1["planted"], h1["natural"]))
            for key in ("lo", "est", "hi")}


RULE_WORDS = {"unclear": "Unclear", "error": "Error", "correct": "Correct"}
RULE_LABELS = {"unclear": "Unclear (the rule used)", "error": "Not documented",
               "correct": "Correct", "three": "Settled by a third coder"}


def rule_parts(
    review: Mapping[str, Any], h1: Mapping[str, Any], settled: Optional[Mapping[str, Any]] = None
) -> tuple[dict[str, str], str]:
    """Return how the review's estimates depend on what a code the coders answered differently counts as."""
    shares = {"unclear": review["views"]["combined"]["natural_shares"],
              **{rule: found["natural_shares"] for rule, found in review["rules"].items()}}
    joints = {"unclear": review["views"]["combined"]["joint"],
              **{rule: found["joint"] for rule, found in review["rules"].items()}}
    values: dict[str, str] = {}
    rows = []
    for rule in CODER_RULES:
        correct = shares[rule]["correct"]
        word = RULE_WORDS[rule]
        values.update({f"CoderRule{word}CorrectShare": percent(correct["est"]),
                       f"CoderRule{word}CorrectShareLo": percent(correct["lo"]),
                       f"CoderRule{word}CorrectShareHi": percent(correct["hi"])})
        values.update(interval(f"CoderRule{word}Gap", joints[rule]))
        values.update(interval(f"CoderRule{word}Range", gap_at_review(h1, correct)))
        rows.append([RULE_LABELS[rule], percent(correct["est"]),
                     f"{percent(correct['lo'])} to {percent(correct['hi'])}",
                     values[f"CoderRule{word}Gap"],
                     f"{values[f'CoderRule{word}GapLo']} to {values[f'CoderRule{word}GapHi']}"])
    if settled is not None:
        correct = settled["three"]["natural_shares"]["correct"]
        values.update(interval("CoderRuleThreeGap", settled["three"]["joint"]))
        values.update(interval("CoderRuleThreeRange", gap_at_review(h1, correct)))
        rows.append([RULE_LABELS["three"], percent(correct["est"]),
                     f"{percent(correct['lo'])} to {percent(correct['hi'])}",
                     values["CoderRuleThreeGap"],
                     f"{values['CoderRuleThreeGapLo']} to {values['CoderRuleThreeGapHi']}"])
    return values, latex_table(
        ["A differing code counts as", "Acceptable, \\%", "95\\% CI", "Difference, points", "95\\% CI"],
        rows, 1)


def draw_labels_chart(
    h1: Mapping[str, Any], fragile: float, coders: Mapping[str, Any], path: Path,
    settled: Optional[Mapping[str, Any]] = None,
) -> None:
    """Draw the H1 difference for every mix of label assumptions, with the review's estimates (plan 2, D).

    Without a third coder, the band is the two-coder combined share judged acceptable. With one,
    the band is the three-coder share (two of three), the two-coder share is a dashed line, and
    the ticks are the shares each of the three coders judged acceptable alone.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    shares = np.linspace(0, 0.5, 251)
    fig, axis = plt.subplots(figsize=(5.6, 3.8))
    curves = ((0.0, "Acceptable codes never rejected"),
              (h1["false_reject"], "Rejected as often as correct codes"),
              (0.3, "Rejected in 30\\% of cases"))
    for (rejected, label), color in zip(curves, SHADES):
        gaps = label_gap(shares, rejected, h1["planted"], h1["natural"])
        axis.plot(100 * shares, 100 * gaps, color=color, label=label.replace("\\%", "%"))
    axis.axhline(0, color="0.5", linewidth=0.8)
    axis.axvline(100 * h1["tipping_point"], color="0.3", linestyle="--", linewidth=0.8,
                 label="Difference would disappear")
    axis.axvline(100 * fragile, color="0.3", linestyle=":", linewidth=1.0,
                 label="95\\% CI would first include 0".replace("\\%", "%"))
    two = coders["views"]["combined"]["natural_shares"]["correct"]
    band = settled["three"]["natural_shares"]["correct"] if settled else two
    axis.axvspan(100 * band["lo"], 100 * band["hi"], color="#009E73", alpha=0.18,
                 label="Share judged acceptable by three coders (95\\% CI)".replace("\\%", "%")
                 if settled else "Share judged acceptable by both coders (95\\% CI)")
    axis.axvline(100 * band["est"], color="#009E73", linewidth=1.6)
    if settled:
        axis.axvline(100 * two["est"], color="#009E73", linestyle="--", linewidth=1.0,
                     label="Two coders combined")
        alone = [view["natural_shares"]["correct"]["est"] for view in (
            coders["views"]["C1"], coders["views"]["C2"], settled["third"])]
    else:
        alone = [coders["views"][name]["natural_shares"]["correct"]["est"] for name in ("C1", "C2")]
    # Each coder's own estimate is a tick under the axis, not a point on the zero line.
    for share in alone:
        axis.plot(100 * share, -0.035, "|", color="#009E73", markersize=9, markeredgewidth=1.6,
                  clip_on=False, transform=axis.get_xaxis_transform())
    axis.set_xlabel("Natural errors that were acceptable codes (%)")
    axis.set_ylabel("Inserted minus natural errors rejected (points)")
    axis.set_xlim(0, 50)
    axis.set_ylim(-20, 16)
    axis.spines[["top", "right"]].set_visible(False)
    axis.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2, fontsize=8, frameon=False)
    for kind in ("pdf", "png"):
        fig.savefig(path.with_suffix(f".{kind}"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def _three_parts(found: Mapping[str, Any], h1: Mapping[str, Any],
                 review: Mapping[str, Any]) -> tuple[dict[str, str], str]:
    """Return the numbers and the table of the review with a third coder (amendment 3 and its note)."""
    correct = found["three"]["natural_shares"]["correct"]
    values: dict[str, str] = {
        "CoderThreeDisputed": str(found["disputed"]), "CoderThreeThreeWay": str(found["three_way"]),
        "CoderThreeSettled": str(found["disputed"] - found["three_way"]),
        "CoderThreeUnclearTotal": str(found["unclear_total"]),
        "CoderThreeShareHalfWidth": percent((correct["hi"] - correct["lo"]) / 2)}
    values.update(zip(("CoderThreeHumanCorrectLo", "CoderThreeHumanCorrectHi"), map(
        percent, wilson(found["three"]["counts"]["human"]["correct"], found["three"]["counts"]["human"]["total"]))))
    views = {"third": found["third"], "three": found["three"]}
    for name, word in (("third", "Third"), ("three", "Three")):
        view = views[name]
        natural, shares = view["counts"]["natural"]["total"], view["natural_shares"]
        values.update({f"Coder{word}Nat{label}": str(natural[key]) for key, label in (
            ("error", "Error"), ("correct", "Correct"), ("unclear", "Unclear"))})
        for key, label in (("error", "Error"), ("correct", "Correct"), ("unclear", "Unclear")):
            values.update({f"Coder{word}Nat{label}Share": percent(shares[key]["est"]),
                           f"Coder{word}Nat{label}ShareLo": percent(shares[key]["lo"]),
                           f"Coder{word}Nat{label}ShareHi": percent(shares[key]["hi"])})
        values.update({f"Coder{word}NatReason{rword}": str(view["counts"]["natural"]["wrong_reasons"].get(reason, 0))
                       for reason, rword, _ in REASONS})
        inserted = view["counts"]["inserted"]["total"]
        values.update({f"Coder{word}InsError": str(inserted["error"]),
                       f"Coder{word}InsCorrect": str(inserted["correct"]),
                       f"Coder{word}InsUnclear": str(inserted["unclear"]),
                       **{f"Coder{word}Human{label}": str(view["counts"]["human"][key]) for key, label in (
                           ("error", "Error"), ("correct", "Correct"), ("unclear", "Unclear"))},
                       **interval(f"Coder{word}Gap", view["joint"]),
                       **interval(f"Coder{word}Range", gap_at_review(h1, shares["correct"]))})
    for name, word in (("one", "One"), ("two", "Two")):
        for kind, label in (("four", "Four"), ("error", "Error")):
            got = found["agreement"][name][kind]
            values.update({f"Coder{word}Three{label}Agree": percent(got["percent"]),
                           f"Coder{word}Three{label}AgreeLo": percent(got["percent_lo"]),
                           f"Coder{word}Three{label}AgreeHi": percent(got["percent_hi"]),
                           f"Coder{word}Three{label}Kappa": f"{got['kappa']:.2f}",
                           f"Coder{word}Three{label}KappaLo": f"{got['kappa_lo']:.2f}",
                           f"Coder{word}Three{label}KappaHi": f"{got['kappa_hi']:.2f}"})
    both, third, three = review["views"]["combined"], views["third"], views["three"]
    columns = (both, third, three)
    rows: list[list[str]] = []

    def line(label: str, pick: Any) -> None:
        rows.append([label, *(pick(view) for view in columns)])

    line("\\emph{Natural errors (n=" + str(both["counts"]["natural"]["total"]["total"]) + ")}",
         lambda view: "")
    for key, label in (("error", "Confirmed as errors"), ("correct", "Judged acceptable"),
                       ("unclear", "Unclear")):
        line(f"{label}, n", lambda view, key=key: str(view["counts"]["natural"]["total"][key]))
    for key, label in (("error", "Confirmed as errors"), ("correct", "Judged acceptable"),
                       ("unclear", "Unclear")):
        line(f"{label}, \\%", lambda view, key=key: percent(view["natural_shares"][key]["est"]))
        line("\\quad 95\\% CI", lambda view, key=key: f"{percent(view['natural_shares'][key]['lo'])} to "
             f"{percent(view['natural_shares'][key]['hi'])}")
    line("\\emph{Inserted errors confirmed as errors, n}",
         lambda view: str(view["counts"]["inserted"]["total"]["error"]))
    line("\\emph{Human-assigned codes judged correct, n}",
         lambda view: str(view["counts"]["human"]["correct"]))
    rows.append(["\\emph{Reasons given for wrong on natural errors}", "", "", ""])
    for reason, _, label in REASONS:
        line(f"\\quad {label}", lambda view, reason=reason: str(
            view["counts"]["natural"]["wrong_reasons"].get(reason, 0)))
    return values, latex_table(["", "Two coders", "Coder 3", "Three coders"], rows)


def wilson(found: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    """Return the Wilson 95% interval for a proportion."""
    p, z2 = found / n, z * z
    center = (p + z2 / (2 * n)) / (1 + z2 / n)
    half = z * np.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / (1 + z2 / n)
    return center - half, center + half


def strata_table(found: Mapping[str, Any]) -> str:
    """Return the natural-error strata behind the weighted shares: population, sample, and answers."""
    names = {"gemma3:27b": "Gemma 3", "gpt-oss:20b": "gpt-oss"}
    rows = [[names[str(r["generator"])], "Rejected" if r["rejected"] else "Accepted",
             tex_number(int(r["population"])), str(int(r["drawn"])), str(int(r["reviewed"])),
             str(int(r["error"])), str(int(r["correct"])), str(int(r["unclear"]))] for r in found["strata"]]
    return latex_table(["Generator", "Verdict of the rules", "All valid natural errors",
                        "Drawn", "Reviewed", "Confirmed as errors", "Judged acceptable", "Unclear"], rows, 2)


def human_table(found: Mapping[str, Any]) -> str:
    """Return the human-assigned codes with every coder's answer and reason."""
    shown = {**display(ANSWER_TEXT), **display(REASON_TEXT)}
    labels = {reason: label for reason, _, label in REASONS}
    rows = []
    for item in found["human_codes"]:
        cells = []
        for answer, reason in item["answers"]:
            text = shown[answer] + (f" ({labels[reason]})" if reason in labels else "")
            cells.append(text)
        rows.append([dotted(item["code"]), item["title"], *cells])
    return latex_table(["Code", "Official title", "Coder 1", "Coder 2", "Coder 3"], rows, 2)


CIRCULAR_WORDS = {"V2": "Basic", "V3": "Rules", "V3c": "RulesFixed", "V4:gemma3:27b": "Gemma",
                  "V4:gpt-oss:20b": "Gpt", "V4c": "LlmFixed"}


def circularity_parts(n_boot: int, seed: int) -> tuple[dict[str, str], str]:
    """Return the numbers and the table that separate circular from independent inserted classes.

    Post hoc. Needs the crossed and corrected runs, so it is skipped while they are unfinished.
    The table has two panels: rejection rates by class, and three differences with 95% CIs.
    """
    from study.circularity import NAMES, VERDICTS, class_table, listed, load

    try:
        table = class_table(load(), n_boot, seed)
    except FileNotFoundError:
        return {}, ""
    table.to_csv(CONFIG_DATA / "results" / "plan2" / "paper_circularity.csv", index=False)
    values: dict[str, str] = {"CircVerifiersN": str(len(table))}
    rates, gaps = [], []
    for r in table.to_dict("records"):
        word = CIRCULAR_WORDS[r["verifier"]]
        label = VERDICTS.get(r["verifier"], r["verifier"])
        values.update({f"Circ{word}Natural": percent(r["natural"]),
                       **{f"Circ{word}{group.capitalize()}": percent(r[group]) for group in ALL_CLASSES}})
        for kind in ("circular", "independent", "contrast"):
            values.update(interval(f"Circ{word}{kind.capitalize()}", {
                "est": r[f"{kind}_gap"], "lo": r[f"{kind}_lo"], "hi": r[f"{kind}_hi"]}))
        rates.append([label, *(percent(r[group]) for group in ALL_CLASSES), percent(r["natural"])])
        gaps.append([label, *(percent(r[f"{k}_gap"], r[f"{k}_lo"], r[f"{k}_hi"]).replace("--", " to ")
                              for k in ("circular", "independent", "contrast"))])
    # Ranges over the six verifiers, so the text quotes no typed number.
    for kind in ("circular", "independent", "contrast"):
        column = table[f"{kind}_gap"]
        low, high = column.idxmin(), column.idxmax()
        values.update({f"Circ{kind.capitalize()}Min": percent(column.min()),
                       f"Circ{kind.capitalize()}Max": percent(column.max()),
                       f"Circ{kind.capitalize()}MinName": VERDICTS[table.loc[low, "verifier"]],
                       f"Circ{kind.capitalize()}MaxName": VERDICTS[table.loc[high, "verifier"]]})
        for side in ("lo", "hi"):
            values[f"Circ{kind.capitalize()}CI{side.capitalize()}AboveZero"] = (
                "above" if (table[f"{kind}_{side}"] > 0).all() else "not above")
        values[f"Circ{kind.capitalize()}NegativeN"] = str(int((table[f"{kind}_hi"] < 0).sum()))
        values[f"Circ{kind.capitalize()}PositiveN"] = str(int((table[f"{kind}_lo"] > 0).sum()))
        values[f"Circ{kind.capitalize()}IncludesZeroN"] = str(
            int(((table[f"{kind}_lo"] <= 0) & (table[f"{kind}_hi"] >= 0)).sum()))
        names_of = lambda mask: listed(list(table.loc[mask, "verifier"]))  # noqa: E731
        values[f"Circ{kind.capitalize()}PositiveNames"] = names_of(table[f"{kind}_lo"] > 0)
        values[f"Circ{kind.capitalize()}NegativeNames"] = names_of(table[f"{kind}_hi"] < 0)
        values[f"Circ{kind.capitalize()}ZeroNames"] = names_of(
            (table[f"{kind}_lo"] <= 0) & (table[f"{kind}_hi"] >= 0))
    panel_a = latex_table(["Verifier", *(NAMES[g] for g in ALL_CLASSES), "Natural errors"], rates, 1)
    panel_b = latex_table(["Verifier", "Circular $-$ natural", "Independent $-$ natural",
                           "Independent $-$ circular"], gaps, 1)
    text = "\\textit{Panel A: share rejected, \\%}\n\n" + panel_a
    text += ("\\textit{Panel B: differences in percentage points (95\\% CI); "
             "for example, Independent $-$ natural is the independent class minus natural errors}\n\n"
             + panel_b)
    return values, text


def _pending(names: Sequence[str], note: str) -> dict[str, str]:
    return {name: f"\\pending{{{note}}}" for name in names}


def plan2_parts(
    data: Path, n_boot: int, seed: int, out: Optional[Path] = None
) -> tuple[dict[str, str], dict[str, str]]:
    """Return every number and table of plan 2 that is ready.

    Args:
        data: The study's data folder, holding results, decisions, and tables.
        out: Where to write the chart; None writes nothing.
    """
    plan2 = data / "results" / "plan2"
    values: dict[str, str] = {}
    texts: dict[str, str] = {}
    h1 = json.loads((data / "results" / "test" / "results.json").read_text())["h1"]
    fragile = json.loads((data / "results" / "test" / "post_hoc.json").read_text())["fragile"]["interval"]
    agreement, coders = plan2 / "agreement.json", plan2 / "coders.json"
    recall = plan2 / "recall.json"
    if recall.exists():
        found = json.loads(recall.read_text())
        values.update({"CoderRecallCodes": str(found["codes"]), "CoderRecallFound": str(found["found"]),
                       "CoderRecallMarked": str(found["marked"])})
    three = plan2 / "three.json"
    settled = json.loads(three.read_text()) if three.exists() else None
    if agreement.exists() and coders.exists():
        review = json.loads(coders.read_text())
        numbers, texts["coders"] = coder_parts(json.loads(agreement.read_text()), review)
        judged = review["views"]["combined"]["natural_shares"]["correct"]
        numbers.update(interval("CoderGapAtReview", review["views"]["combined"]["joint"]))
        numbers.update(interval("CoderGapRange", gap_at_review(h1, judged)))
        values.update(numbers)
        if "rules" in review:
            numbers, texts["rules"] = rule_parts(review, h1, settled)
            values.update(numbers)
        if settled is not None:
            numbers, texts["three"] = _three_parts(settled, h1, review)
            values.update(numbers)
            texts["strata"] = strata_table(settled)
            texts["human"] = human_table(settled)
        if out is not None:
            draw_labels_chart(h1, fragile, review, out / "figure2", settled)
    codes = by_code(pd.read_csv(data / "tables" / "mdace_test_decisions.csv", dtype=IDS))
    decisions = data / "decisions"
    seeds = plan2 / "seeds.csv"
    if seeds.exists():
        numbers, texts["seeds"] = seeds_parts(pd.read_csv(seeds), h1["natural"])
        values.update(numbers)
    else:
        values.update(_pending(["SeedsN", "SeedsMeanGap", "SeedsMinGap", "SeedsMaxGap", "SeedsSdGap",
                                "SeedsMeanInserted", "SeedsMinInserted", "SeedsMaxInserted",
                                "SeedsNatural"], "ten seeds not yet run"))
    crossed = decisions / "mdace_test_crossed.jsonl"
    if crossed.exists() and all(finished(crossed, f"{PREFIX}{j}", _missing(codes, j)) for j in JUDGES):
        old = pd.read_csv(data / "tables" / "mdace_test_decisions.csv", dtype=IDS)
        judged = by_judge(old[old["verifier"] == "V4"],
                          verdict_rows(crossed, [f"{PREFIX}{j}" for j in JUDGES]))
        table = crossed_table(codes, judged, n_boot, seed)
        table.to_csv(plan2 / "paper_crossed.csv", index=False)
        numbers, texts["crossed"] = _crossed_parts(table)
        values.update(numbers)
    else:
        values.update(_pending([f"Cross{JUDGES[j]}{n}" for j in JUDGES for n in (
            "Inserted", "Other", "Own", "Reference", "GapOther", "GapOtherLo", "GapOtherHi",
            "GapOwn", "GapOwnLo", "GapOwnHi")], "crossed run not finished"))
        texts["crossed"] = "\\pending{Crossed run not finished.}\n"
    corrected = decisions / "mdace_test_corrected.jsonl"
    keep = _keep(codes)
    if corrected.exists() and all(finished(corrected, v, _trials(keep)) for v in ("V3c", "V4c")):
        table = corrected_table(codes, verdict_rows(corrected, ["V3c", "V4c"]))
        dropped = int(_status(codes).sum())
        blocks = pd.DataFrame([h1_block(table, v, n_boot, seed) for v, _, _ in RULES])
        blocks.to_csv(plan2 / "paper_corrected.csv", index=False)
        numbers, texts["corrected"] = _corrected_parts(table, n_boot, seed, dropped)
        values.update(numbers)
        values.update(corrected_changes(table, n_boot, seed))
    else:
        values.update(_pending([f"Corr{w}{n}" for _, w, _ in RULES for n in (
            "Planted", "Natural", "FalseReject", "Tip", "Gap", "GapLo", "GapHi")] + ["CorrDroppedN"],
            "corrected run not finished"))
        texts["corrected"] = "\\pending{Corrected run not finished.}\n"
    return values, texts


__all__ = ["crossed_table", "label_gap", "plan2_parts", "seeds_parts", "verdict_rows"]
