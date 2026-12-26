"""The local review page: blinded questions, saved answers, no outside access."""
import json
import threading
import urllib.error
import urllib.request

import pytest

from study.review import SearchNotGoodEnough, Session, build_questions, make_server, require_recall
from study.review_sample import ReviewItem
from study.trials import read_rows
from tests.study.fictional import chart

TEXT = "Chief complaint: cough\nPatient has pneumonia\n<b>Denies</b> chest pain\nWalks daily"
ITEMS = [
    ReviewItem(1, "c1", "J189", "natural", "secretmodel", None, False),
    ReviewItem(2, "c1", "E118", "planted", "specificity", "E119", True),
]


def _questions():
    lines = {("c1", "J189"): [[1]], ("c1", "E118"): [[1]], ("c1", "E119"): [[3]]}
    return build_questions(ITEMS, [chart(text=TEXT)], lines)


@pytest.fixture
def site(tmp_path):
    path = tmp_path / "answers.jsonl"
    server = make_server(Session(_questions(), path), port=0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}", path
    server.shutdown()
    server.server_close()


def _get(url, **headers):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers)) as reply:
        return reply.read().decode(), reply.headers


def _post(url, body, **headers):
    request = urllib.request.Request(
        url, json.dumps(body).encode(), {"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(request) as reply:
        return json.load(reply)


def test_questions_hide_the_source_and_show_pairs_in_random_order():
    single, pair = _questions()
    assert [c["code"] for c in pair.public()["codes"]] == ["E11.9", "E11.8"]
    assert single.public()["answers"] == ["correct", "incorrect", "unsure"]
    assert pair.public()["answers"] == ["first", "second", "both", "neither", "unsure"]
    sent = json.dumps([q.public() for q in (single, pair)])
    assert not any(w in sent for w in ("secretmodel", "planted", "specificity", "natural", "c1"))
    assert "pneumonia" not in repr(single)


def test_answers_are_saved_and_the_latest_one_counts(site):
    url, path = site
    _post(f"{url}/api/answer", {"id": 1, "answer": "correct", "seconds": 3, "opened_chart": False})
    _post(f"{url}/api/answer", {"id": 1, "answer": "unsure", "seconds": 9, "opened_chart": True})
    assert json.loads(_get(f"{url}/api/progress")[0]) == {"total": 2, "answers": {"1": "unsure"}}
    row = read_rows(path)[-1]
    assert (row["chart_id"], row["code"], row["answer"], row["seconds"]) == ("c1", "J189", "unsure", 9)
    assert "pneumonia" not in path.read_text()
    assert Session(_questions(), path).answers() == {1: "unsure"}


@pytest.mark.parametrize("body", [
    {"id": 1, "answer": "first"}, {"id": 99, "answer": "correct"}, {"answer": "correct"}, []])
def test_bad_answers_are_refused(site, body):
    url, path = site
    with pytest.raises(urllib.error.HTTPError) as error:
        _post(f"{url}/api/answer", body)
    assert error.value.code == 400 and not path.exists()


def test_other_sites_cannot_read_or_write(site):
    url, path = site
    for call in (
        lambda: _get(f"{url}/api/question/1", Host="evil.example"),
        lambda: _post(f"{url}/api/answer", {"id": 1, "answer": "correct"}, Origin="http://evil.example"),
    ):
        with pytest.raises(urllib.error.HTTPError) as error:
            call()
        assert error.value.code == 403
    assert not path.exists()


def test_page_loads_nothing_from_outside_and_is_not_stored(site):
    url, _ = site
    page, headers = _get(url)
    assert "https://" not in page and "innerHTML" not in page
    assert headers["Cache-Control"] == "no-store"
    assert "default-src 'none'" in headers["Content-Security-Policy"]
    assert "Denies" in json.loads(_get(f"{url}/api/chart/1")[0])["text"]


def test_review_cannot_start_before_the_search_passes():
    require_recall(95, 100)
    with pytest.raises(SearchNotGoodEnough):
        require_recall(94, 100)
