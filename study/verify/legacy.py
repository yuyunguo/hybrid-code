"""V2: the original auditor, unchanged, run in its built-in mode without spaCy."""
import contextlib
import importlib
import io
import os
import sys
from pathlib import Path
from typing import Any, Sequence

from study.charts import Chart
from study.config import StudyConfig
from study.verify.base import Decision

CODE = Path(__file__).resolve().parent.parent / "legacy"
DATA = StudyConfig().data_dir / "legacy"
_REASONS = {
    "not found in knowledge base": "catalog", "negated": "negation",
    "not clearly found": "evidence",
}


def dotted(code: str) -> str:
    """Return the code in the dotted form the original auditor expects."""
    return f"{code[:3]}.{code[3:]}" if len(code) > 3 else code


class Legacy:
    """Wraps the original auditor. Its printed output is discarded."""

    def __init__(self) -> None:
        home = os.getcwd()
        sys.path.insert(0, str(CODE))
        try:
            os.chdir(DATA)  # The original code reads its code list by relative path.
            with contextlib.redirect_stdout(io.StringIO()):
                module: Any = importlib.import_module("enhanced_auditor")
                self.auditor = module.EnhancedAgentAuditor(
                    rules_path=str(DATA / "icd10_rules.json"), use_nlp=False)
        finally:
            os.chdir(home)
            sys.path.remove(str(CODE))
        if not (self.auditor.rules_db and self.auditor.icd10_official):
            raise FileNotFoundError("The original auditor's code lists did not load")

    def verify(self, chart: Chart, codes: Sequence[str]) -> list[Decision]:
        """Return the original auditor's verdicts."""
        candidates = [{"code": dotted(code), "diagnosis": ""} for code in codes]
        decisions = []
        for code, candidate in zip(codes, candidates):
            with contextlib.redirect_stdout(io.StringIO()):
                result = self.auditor.verify_rule(candidate, chart.text, candidates)
            layer = next((v for k, v in _REASONS.items() if k in result.reasoning), "exclusion")
            decisions.append(Decision(code, "accept") if result.verified
                             else Decision(code, "reject", layer))
        return decisions
