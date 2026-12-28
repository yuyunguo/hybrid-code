"""Have both models judge every code, and run the corrected verifiers (analysis plan 2)."""
from typing import Sequence

import pandas as pd

from study.generate import GENERATORS
from study.plant import STRUCTURAL
from study.post_hoc import STATUS
from study.run import judge_for
from study.trials import Trial

PREFIX = "V4:"


def missing_trials(trials: Sequence[Trial], model: str) -> list[Trial]:
    """Return the code lists this model has not judged, without structural errors."""
    return [t for t in trials if t.group not in STRUCTURAL and judge_for(t.group) != model]


def corrected_trials(trials: Sequence[Trial]) -> list[Trial]:
    """Return the code lists for the corrected test.

    Personal-history and past-procedure codes are left out of the inserted errors.
    """
    return [
        t for t in trials if t.group not in STRUCTURAL
        and not (t.group == "historical" and (t.target or "")[:3] in STATUS)]


def by_judge(old: pd.DataFrame, new: pd.DataFrame) -> pd.DataFrame:
    """Join saved and new model verdicts, naming the judge and marking its own codes."""
    first = old[old["verifier"] == "V4"]
    first = first.assign(judge=[judge_for(str(group)) for group in first["group"]])
    second = new[new["verifier"].str.startswith(PREFIX)]
    second = second.assign(judge=second["verifier"].str.removeprefix(PREFIX))
    joined = pd.concat([first, second], ignore_index=True)
    return joined.assign(own=joined["judge"] == joined["group"])


__all__ = ["GENERATORS", "PREFIX", "by_judge", "corrected_trials", "missing_trials"]
