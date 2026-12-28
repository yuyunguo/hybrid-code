"""Tests for the corrected rules and instructions (analysis plan 2, experiment C)."""
from typing import Any

from study.ollama import Reply
from study.verify import LlmVerifier, Symbolic
from study.verify.corrected import INSTRUCTIONS, CorrectedSymbolic
from study.verify.llm import INSTRUCTIONS as ORIGINAL
from tests.study.fictional import chart


def verdicts(verifier: Any, text: str, *codes: str) -> list[str]:
    return [d.verdict for d in verifier.verify(chart(text=text), codes)]


def test_a_condition_resolved_during_the_stay_is_kept() -> None:
    text = "Hospital course: Treated for pneumonia, now resolved."
    assert verdicts(Symbolic(), text, "J189") == ["reject"]
    assert verdicts(CorrectedSymbolic(), text, "J189") == ["accept"]


def test_other_past_conditions_are_still_rejected() -> None:
    assert verdicts(CorrectedSymbolic(), "History of pneumonia in childhood.", "J189") == ["reject"]


def test_denied_and_unmentioned_conditions_are_still_rejected() -> None:
    assert verdicts(CorrectedSymbolic(), "No evidence of pneumonia.", "J189") == ["reject"]
    assert verdicts(CorrectedSymbolic(), "Patient walks daily.", "J189") == ["reject"]


def test_probable_diagnoses_are_kept() -> None:
    assert verdicts(CorrectedSymbolic(), "Discharge diagnosis: probable pneumonia.", "J189") == [
        "accept"]


def test_excludes1_pairs_are_kept() -> None:
    text = "Patient has type 1 diabetes. Patient has type 2 diabetes."
    assert "reject" in verdicts(Symbolic(), text, "E109", "E119")
    assert verdicts(CorrectedSymbolic(), text, "E109", "E119") == ["accept", "accept"]


def test_the_model_receives_the_corrected_instructions() -> None:
    sent: list[str] = []

    class Client:
        def chat(self, model: str, system: str, user: str, schema: dict[str, Any]) -> Reply:
            sent.append(user)
            raise ValueError

    LlmVerifier("m", Client()).verify(chart(), ["J189"])
    LlmVerifier("m", Client(), INSTRUCTIONS).verify(chart(), ["J189"])
    assert "only in the past, only in the family" in sent[0] and "probable" not in sent[0]
    for words in ("probable", "personal or family history", "COVID-19", "resolved during"):
        assert words in sent[1]
    assert ORIGINAL != INSTRUCTIONS
