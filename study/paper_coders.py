"""Turn the two coders' review into numbers and a table for the manuscript (plan 2)."""
from typing import Any, Mapping, Sequence

from study.build_paper import latex_table, percent

VIEWS = {"combined": "Both", "JD": "One", "NS": "Two"}
VIEW_LABELS = {"combined": "Combined", "JD": "Coder 1", "NS": "Coder 2"}
NATURAL = ("natural", "total")
INSERTED = ("inserted", "total")
HUMAN = ("human", "total")
CLASSES = (("unsupported", "Unsupported", "Unsupported"), ("negated", "Negated", "Negated"),
           ("historical", "Historical", "Historical"),
           ("specificity", "Specificity", "Wrong specificity"))
REASONS = (("wrong_detail", "WrongDetail", "Wrong detail, right condition"),
           ("denied", "Denied", "Denied or ruled out"), ("past", "Past", "Only in the past"),
           ("other_condition", "OtherCondition", "A different condition"),
           ("other_rule", "OtherRule", "Another coding rule"),
           ("differ", "Differ", "Two different reasons"))
GENERATORS = (("gemma3:27b", "Gemma", "Gemma 3"), ("gpt-oss:20b", "Gpt", "gpt-oss"))
Counts = Mapping[str, Any]


def _three(values: Mapping[str, float]) -> tuple[str, str, str]:
    """Return a share and its limits as percentages."""
    return percent(values["est"]), percent(values["lo"]), percent(values["hi"])


def _pairs(table: Mapping[str, Mapping[str, int]]) -> dict[str, str]:
    """Count the disagreements of the four-answer table by their kind."""
    both = lambda a, b: table[a][b] + table[b][a]  # noqa: E731
    return {
        "CoderDiffWrongUnclear": str(both("wrong", "unclear")),
        "CoderDiffWrongNotDocumented": str(both("wrong", "not_documented")),
        "CoderDiffWithCorrect": str(sum(table["correct"][b] + table[b]["correct"]
                                        for b in ("wrong", "not_documented", "unclear"))),
        "CoderBothNotDocumented": str(table["not_documented"]["not_documented"]),
        "CoderOneNotDocumented": str(sum(table["not_documented"].values())),
        "CoderTwoNotDocumented": str(sum(row["not_documented"] for row in table.values())),
    }


def _numbers(views: Mapping[str, Counts], agreement: Mapping[str, Any],
             frame: Mapping[str, int]) -> dict[str, str]:
    """Return every number of the review by macro name."""
    four, error = agreement["agreement"]["four"], agreement["agreement"]["error"]
    counts = {name: view["counts"] for name, view in views.items()}
    both = counts["combined"]
    values = {
        "ReviewPlannedN": str(frame["planned_codes"]), "ReviewPlannedRecords": str(frame["planned_records"]),
        "ReviewDrawnN": str(frame["drawn_codes"]), "ReviewDrawnRecords": str(frame["drawn_records"]),
        "CoderRecords": str(frame["reviewed_records"]),
        "CoderN": str(four["n"]), "CoderDisputes": str(agreement["disputes"]),
        "CoderFourAgree": percent(four["percent"]), "CoderFourAgreeLo": percent(four["percent_lo"]),
        "CoderFourAgreeHi": percent(four["percent_hi"]),
        "CoderFourKappa": f"{four['kappa']:.2f}", "CoderFourKappaLo": f"{four['kappa_lo']:.2f}",
        "CoderFourKappaHi": f"{four['kappa_hi']:.2f}",
        "CoderErrorAgree": percent(error["percent"]), "CoderErrorAgreeLo": percent(error["percent_lo"]),
        "CoderErrorAgreeHi": percent(error["percent_hi"]),
        "CoderErrorKappa": f"{error['kappa']:.2f}", "CoderErrorKappaLo": f"{error['kappa_lo']:.2f}",
        "CoderErrorKappaHi": f"{error['kappa_hi']:.2f}",
        "CoderNaturalN": str(both["natural"]["total"]["total"]),
        "CoderInsertedN": str(both["inserted"]["total"]["total"]),
        "CoderHumanN": str(both["human"]["total"]),
        "CoderWrongN": str(sum(both["wrong_reasons"].values())),
        **_pairs(agreement["tables"]["four"]),
    }
    for name, word in VIEWS.items():
        view, mine = views[name], counts[name]
        natural, inserted = mine["natural"]["total"], mine["inserted"]["total"]
        values.update({
            f"Coder{word}NatError": str(natural["error"]), f"Coder{word}NatCorrect": str(natural["correct"]),
            f"Coder{word}NatUnclear": str(natural["unclear"]),
            f"Coder{word}InsError": str(inserted["error"]), f"Coder{word}InsCorrect": str(inserted["correct"]),
            f"Coder{word}InsUnclear": str(inserted["unclear"]),
            f"Coder{word}HumanCorrect": str(mine["human"]["correct"]),
            f"Coder{word}WrongN": str(sum(mine["wrong_reasons"].values())),
        })
        for key, label in (("error", "Error"), ("correct", "Correct"), ("unclear", "Unclear")):
            est, lo, hi = _three(view["natural_shares"][key])
            values.update({f"Coder{word}Nat{label}Share": est, f"Coder{word}Nat{label}ShareLo": lo,
                           f"Coder{word}Nat{label}ShareHi": hi})
        for group, cls, _ in CLASSES:
            tally = mine["inserted"]["by_class"].get(group, {})
            values[f"Coder{word}Ins{cls}Error"] = str(tally.get("error", 0))
            values[f"Coder{word}Ins{cls}N"] = str(tally.get("total", 0))
        for group, short, _ in GENERATORS:
            values[f"Coder{word}Nat{short}Error"] = str(mine["natural"]["by_generator"][group]["error"])
        for reason, word_, _ in REASONS:
            values[f"Coder{word}Reason{word_}"] = str(mine["wrong_reasons"].get(reason, 0))
    return values


def _table(views: Mapping[str, Counts]) -> str:
    """Return the review's table: combined first, then each coder."""
    counts = {name: view["counts"] for name, view in views.items()}
    rows: list[list[str]] = []

    def at(counts_: Counts, path: Sequence[str]) -> str:
        value: Any = counts_
        for key in path:
            value = value.get(key, 0) if isinstance(value, Mapping) else value[key]
        return str(value)

    def line(label: str, *path: str) -> None:
        rows.append([label, *(at(counts[name], path) for name in VIEWS)])

    def heading(text: str) -> None:
        rows.append([f"\\emph{{{text}}}", "", "", ""])

    heading(f"Natural errors (n={at(counts['combined'], NATURAL + ('total',))})")
    for what, label in (("error", "Confirmed as errors"), ("correct", "Judged correct"),
                        ("unclear", "Unclear")):
        line(f"{label}, n", *NATURAL, what)
    for key, label in (("error", "Confirmed as errors"), ("correct", "Judged correct"),
                       ("unclear", "Unclear")):
        rows.append([f"{label}, \\% (95\\% CI)", *(
            percent(views[name]["natural_shares"][key]["est"], views[name]["natural_shares"][key]["lo"],
                    views[name]["natural_shares"][key]["hi"]).replace("--", " to ") for name in VIEWS)])
    for group, _, name in GENERATORS:
        line(f"{name} codes confirmed as errors, n", "natural", "by_generator", group, "error")
    heading(f"Inserted errors (n={at(counts['combined'], INSERTED + ('total',))})")
    for what, label in (("error", "Confirmed as errors"), ("correct", "Judged correct"),
                        ("unclear", "Unclear")):
        line(f"{label}, n", *INSERTED, what)
    for group, _, label in CLASSES:
        total = at(counts["combined"], ("inserted", "by_class", group, "total"))
        line(f"\\quad {label} (n={total})", "inserted", "by_class", group, "error")
    heading(f"Human-assigned codes (n={at(counts['combined'], HUMAN)})")
    for what, label in (("error", "Confirmed as errors"), ("correct", "Judged correct"),
                        ("unclear", "Unclear")):
        line(f"{label}, n", "human", what)
    heading("Reasons given for Wrong")
    for reason, _, label in REASONS:
        rows.append([f"\\quad {label}", *(
            at(counts[name], ("wrong_reasons", reason)) if name == "combined" or reason != "differ"
            else "---" for name in VIEWS)])
    return latex_table(["", *VIEW_LABELS.values()], rows)


def coder_parts(
    agreement: Mapping[str, Any], coders: Mapping[str, Any]
) -> tuple[dict[str, str], str]:
    """Return the review's numbers by macro name, and its table.

    `agreement` is agreement.json and `coders` is coders.json, both written by study.coder_run.
    """
    return _numbers(coders["views"], agreement, coders["frame"]), _table(coders["views"])


__all__ = ["coder_parts"]
