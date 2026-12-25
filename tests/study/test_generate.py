"""Code generation against a fake local model server."""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from study.generate import GENERATORS, generate, run_generation
from study.ollama import OllamaClient
from tests.study.fictional import chart


@pytest.fixture
def server():
    """A server whose replies the test controls; records each request."""
    state = {"reply": '{"codes": []}', "done": "stop", "delay": 0.0, "requests": []}

    class Handler(BaseHTTPRequestHandler):
        def _send(self, body):
            data = json.dumps(body).encode()
            self.send_response(200)
            self.end_headers()
            try:
                self.wfile.write(data)
            except BrokenPipeError:
                pass

        def do_GET(self):
            self._send({"models": [{"name": "fake", "digest": "abc123"}]})

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            state["requests"].append(body)
            time.sleep(state["delay"])
            self._send({"message": {"content": state["reply"]}, "done_reason": state["done"],
                        "prompt_eval_count": 10, "eval_count": 5})

        def log_message(self, *args):
            pass

    http = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=http.serve_forever, daemon=True).start()
    state["client"] = OllamaClient(f"http://127.0.0.1:{http.server_port}", timeout=1.0)
    yield state
    http.shutdown()


def _codes(*codes):
    return json.dumps({"codes": [{"condition": "x", "code": code} for code in codes]})


def test_duplicate_codes_collapse_and_order_is_kept(server):
    server["reply"] = _codes("J18.9", "e11.9", "J189", " ")
    result = generate(chart(), "fake", server["client"])
    assert result.codes == ["J189", "E119"] and result.status == "ok"
    assert result.model_digest == "abc123" and not result.truncated


@pytest.mark.parametrize("reply,done", [
    ("not json", "stop"), ('{"other": 1}', "stop"), ('{"codes": ["J189"]}', "stop"),
    (_codes("J189"), "length"),
])
def test_unusable_output_is_a_parse_error_without_codes(server, reply, done):
    server["reply"], server["done"] = reply, done
    result = generate(chart(), "fake", server["client"])
    assert (result.status, result.codes) == ("parse_error", [])


def test_slow_reply_is_a_timeout(server):
    server["delay"] = 1.5
    result = generate(chart(), "fake", server["client"])
    assert (result.status, result.codes) == ("timeout", [])


def test_overlong_chart_is_flagged_not_dropped(server):
    result = generate(chart(text="word " * 60_000), "fake", server["client"])
    assert result.truncated and result.status == "ok"


def test_whole_note_is_sent_with_fixed_settings(server):
    generate(chart(text="start " + "a " * 2_000 + "LASTWORD"), "fake", server["client"])
    request = server["requests"][0]
    assert "LASTWORD" in request["messages"][-1]["content"]
    assert request["options"]["temperature"] == 0


def test_restart_skips_finished_charts(server, tmp_path):
    charts = [chart(chart_id="a"), chart(chart_id="b")]
    path = tmp_path / "out.jsonl"
    run_generation(charts[:1], "fake", server["client"], path)
    run_generation(charts, "fake", server["client"], path)
    saved = [json.loads(line) for line in path.read_text().splitlines()]
    assert [row["chart_id"] for row in saved] == ["a", "b"]
    assert len(server["requests"]) == 2


def test_unreachable_server_stops_the_run(tmp_path):
    client = OllamaClient("http://127.0.0.1:9", timeout=1.0)
    with pytest.raises(ConnectionError):
        run_generation([chart()], "fake", client, tmp_path / "out.jsonl")
    assert not (tmp_path / "out.jsonl").exists()


def test_generators_come_from_different_families():
    assert len({name.split(":")[0].rstrip("0123456789.") for name in GENERATORS}) == 2
