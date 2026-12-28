"""Local page where a physician judges codes from excerpts, blinded to their source.

It serves only this computer. Chart text stays in memory; answers hold no text.
"""
import json
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from typing import Any, Mapping, Sequence

from study.charts import Chart, Span
from study.evidence import excerpts
from study.icd import load_edition
from study.review_sample import ReviewItem
from study.trials import append_row, read_rows

logger = logging.getLogger(__name__)

MIN_RECALL = 0.95
SINGLE = ("correct", "incorrect", "unsure")
PAIR = ("first", "second", "both", "neither", "unsure")
PAGE = Path(__file__).with_name("review_page.html")
MAX_BODY = 10_000
HEADERS = {
    "Cache-Control": "no-store",
    "Content-Security-Policy": (
        "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
        "connect-src 'self'; form-action 'none'; frame-ancestors 'none'"),
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
}
Searches = Mapping[tuple[str, str], Sequence[Sequence[int]]]


class SearchNotGoodEnough(RuntimeError):
    """The evidence search missed too many human-marked passages."""


def require_recall(found: int, marked: int) -> None:
    """Stop unless the search shows at least 95% of the passages annotators marked."""
    if found < MIN_RECALL * marked:
        raise SearchNotGoodEnough(f"The search found {found} of {marked} marked passages")


@dataclass(frozen=True)
class Question:
    """One review question. Its text and source are hidden when printed."""

    item: ReviewItem = field(repr=False)
    titles: tuple[tuple[str, str], ...]
    text: str = field(repr=False)
    spans: tuple[Span, ...] = field(repr=False)

    @property
    def choices(self) -> tuple[str, ...]:
        """Return the allowed answers."""
        return PAIR if len(self.titles) == 2 else SINGLE

    def public(self) -> dict[str, Any]:
        """Return what the page may show: codes and excerpts, never the source."""
        return {
            "id": self.item.item_id,
            "codes": [{"code": code, "title": title} for code, title in self.titles],
            "excerpts": [self.text[begin:end] for begin, end in self.spans],
            "answers": list(self.choices),
        }


def dotted(code: str) -> str:
    """Return the code with its decimal point."""
    return f"{code[:3]}.{code[3:]}" if len(code) > 3 else code


def build_questions(
    items: Sequence[ReviewItem], charts: Sequence[Chart], searches: Searches
) -> list[Question]:
    """Join each review item to its excerpts. A pair pools the lines found for both codes."""
    by_id = {chart.chart_id: chart for chart in charts}
    questions = []
    for item in items:
        chart = by_id[item.chart_id]
        titles = load_edition(max(chart.editions)).billable
        lines = [found for code in item.shown() for found in searches[(item.chart_id, code)]]
        questions.append(Question(
            item=item,
            titles=tuple((dotted(c), titles.get(c, "no official title")) for c in item.shown()),
            text=chart.text,
            spans=tuple(excerpts(chart.text, lines)),
        ))
    return questions


class Session:
    """The questions and the answers saved so far."""

    def __init__(self, questions: Sequence[Question], path: Path) -> None:
        self.questions = {q.item.item_id: q for q in questions}
        self.path, self._lock = path, Lock()

    def answers(self) -> dict[int, str]:
        """Return the latest answer to each question."""
        saved = {(r["chart_id"], r["code"]): r["answer"] for r in read_rows(self.path)}
        keys = {n: (q.item.chart_id, q.item.code) for n, q in self.questions.items()}
        return {n: saved[key] for n, key in keys.items() if key in saved}

    def save(self, body: Any) -> None:
        """Add one answer.

        Raises:
            ValueError: If the question or answer does not exist.
        """
        number = body.get("id") if isinstance(body, dict) else None
        question = self.questions.get(number) if isinstance(number, int) else None
        if question is None or body.get("answer") not in question.choices:
            raise ValueError("Unknown question or answer")
        row = {
            "chart_id": question.item.chart_id, "code": question.item.code,
            "shown": list(question.item.shown()), "answer": body["answer"],
            "seconds": body.get("seconds"), "opened_chart": bool(body.get("opened_chart")),
            "saved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        with self._lock:
            append_row(self.path, row)


class _Handler(BaseHTTPRequestHandler):
    session: Any
    page: Path

    def _send(self, status: int, body: bytes, kind: str = "application/json") -> None:
        self.send_response(status)
        for name, value in {**HEADERS, "Content-Type": f"{kind}; charset=utf-8"}.items():
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, value: Any, status: int = 200) -> None:
        self._send(status, json.dumps(value).encode())

    def _is_local(self) -> bool:
        """Refuse requests that another website could have caused."""
        port = int(self.server.server_address[1])  # type: ignore[arg-type,index]
        hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        origin = self.headers.get("Origin")
        return self.headers.get("Host") in hosts and (
            origin is None or origin in {f"http://{host}" for host in hosts})

    def do_GET(self) -> None:
        """Serve the page, progress, one question, or one full chart."""
        if not self._is_local():
            return self._json({"error": "forbidden"}, 403)
        if self.path == "/":
            return self._send(200, self.page.read_bytes(), "text/html")
        if self.path == "/api/progress":
            return self._json(
                {"total": len(self.session.questions), "answers": self.session.answers()})
        kind, _, number = self.path.removeprefix("/api/").partition("/")
        question = self.session.questions.get(int(number)) if number.isdecimal() else None
        if question and kind == "question":
            return self._json(question.public())
        if question and kind == "chart":
            return self._json({"text": question.text, "spans": question.spans})
        return self._json({"error": "not found"}, 404)

    def do_POST(self) -> None:
        """Save one answer."""
        if not self._is_local():
            return self._json({"error": "forbidden"}, 403)
        try:
            size = int(self.headers.get("Content-Length", 0))
            if self.path != "/api/answer" or not 0 < size <= MAX_BODY:
                raise ValueError("Bad request")
            self.session.save(json.loads(self.rfile.read(size)))
        except ValueError:
            return self._json({"error": "bad request"}, 400)
        return self._json({"saved": True})

    def log_message(self, format: str, *args: Any) -> None:
        """Keep requests out of the log."""


def make_server(session: Any, port: int, page: Path = PAGE) -> ThreadingHTTPServer:
    """Return a server that only this computer can reach."""
    handler = type("Handler", (_Handler,), {"session": session, "page": page})
    return ThreadingHTTPServer(("127.0.0.1", port), handler)
