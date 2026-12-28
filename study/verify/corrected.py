"""Rules and instructions corrected after the first results (analysis plan 2, experiment C)."""
from functools import lru_cache, partial

from study.context import PAST_CORRECTED, Support, read_sentences
from study.verify.symbolic import Symbolic

INSTRUCTIONS = (
    "<record>\n{note}\n</record>\n\n"
    "Proposed codes:\n{codes}\n\n"
    "Judge every proposed code. Mark it supported only if the record supports reporting it for "
    "this inpatient admission, at the level of detail the code states. Apply these rules:\n"
    "- A condition that was evaluated, treated, or monitored during the admission is supported, "
    "even if it resolved during the stay.\n"
    "- A code for a current condition is not supported if the condition is denied, ruled out, "
    "only in the past, or only in the family.\n"
    "- A code for a personal or family history is supported if the record documents that history.\n"
    "- A diagnosis still called probable, suspected, likely, questionable, possible, still to be "
    "ruled out, compatible with, or consistent with at discharge is supported. Exceptions that "
    "need confirmation: HIV, Zika virus, COVID-19, and influenza coded to J09 or J10.\n"
    "- An abnormal test result alone does not support a diagnosis unless the provider states its "
    "significance.\n"
    "- A condition that is not documented is not supported.\n"
    "For each supported code, copy a short exact quote from the record. "
    "For each unsupported code, leave the quote empty."
)


class CorrectedSymbolic(Symbolic):
    """The rules without the "resolved" cue and without rejections for Excludes1 notes."""

    def __init__(self) -> None:
        self._read = lru_cache(maxsize=4)(partial(read_sentences, past_words=PAST_CORRECTED))

    @staticmethod
    def _conflicting(kept: list[str], edition: int, support: dict[str, Support]) -> set[str]:
        """Reject nothing: Excludes1 allows both codes when the conditions are unrelated."""
        return set()
