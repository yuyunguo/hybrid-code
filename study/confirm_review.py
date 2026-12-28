"""Local page where a physician confirms codes against the full record (analysis plan 2).

A question carries no source, group, or verdict, so the page cannot reveal them.
"""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from typing import Any, Optional, Sequence

from study.charts import Chart, Span
from study.confirm_sample import Draw
from study.evidence import excerpts
from study.icd import load_edition
from study.review import Searches, dotted, make_server
from study.trials import append_row, read_rows

ANSWERS = ("correct", "wrong", "not_documented", "unclear")
REASONS = ("wrong_detail", "denied", "past", "other_condition", "other_rule")
PAGE = Path(__file__).with_name("confirm_page.html")
CATEGORY = 3
Key = tuple[str, str]


@dataclass(frozen=True)
class ConfirmQuestion:
    """One code to judge. Record text is hidden when printed."""

    number: int
    chart_id: str = field(repr=False)
    code: str
    title: str
    siblings: tuple[Key, ...] = field(repr=False)
    text: str = field(repr=False)
    spans: tuple[Span, ...] = field(repr=False)
    practice: bool

    def public(self) -> dict[str, Any]:
        """Return what the page may show."""
        return {
            "id": self.number, "practice": self.practice,
            "code": dotted(self.code), "title": self.title,
            "siblings": [{"code": dotted(code), "title": title} for code, title in self.siblings],
            "excerpts": [self.text[begin:end] for begin, end in self.spans],
            "answers": list(ANSWERS), "reasons": list(REASONS),
        }


def build_confirm_questions(
    practice: Sequence[Key], draws: Sequence[Draw], charts: Sequence[Chart], searches: Searches
) -> list[ConfirmQuestion]:
    """Join practice codes, then drawn codes, to their records and passages."""
    by_id = {chart.chart_id: chart for chart in charts}
    keys = [*practice, *((draw.chart_id, draw.code) for draw in draws)]
    questions = []
    for number, (chart_id, code) in enumerate(keys, start=1):
        chart = by_id[chart_id]
        titles = load_edition(max(chart.editions)).billable
        siblings = sorted(
            (other, title) for other, title in titles.items()
            if other[:CATEGORY] == code[:CATEGORY] and other != code)
        questions.append(ConfirmQuestion(
            number=number, chart_id=chart_id, code=code,
            title=titles.get(code, "no official title"), siblings=tuple(siblings),
            text=chart.text, spans=tuple(excerpts(chart.text, searches[(chart_id, code)])),
            practice=number <= len(practice)))
    return questions


class ConfirmSession:
    """The questions and the answers saved so far. Practice answers are kept apart."""

    def __init__(self, questions: Sequence[ConfirmQuestion], path: Path, practice: Path) -> None:
        self.questions = {q.number: q for q in questions}
        self._paths = {False: path, True: practice}
        self._lock = Lock()

    def _latest(self, practice: bool) -> dict[Key, dict[str, Any]]:
        return {(r["chart_id"], r["code"]): r for r in read_rows(self._paths[practice])}

    def answers(self) -> dict[int, str]:
        """Return the latest answer to each question, by number."""
        saved = {kind: self._latest(kind) for kind in (False, True)}
        found = {n: saved[q.practice].get((q.chart_id, q.code)) for n, q in self.questions.items()}
        return {n: str(row["answer"]) for n, row in found.items() if row}

    def results(self) -> dict[Key, tuple[str, Optional[str]]]:
        """Return the latest answer and reason for each code, without practice codes."""
        return {key: (row["answer"], row["reason"]) for key, row in self._latest(False).items()}

    def save(self, body: Any) -> None:
        """Add one answer.

        Raises:
            ValueError: If the question or answer does not exist, a wrong code has no
                reason, or "not documented" comes before the full record was opened.
        """
        fields = body if isinstance(body, dict) else {}
        number, answer, reason = (fields.get(name) for name in ("id", "answer", "reason"))
        question = self.questions.get(number) if type(number) is int else None
        if question is None or answer not in ANSWERS:
            raise ValueError("Unknown question or answer")
        if (reason in REASONS) != (answer == "wrong") or (reason and reason not in REASONS):
            raise ValueError("A reason belongs to a wrong code, and to no other")
        opened = fields.get("opened_chart") is True
        if answer == "not_documented" and not opened:
            raise ValueError("Open the full record first")
        seconds = fields.get("seconds")
        row = {
            "chart_id": question.chart_id, "code": question.code, "answer": answer,
            "reason": reason or None, "opened_chart": opened,
            "seconds": seconds if isinstance(seconds, (int, float)) else None,
            "saved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        with self._lock:
            append_row(self._paths[question.practice], row)


def make_confirm_server(session: ConfirmSession, port: int) -> ThreadingHTTPServer:
    """Return a server that only this computer can reach."""
    return make_server(session, port, PAGE)
