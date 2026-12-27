"""Local models answer the physician's questions from the same excerpts."""
import json

import pytest

from study.excerpt_judge import judge_questions
from study.ollama import ModelTimeout, Reply
from study.review import build_questions
from study.review_sample import ReviewItem
from study.trials import read_rows
from tests.study.fictional import chart

TEXT = "Chief complaint: cough\nPatient has pneumonia\nA\nB\nC\nD\nSecret far line"
ITEMS = [
    ReviewItem(1, "c1", "J189", "natural", "secretmodel", None, False),
    ReviewItem(2, "c1", "E118", "planted", "specificity", "E119", True),
]
QUESTIONS = build_questions(ITEMS, [chart(text=TEXT)], {
    ("c1", "J189"): [[1]], ("c1", "E118"): [[1]], ("c1", "E119"): [[1]]})


class Client:
    def __init__(self, *replies):
        self.replies, self.calls = list(replies), []

    def chat(self, model, system, user, schema):
        self.calls.append((system + user, schema))
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return Reply(json.dumps({"reason": "Has pneumonia.", "answer": reply}), True, 1, 1)


def test_models_see_only_what_the_physician_page_shows(tmp_path):
    client, path = Client("incorrect", "first"), tmp_path / "j.jsonl"
    for _ in range(2):  # A second run must not ask again.
        judge_questions(QUESTIONS, "m", client, path)
    assert len(client.calls) == 2
    prompts = [prompt for prompt, _ in client.calls]
    assert all("pneumonia" in p and "Secret far line" not in p for p in prompts)
    assert not any(w in p.lower() for p in prompts for w in ("secretmodel", "planted", "natural"))
    assert prompts[1].index("E11.9") < prompts[1].index("E11.8")
    allowed = [schema["properties"]["answer"]["enum"] for _, schema in client.calls]
    assert allowed == [["correct", "incorrect", "unsure"],
                       ["first", "second", "both", "neither", "unsure"]]


def test_only_answers_are_saved(tmp_path):
    path = tmp_path / "j.jsonl"
    judge_questions(QUESTIONS, "m", Client("incorrect", "first"), path)
    assert read_rows(path) == [
        {"model": "m", "chart_id": "c1", "code": "J189", "shown": ["J189"], "answer": "incorrect"},
        {"model": "m", "chart_id": "c1", "code": "E118", "shown": ["E119", "E118"],
         "answer": "first"}]


@pytest.mark.parametrize("bad", [ModelTimeout("slow"), "first"])
def test_a_failed_or_impossible_reply_is_missing(tmp_path, bad):
    path = tmp_path / "j.jsonl"
    judge_questions(QUESTIONS[:1], "m", Client(bad), path)
    assert read_rows(path)[0]["answer"] == "missing"
