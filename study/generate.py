"""Ask a local model for the ICD-10-CM diagnosis codes a chart supports."""
import json
import logging
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Literal, Sequence

from study.charts import Chart
from study.icd import normalize
from study.ollama import ModelTimeout, OllamaClient, fit_note

logger = logging.getLogger(__name__)

GENERATORS = ("gemma3:27b", "gpt-oss:20b")
SYSTEM = (
    "You are an expert inpatient medical coder. You assign ICD-10-CM diagnosis codes "
    "from clinical documentation and follow the official coding guidelines."
)
INSTRUCTIONS = (
    "Read the hospital record below. List every ICD-10-CM diagnosis code that should be "
    "reported for this admission. Use the most specific billable code the record supports. "
    "Do not list procedure codes. For each code, first name the condition.\n\n"
    "<record>\n{note}\n</record>"
)
SCHEMA = {
    "type": "object",
    "properties": {"codes": {"type": "array", "items": {
        "type": "object",
        "properties": {"condition": {"type": "string"}, "code": {"type": "string"}},
        "required": ["condition", "code"],
    }}},
    "required": ["codes"],
}


@dataclass(frozen=True)
class Generation:
    """Codes proposed for one chart. The raw reply is hidden when printed."""

    codes: list[str]
    status: Literal["ok", "parse_error", "timeout"]
    truncated: bool
    model_digest: str
    raw: str = field(default="", repr=False)
    prompt_tokens: int = 0
    output_tokens: int = 0


def _parse(content: str) -> list[str] | None:
    """Return distinct codes in order, or None if the reply is unusable."""
    try:
        codes = [normalize(item["code"]) for item in json.loads(content)["codes"]]
    except (ValueError, KeyError, TypeError, AttributeError):
        return None
    return [code for code in dict.fromkeys(codes) if code]


def generate(chart: Chart, model: str, client: OllamaClient) -> Generation:
    """Propose codes for one chart. Failures are recorded, never replaced."""
    note, truncated = fit_note(chart.text)
    digest = client.digest(model)
    try:
        reply = client.chat(model, SYSTEM, INSTRUCTIONS.format(note=note), SCHEMA)
    except ModelTimeout:
        return Generation([], "timeout", truncated, digest)
    codes = _parse(reply.content) if reply.finished else None
    return Generation(
        codes=codes or [],
        status="parse_error" if codes is None else "ok",
        truncated=truncated,
        model_digest=digest,
        raw=reply.content,
        prompt_tokens=reply.prompt_tokens,
        output_tokens=reply.output_tokens,
    )


def run_generation(
    charts: Sequence[Chart], model: str, client: OllamaClient, path: Path
) -> None:
    """Generate codes for each chart, saving as it goes and skipping finished ones."""
    done: set[str] = set()
    if path.exists():
        done = {json.loads(line)["chart_id"] for line in path.read_text().splitlines()}
    for chart in charts:
        if chart.chart_id in done:
            continue
        start = time.monotonic()
        result = generate(chart, model, client)
        row = {"chart_id": chart.chart_id, "model": model,
               "seconds": round(time.monotonic() - start, 1), **asdict(result)}
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as out:
            out.write(json.dumps(row) + "\n")
    logger.info("%s: %d charts requested, %d already done", model, len(charts), len(done))
