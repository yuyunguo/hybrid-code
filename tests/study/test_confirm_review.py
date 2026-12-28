"""Tests for the page where the physician confirms codes. All records are fictional."""
import json
import threading
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Iterator

import pytest

from study.confirm_review import ConfirmSession, build_confirm_questions, make_confirm_server
from study.confirm_sample import Draw, Stratum
from study.trials import read_rows
from tests.study.fictional import chart

TEXT = "Chief complaint: cough\nPatient has pneumonia\nDenies chest pain\nWalks daily"
LINES = {("c1", "J189"): [[1]], ("c1", "E118"): [[]], ("c1", "I10"): [[2]]}
DRAWS = [Draw("c1", "J189", (Stratum("natural", "secretmodel", True),)),
         Draw("c1", "E118", (Stratum("planted", "specificity", False),))]
Site = tuple[str, ConfirmSession, Path]


def session(folder: Path) -> ConfirmSession:
    questions = build_confirm_questions([("c1", "I10")], DRAWS, [chart(text=TEXT)], LINES)
    return ConfirmSession(questions, folder / "answers.jsonl", folder / "practice.jsonl")


@pytest.fixture
def site(tmp_path: Path) -> Iterator[Site]:
    current = session(tmp_path)
    server = make_confirm_server(current, 0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}", current, tmp_path
    server.shutdown()
    server.server_close()


def get(url: str) -> str:
    with urllib.request.urlopen(url) as reply:
        return str(reply.read().decode())


def answer(url: str, number: int, value: str, **more: Any) -> None:
    body = json.dumps({"id": number, "answer": value, **more}).encode()
    urllib.request.urlopen(urllib.request.Request(
        f"{url}/api/answer", body, {"Content-Type": "application/json"})).close()


def test_the_page_gets_nothing_about_the_source(site: Site) -> None:
    url = site[0]
    sent = "".join(get(f"{url}/api/{path}") for path in (
        "progress", "question/1", "question/2", "question/3"))
    for secret in ("secretmodel", "natural", "planted", "specificity", "reject", "strat", "c1"):
        assert secret not in sent


def test_a_question_has_the_other_codes_of_its_category(site: Site) -> None:
    question = json.loads(get(f"{site[0]}/api/question/2"))
    assert question["code"] == "J18.9"
    others = [row["code"] for row in question["siblings"]]
    assert "J18.1" in others and "J18.9" not in others
    assert question["answers"] == ["correct", "wrong", "not_documented", "unclear"]


def test_practice_comes_first_and_is_saved_apart(site: Site) -> None:
    url, _, folder = site
    assert json.loads(get(f"{url}/api/question/1"))["practice"] is True
    assert json.loads(get(f"{url}/api/question/2"))["practice"] is False
    answer(url, 1, "correct")
    answer(url, 2, "correct", seconds=9)
    assert [r["code"] for r in read_rows(folder / "practice.jsonl")] == ["I10"]
    assert [r["code"] for r in read_rows(folder / "answers.jsonl")] == ["J189"]


@pytest.mark.parametrize("body", [
    {"id": 2, "answer": "wrong"},
    {"id": 2, "answer": "wrong", "reason": "because"},
    {"id": 2, "answer": "correct", "reason": "past"},
    {"id": 2, "answer": "not_documented", "opened_chart": False},
    {"id": 2, "answer": "incorrect"},
    {"id": 9, "answer": "correct"},
    {"id": True, "answer": "correct"},
])
def test_incomplete_answers_are_refused(site: Site, body: dict[str, Any]) -> None:
    url, _, folder = site
    with pytest.raises(urllib.error.HTTPError) as caught:
        answer(url, body.pop("id"), body.pop("answer"), **body)
    assert caught.value.code == 400
    assert not (folder / "answers.jsonl").exists()


def test_the_latest_answer_survives_a_restart(site: Site) -> None:
    url, _, folder = site
    answer(url, 2, "wrong", reason="past")
    answer(url, 2, "wrong", reason="wrong_detail")
    answer(url, 3, "not_documented", opened_chart=True)
    again = session(folder)
    assert again.answers() == {2: "wrong", 3: "not_documented"}
    assert again.results() == {("c1", "J189"): ("wrong", "wrong_detail"),
                               ("c1", "E118"): ("not_documented", None)}
    assert len(read_rows(folder / "answers.jsonl")) == 3


def test_saved_answers_hold_no_record_text(site: Site) -> None:
    url, _, folder = site
    answer(url, 2, "correct", note="Patient has pneumonia")
    assert "pneumonia" not in (folder / "answers.jsonl").read_text()


def test_the_full_record_marks_the_passages(site: Site) -> None:
    record = json.loads(get(f"{site[0]}/api/chart/2"))
    assert record["text"] == TEXT
    assert record["spans"]


def test_the_page_warns_that_passages_may_be_missing(site: Site) -> None:
    assert "may be incomplete" in get(site[0] + "/")
