"""Two outside coders judge the same codes (amendment 1 to analysis plan 2).

Their first answers are saved unchanged. Only the codes they answered differently go to a
discussion, and the settled answers feed the descriptive analyses. No verifier's performance
is computed from these codes.
"""
import csv
import hashlib
import math
import shutil
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping, Optional, Sequence

import numpy as np
import pandas as pd

from study.analyze import _mean_rate, _tables
from study.confirm import Share, _groups, _weights, share_judged
from study.confirm_sample import Draw
from study.final import by_group, natural_errors, semantic_plants
from study.review import dotted
from study.second_review import ANSWERS, REASONS

CODERS = ("JD", "NS")
RULES = ("unclear", "error", "correct")
FOUR = tuple(ANSWERS.values())
TWO = ("error", "not")
ERRORS = frozenset({"wrong", "not_documented"})
DIFFER = "differ"
CELLS = 7
Answer = tuple[str, Optional[str]]
Judgment = Mapping[tuple[str, str], Answer]
Judgments = Mapping[str, Judgment]


def display(options: Mapping[str, str]) -> dict[str, str]:
    """Return the wording the coders see for each internal name."""
    return {value: key.replace(",", " -") for key, value in options.items()}


def internal(options: Mapping[str, str]) -> dict[str, str]:
    """Return the internal name for each wording the coders could choose."""
    return {shown: name for name, shown in display(options).items()}


def parse_answer(answer: Any, given: Any) -> tuple[Optional[str], Optional[str], bool]:
    """Return the internal answer, the internal reason, and whether the pair is complete."""
    reason = internal(REASONS).get(str(given or ""))
    name = internal(ANSWERS).get(str(answer or ""))
    complete = name is not None and (reason is not None) == (name == "wrong") and not (
        given and not reason)
    return name, reason, complete


def _number(value: Any) -> int:
    """Return a row's number, or -1 if the cell is not one."""
    try:
        return int(float(str(value)))
    except ValueError:
        return -1


def read_csv_answers(path: Path, draws: Sequence[Draw]) -> Judgment:
    """Return the answer and reason for each code in a coder's exported Review sheet.

    Raises:
        ValueError: If codes were moved or changed, or an answer is missing or incomplete.
    """
    rows = _rows(path)
    heads = [i for i, row in enumerate(rows) if row[4] == "Answer"]
    if len(heads) != 1:
        raise ValueError("No row of column headers with 'Answer' in column E")
    start = heads[0] + 1
    found: dict[tuple[str, str], Answer] = {}
    bad = []
    for i, draw in enumerate(draws):
        row = rows[start + i] if start + i < len(rows) else None
        if row is None or _number(row[0]) != i + 1 or row[2] != dotted(draw.code):
            raise ValueError("The codes or their order changed in the workbook")
        answer, reason, complete = parse_answer(row[4], row[5])
        if complete and answer is not None:
            found[(draw.chart_id, draw.code)] = (answer, reason)
        else:
            bad.append(i + 1)
    if bad:
        raise ValueError("Incomplete answers: No. " + ", ".join(map(str, bad)))
    return found


def _rows(path: Path) -> list[list[str]]:
    """Return the cells of a coder's exported sheet, each row padded to `CELLS` cells."""
    with open(path, newline="", encoding="utf-8-sig") as source:
        return [row + [""] * (CELLS - len(row)) for row in csv.reader(source)]


def save_first(sources: Mapping[str, Path], folder: Path) -> dict[str, str]:
    """Copy each coder's first answers into the review folder, unchanged, and seal the digests."""
    folder.mkdir(parents=True, exist_ok=True)
    digests = {}
    for coder in sorted(sources):
        target = folder / f"first_{coder}.csv"
        shutil.copyfile(sources[coder], target)
        digests[coder] = hashlib.sha256(target.read_bytes()).hexdigest()
    (folder / "first_answers.sha256").write_text(
        "".join(f"{digest}  first_{coder}.csv\n" for coder, digest in digests.items()),
        encoding="utf-8")
    return digests


def kappa(first: Sequence[str], second: Sequence[str], labels: Sequence[str]) -> float:
    """Return Cohen's kappa for two raters; 1.0 when both gave every code the same single label.

    Raises:
        ValueError: If the raters judged different numbers of codes, or an answer is unknown.
    """
    if len(first) != len(second):
        raise ValueError("The raters judged different numbers of codes")
    index = {label: i for i, label in enumerate(labels)}
    try:
        one = np.array([index[value] for value in first], dtype=int)
        two = np.array([index[value] for value in second], dtype=int)
    except KeyError as error:
        raise ValueError(f"Unknown answer {error}") from None
    if not len(one):
        return math.nan
    k = len(labels)
    table = np.bincount(one * k + two, minlength=k * k).reshape(k, k).astype(float)
    observed = np.trace(table) / len(one)
    expected = np.trace(np.outer(table.sum(axis=1), table.sum(axis=0))) / len(one) ** 2
    return 1.0 if expected == 1 else float((observed - expected) / (1 - expected))


@dataclass(frozen=True)
class Agreement:
    """Percent agreement and Cohen's kappa before discussion, each with a 95% interval."""

    n: int
    percent: float
    percent_lo: float
    percent_hi: float
    kappa: float
    kappa_lo: float
    kappa_hi: float
    dropped: int


def _label(answer: str, labels: Sequence[str]) -> str:
    """Return the answer as one of `labels`: itself, or error against not."""
    if tuple(labels) == TWO:
        return "error" if answer in ERRORS else "not"
    return answer


def _samples(patients: Sequence[str], n_boot: int, seed: int) -> list[np.ndarray]:
    """Return the code indices of each bootstrap sample of patients."""
    names = sorted(set(patients))
    row = {name: i for i, name in enumerate(names)}
    own = [np.flatnonzero([row[p] == i for p in patients]) for i in range(len(names))]
    rng = np.random.default_rng(seed)
    return [np.concatenate([own[i] for i in rng.integers(0, len(names), len(names))])
            for _ in range(n_boot)]


def _interval(values: Sequence[float]) -> tuple[float, float, int]:
    """Return the 2.5th and 97.5th percentiles of the finite values, and how many are not."""
    good = np.asarray(values, dtype=float)
    good = good[np.isfinite(good)]
    lo, hi = np.percentile(good, [2.5, 97.5]) if len(good) else (math.nan, math.nan)
    return float(lo), float(hi), len(values) - len(good)


def agreement(
    judgments: Judgments, draws: Sequence[Draw], patients: Sequence[str], n_boot: int, seed: int
) -> dict[str, Agreement]:
    """Return agreement over the four answers and over error against not, before discussion.

    Intervals come from `n_boot` bootstrap samples of patients.

    Raises:
        ValueError: If there are not two coders with one patient listed per code.
    """
    if set(judgments) != set(CODERS) or len(patients) != len(draws):
        raise ValueError("Two coders and one patient per code are needed")
    keys = [(d.chart_id, d.code) for d in draws]
    rated = [[judgments[coder][key][0] for key in keys] for coder in CODERS]
    samples = _samples(patients, n_boot, seed)
    result = {}
    for name, labels in (("four", FOUR), ("error", TWO)):
        one, two = (np.array([_label(a, labels) for a in coder]) for coder in rated)
        percents, kappas = [], []
        for sample in samples:
            percents.append(float(np.mean(one[sample] == two[sample])))
            kappas.append(kappa(one[sample].tolist(), two[sample].tolist(), labels))
        lo, hi, _ = _interval(percents)
        klo, khi, dropped = _interval(kappas)
        result[name] = Agreement(
            len(keys), float(np.mean(one == two)), lo, hi,
            kappa(one.tolist(), two.tolist(), labels), klo, khi, dropped)
    return result


def cross_table(
    judgments: Judgments, draws: Sequence[Draw], labels: Sequence[str]
) -> dict[str, dict[str, int]]:
    """Return how many codes got each pair of answers: the first coder's, then the second's."""
    one, two = (judgments[coder] for coder in CODERS)
    table = {first: {second: 0 for second in labels} for first in labels}
    for draw in draws:
        key = (draw.chart_id, draw.code)
        table[_label(one[key][0], labels)][_label(two[key][0], labels)] += 1
    return table


def disputes(judgments: Judgments, draws: Sequence[Draw]) -> list[Draw]:
    """Return the codes the two coders answered differently, in the reviewers' order."""
    one, two = (judgments[coder] for coder in CODERS)
    return [d for d in draws if one[(d.chart_id, d.code)][0] != two[(d.chart_id, d.code)][0]]


def settled(judgments: Judgments, resolved: Judgment) -> Judgment:
    """Return the settled answers: agreed first answers, and the resolution of each dispute.

    A code both coders called wrong for different reasons gets the reason `differ`.

    Raises:
        ValueError: If the coders judged different codes, or a dispute was not settled.
    """
    if set(judgments) != set(CODERS):
        raise ValueError("Two coders are needed")
    one, two = (judgments[coder] for coder in CODERS)
    if one.keys() != two.keys():
        raise ValueError("The coders judged different codes")
    final: dict[tuple[str, str], Answer] = {}
    for key, (answer, reason) in one.items():
        if answer != two[key][0]:
            if key not in resolved:
                raise ValueError("A disputed code was not settled")
            final[key] = resolved[key]
        else:
            final[key] = (answer, reason if reason == two[key][1] else DIFFER)
    return final


def combined(judgments: Judgments, rule: str = "unclear") -> Judgment:
    """Return one judgment from both coders with no discussion (amendment 2).

    An answer both gave stands. What a differing code counts as depends on `rule`: "unclear"
    (the rule of amendment 2), "error" (not documented, the reading least favorable to the
    natural-error labels), or "correct" (the reading most favorable to them). A code both
    called wrong for different reasons gets the reason `differ`.

    Raises:
        ValueError: If there are not two coders who judged the same codes, or `rule` is unknown.
    """
    if rule not in RULES:
        raise ValueError(f"Unknown rule: {rule}")
    if set(judgments) != set(CODERS):
        raise ValueError("Two coders are needed")
    one, two = (judgments[coder] for coder in CODERS)
    if one.keys() != two.keys():
        raise ValueError("The coders judged different codes")
    differing = {"unclear": ("unclear", None), "error": ("not_documented", None),
                 "correct": ("correct", None)}[rule]
    return {
        key: ((answer, reason if reason == two[key][1] else DIFFER) if answer == two[key][0]
              else differing)
        for key, (answer, reason) in one.items()}


def resolve_three(judgments: Judgments, third: Judgment) -> Judgment:
    """Return the answers with a third coder settling the disputes: two of three decide.

    A code the first two coders agreed on keeps that answer. A code they answered differently
    takes the third coder's answer when it matches either of theirs, and is unclear otherwise.

    Raises:
        ValueError: If there are not two coders who judged the same codes, or a dispute was not judged.
    """
    if set(judgments) != set(CODERS):
        raise ValueError("Two coders are needed")
    one, two = (judgments[coder] for coder in CODERS)
    if one.keys() != two.keys():
        raise ValueError("The coders judged different codes")
    final: dict[tuple[str, str], Answer] = {}
    for key, (answer, reason) in one.items():
        if answer == two[key][0]:
            final[key] = (answer, reason if reason == two[key][1] else DIFFER)
            continue
        if key not in third:
            raise ValueError("A disputed code was not judged by the third coder")
        final[key] = third[key] if third[key][0] in (answer, two[key][0]) else ("unclear", None)
    return final


def label_gap(share: Any, rejected: Any, planted: Any, natural: Any) -> Any:
    """Return inserted minus natural rejection on the genuine errors, as `tipping_point` models it.

    A `share` of the natural errors are acceptable codes that the verifier rejects at `rejected`;
    they dilute the observed rate `natural`, so the rate on genuine errors is higher. The
    difference shrinks as the share grows; it is undefined when every natural error is acceptable.
    """
    share = np.asarray(share, dtype=float)
    with np.errstate(invalid="ignore", divide="ignore"):
        gap = np.where(share >= 1, np.nan, planted - (natural - share * rejected) / (1 - share))
    return float(gap) if gap.ndim == 0 else gap


def _rate_draws(
    frame: pd.DataFrame, weights: list[np.ndarray], column: str, patients: pd.Index
) -> np.ndarray:
    """Return bootstrap draws of a frame's mean-over-groups rejection rate under given weights."""
    table = _tables(frame.assign(rejected=frame[column].astype(float)), patients)
    return np.concatenate([_mean_rate(w, table) for w in weights])


def joint_gap(
    codes: pd.DataFrame, draws: Sequence[Draw], final: Judgment, n_boot: int, seed: int
) -> Share:
    """Return the H1 difference at the share of natural errors judged acceptable, with a 95% interval.

    Each bootstrap sample resamples patients twice, once for the H1 rates (inserted, natural, and
    correct-code rejection by the rule-based verifier) and once for the review's share, and
    evaluates the difference at the sampled share with the sampled rates. Samples with an
    undefined value are dropped and counted.
    """
    answers = {key: value[0] for key, value in final.items()}
    right = codes[(codes["kind"] == "natural") & codes["correct"]]
    frames = (semantic_plants(codes), natural_errors(codes), right)
    patients = sorted(codes["patient_id"].unique())
    index = pd.Index(patients, name="patient_id")
    weights = _weights(len(patients), n_boot, seed)
    planted, natural, rejected = (_rate_draws(frame, weights, "V3", index) for frame in frames)
    groups = _groups(codes, draws, answers, "natural", frozenset({"correct"}), frozenset(), patients)
    share = np.concatenate([
        np.mean([group.masses(w).sum(axis=1) for group in groups], axis=0) for w in weights])
    gaps = label_gap(share, rejected, planted, natural)
    good = gaps[np.isfinite(gaps)]
    bounds = np.percentile(good, [2.5, 97.5]) if len(good) else (math.nan, math.nan)
    ones = np.ones((1, len(patients)))
    share_point = float(np.mean([group.masses(ones).sum(axis=1)[0] for group in groups]))
    point = float(label_gap(share_point, by_group(right, "V3"), by_group(semantic_plants(codes), "V3"),
                            by_group(natural_errors(codes), "V3")))
    return Share(point, float(bounds[0]), float(bounds[1]), len(gaps) - len(good))


def _tally(final: Judgment, selected: Iterable[Draw]) -> dict[str, int]:
    """Return how many of the codes got each answer, errors counted together."""
    answers = [final[(d.chart_id, d.code)][0] for d in selected]
    count = Counter("error" if a in ERRORS else a for a in answers)
    return {"error": count["error"], "correct": count["correct"], "unclear": count["unclear"],
            "total": len(answers)}


def settled_counts(final: Judgment, draws: Sequence[Draw]) -> dict[str, Any]:
    """Return analyses 2 to 5 of amendment 1 as raw counts from one judgment.

    A code drawn for two strata counts in both.

    Raises:
        ValueError: If a drawn code has no settled answer.
    """
    missing = sum((d.chart_id, d.code) not in final for d in draws)
    if missing:
        raise ValueError(f"{missing} codes have no settled answer")

    def in_(kind: str, group: Optional[str] = None) -> list[Draw]:
        """Return the codes drawn for one kind, or for one group of that kind."""
        return [d for d in draws
                if any(s.kind == kind and group in (None, s.group) for s in d.strata)]

    def by(kind: str) -> dict[str, dict[str, int]]:
        """Return the tally for each group of one kind: error class or generator."""
        groups = sorted({s.group for d in in_(kind) for s in d.strata if s.kind == kind})
        return {g: _tally(final, in_(kind, g)) for g in groups}

    wrong = Counter(final[(d.chart_id, d.code)][1] for d in draws
                    if final[(d.chart_id, d.code)][0] == "wrong")
    natural_wrong = Counter(final[(d.chart_id, d.code)][1] for d in in_("natural")
                            if final[(d.chart_id, d.code)][0] == "wrong")
    human = in_("reference")
    return {
        "natural": {"total": _tally(final, in_("natural")), "by_generator": by("natural"),
                    "wrong_reasons": dict(sorted(natural_wrong.items()))},
        "inserted": {"total": _tally(final, in_("planted")), "by_class": by("planted")},
        "human": {"correct": _tally(final, human)["correct"], "total": len(human),
                  **_tally(final, human)},
        "wrong_reasons": dict(sorted(wrong.items())),
    }


def natural_shares(
    codes: pd.DataFrame, draws: Sequence[Draw], final: Judgment, n_boot: int, seed: int
) -> dict[str, Share]:
    """Return analysis 2: the shares of all billable natural errors with each settled answer.

    Each share is weighted to all natural errors of both generators, with 95% intervals from
    `n_boot` bootstrap samples of patients.
    """
    answers = {key: value[0] for key, value in final.items()}
    return {
        name: share_judged(codes, draws, answers, "natural", labels, n_boot, seed)
        for name, labels in (("error", ERRORS), ("correct", frozenset({"correct"})),
                             ("unclear", frozenset({"unclear"})))}


__all__ = [
    "CODERS", "DIFFER", "ERRORS", "FOUR", "RULES", "TWO", "Agreement", "agreement", "combined",
    "cross_table", "disputes", "joint_gap", "kappa", "label_gap", "natural_shares",
    "read_csv_answers", "resolve_three", "save_first", "settled", "settled_counts",
]
