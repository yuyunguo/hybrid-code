"""Turn the analyses added after the test into numbers and a table for the manuscript."""
from typing import Any, Mapping

from study.build_paper import interval, latex_table, percent
from study.paper import tex_number

POST_HOC_ROWS = {
    "all_natural": "All natural errors, including codes that are not valid",
    "any_edition": "Natural errors billable in any edition, 2016 to 2023",
    "no_status": "Without inserted historical codes for personal history or past procedures",
    "no_doubtful": "Without inserted codes that a second look at the record may support",
    "no_doubtful_or_status": "Without either of the two groups above",
    "no_unsupported": "Without the unsupported class",
    "no_negated": "Without the negated class",
    "no_easy": "Without the unsupported and negated classes",
    "basic_rules": "Basic rules instead of the rule-based verifier",
    "historical_no_status": "Historical class only, without the codes for personal history or past procedures",
}
WORDS = {
    "all_natural": "PostAllNatural", "any_edition": "PostAnyEdition", "no_status": "PostNoStatus",
    "no_doubtful": "PostNoDoubtful", "no_doubtful_or_status": "PostNoEither",
    "no_unsupported": "PostNoUnsupported", "no_negated": "PostNoNegated", "no_easy": "PostNoEasy",
    "basic_rules": "PostBasic", "historical_no_status": "PostHistorical",
}
GENERATORS = {"gemma3:27b": "HTwoGemma", "gpt-oss:20b": "HTwoGpt"}


def post_hoc_parts(found: Mapping[str, Any]) -> tuple[dict[str, str], str]:
    """Return the numbers by macro name, and the table of differences."""
    values = {
        "PostAllNaturalRate": percent(found["all_natural_rate"]),
        "PostStatusN": str(found["status_n"]), "PostStatusRejected": str(found["status_rejected"]),
        "PostHistoricalN": str(found["historical_kept_n"]),
        "PostHistoricalRate": percent(found["historical_kept_rate"]),
        "PostRechecked": str(found["rechecked"]),
        "PostDoubtful": str(sum(found["doubtful"].values())),
        "PostFragile": f"{100 * found['fragile']['interval']:.0f}",
        "MdaceHeadings": tex_number(found["headings"]["mdace"]),
        "MimicHeadings": tex_number(found["headings"]["mimiciv"]),
    }
    for group in ("negated", "historical", "unsupported"):
        values[f"PostDoubtful{group.capitalize()}"] = str(found["doubtful"].get(group, 0))
    for name, word in WORDS.items():
        values.update(interval(word, found["gaps"][name]))
    for name, word in GENERATORS.items():
        values.update(interval(f"{word}Gain", found["by_generator"][name]["gain"]))
        values.update(interval(f"{word}Loss", found["by_generator"][name]["lost"]))
    rows = [
        [label, percent(*(found["gaps"][name][key] for key in ("est", "lo", "hi"))).replace(
            "--", " to ")]
        for name, label in POST_HOC_ROWS.items()]
    return values, latex_table(["Analysis", "Inserted minus natural"], rows)
