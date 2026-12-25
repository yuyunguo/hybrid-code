"""Client for models served on the local network. Note text goes nowhere else."""
import json
import os
import socket
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any, Optional

from dotenv import dotenv_values

from study.config import StudyConfig

CONTEXT_TOKENS = 32_768
OUTPUT_TOKENS = 3_000
# Clinical text averages over 2.5 characters per token, so this fits the context.
MAX_NOTE_CHARS = int((CONTEXT_TOKENS - OUTPUT_TOKENS - 1_500) * 2.5)
THINKING: dict[str, Any] = {"gpt-oss:20b": "low"}


class ModelTimeout(RuntimeError):
    """The model took longer than the limit."""


@dataclass(frozen=True)
class Reply:
    """One model reply. Its content is hidden when printed."""

    content: str = field(repr=False)
    finished: bool
    prompt_tokens: int
    output_tokens: int


def fit_note(text: str) -> tuple[str, bool]:
    """Return the note, cut only if it cannot fit, and whether it was cut."""
    return text[:MAX_NOTE_CHARS], len(text) > MAX_NOTE_CHARS


class OllamaClient:
    """Minimal deterministic chat client."""

    def __init__(self, host: Optional[str] = None, timeout: float = 300.0) -> None:
        config = {**dotenv_values(StudyConfig().env_file), **os.environ}
        self.host = (host or str(config["OLLAMA_HOST"])).rstrip("/")
        self.timeout = timeout
        self.digest = lru_cache(maxsize=None)(self._digest)

    def _call(self, path: str, body: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        request = urllib.request.Request(
            self.host + path,
            data=json.dumps(body).encode() if body is not None else None,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return json.load(response)
        except (TimeoutError, socket.timeout):
            raise ModelTimeout(f"No reply within {self.timeout} s") from None
        except urllib.error.HTTPError as error:
            raise ConnectionError(f"Model server returned {error.code}") from None
        except urllib.error.URLError as error:
            raise ConnectionError(f"Model server unreachable: {error.reason}") from None

    def _digest(self, model: str) -> str:
        for entry in self._call("/api/tags")["models"]:
            if entry["name"] == model:
                return entry["digest"]
        raise ValueError(f"Model not installed: {model}")

    def chat(self, model: str, system: str, user: str, schema: dict[str, Any]) -> Reply:
        """Send one request with fixed settings and a JSON schema."""
        body = self._call("/api/chat", {
            "model": model,
            "stream": False,
            "think": THINKING.get(model, False),
            "format": schema,
            "messages": [
                {"role": "system", "content": system}, {"role": "user", "content": user},
            ],
            "options": {
                "temperature": 0,
                "seed": StudyConfig().seed,
                "num_ctx": CONTEXT_TOKENS,
                "num_predict": OUTPUT_TOKENS,
            },
        })
        return Reply(
            content=body["message"]["content"],
            finished=body.get("done_reason") == "stop",
            prompt_tokens=body.get("prompt_eval_count", 0),
            output_tokens=body.get("eval_count", 0),
        )
