"""Local models answer the physician's review questions from the same excerpts.

These are AI judgments, not human or expert review. Each prompt is built only
from what the review page shows, so a model cannot see a code's source.
"""
import json
import logging
from pathlib import Path
from typing import Any, Sequence

from study.ollama import ModelTimeout
from study.panel import ChatClient
from study.review import Question
from study.trials import append_row, read_rows

logger = logging.getLogger(__name__)

MISSING = "missing"
SYSTEM = "You are an experienced ICD-10-CM coding reviewer for a hospital."
RULES = (
    "A code is correct if the record documents that the patient has this condition or status "
    "during this admission, and nothing contradicts the type, site, severity, or other detail "
    "in the title.\n"
    "A code is incorrect if it is not documented, is denied or ruled out, is fully in the past "
    "while the title describes a current condition, belongs to someone else, or differs in "
    "detail.\n"
)
SINGLE_TASK = (
    "Does this code belong on the final code list for this admission?\n"
    "Answer correct, incorrect, or unsure. Use unsure if the excerpts do not settle it.\n")
PAIR_TASK = (
    "Which of these two codes fits this admission better?\n"
    "Answer first, second, both, neither, or unsure. Use both only if either code would be "
    "acceptable, and unsure if the excerpts do not settle it.\n")


def _prompt(shown: dict[str, Any]) -> str:
    pair = len(shown["codes"]) == 2
    labels = ("First code", "Second code") if pair else ("Code",)
    codes = "\n".join(
        f"{label}: {c['code']}, {c['title']}" for label, c in zip(labels, shown["codes"]))
    parts = "\n\n".join(
        f"Excerpt {n}:\n{text}" for n, text in enumerate(shown["excerpts"], start=1))
    return (
        f"<excerpts>\n{parts or 'The search found no relevant lines.'}\n</excerpts>\n\n{codes}\n\n"
        f"{PAIR_TASK if pair else SINGLE_TASK}{RULES}"
        "First give a reason in one short sentence, then the answer.")


def _ask(question: Question, model: str, client: ChatClient) -> str:
    schema = {
        "type": "object",
        "properties": {
            "reason": {"type": "string"},
            "answer": {"type": "string", "enum": list(question.choices)},
        },
        "required": ["reason", "answer"],
    }
    try:
        reply = client.chat(model, SYSTEM, _prompt(question.public()), schema)
        answer = json.loads(reply.content)["answer"] if reply.finished else MISSING
    except (ModelTimeout, ValueError, KeyError, TypeError):
        return MISSING
    return answer if answer in question.choices else MISSING


def judge_questions(
    questions: Sequence[Question], model: str, client: ChatClient, path: Path
) -> None:
    """Ask each question in its own request, saving answers only, never reasons."""
    done = {(r["chart_id"], r["code"]) for r in read_rows(path) if r["model"] == model}
    failed = 0
    for question in questions:
        item = question.item
        if (item.chart_id, item.code) in done:
            continue
        answer = _ask(question, model, client)
        failed += answer == MISSING
        append_row(path, {"model": model, "chart_id": item.chart_id, "code": item.code,
                          "shown": list(item.shown()), "answer": answer})
    logger.info("%s: %d questions on file, %d new failures", model, len(questions), failed)
