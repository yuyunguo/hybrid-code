"""Where and how a chart mentions a condition: section, negation, and history."""
import re
from dataclasses import dataclass
from typing import Iterable

from study.terms import tokens, weight

# Chosen on 300 MIMIC-IV development charts: the best sum of real codes kept and
# random codes rejected among 0.4, 0.5, 0.6, and 0.7.
MIN_COVERAGE = 0.5
_HEADER = re.compile(r"^\s*(?:=== )?([A-Za-z][A-Za-z /&-]{2,45})(?:: ?| ===)", re.MULTILINE)
_SENTENCE = re.compile(r"(?<=[.!?;])\s+|\n\s*\n|\n(?=\s*(?:[-*#•]|\d+[.)]))|\n(?=[A-Z][A-Za-z /&-]{2,45}:)")
_BEFORE = re.compile(
    r"\b(?:no|denie[sd]|denying|without|negative for|no evidence of|not have|absence of|"
    r"never had|rules? out for|ruled out for|free of)\b", re.IGNORECASE)
_AFTER = re.compile(
    r"\b(?:(?:was|were|is|has been|been) (?:ruled out|excluded|negative)|ruled out|not seen|"
    r"not present|unlikely|absent)\b", re.IGNORECASE)
_STOP = re.compile(
    r"\b(?:but|however|except|although|though|reports?|has|had|with|admits|endorses|"
    r"positive for|found|shows?|showed)\b|[:]", re.IGNORECASE)
_PAST = re.compile(
    r"\b(?:history of|h/o|hx of|s/p|status post|previous(?:ly)?|prior|remote|resolved|"
    r"years ago|months ago|in childhood|as a child)\b", re.IGNORECASE)
# The corrected rules (analysis plan 2) do not read "resolved" alone as past.
PAST_CORRECTED = re.compile(_PAST.pattern.replace("resolved|", ""), re.IGNORECASE)
_PAST_SECTION = re.compile(r"past (?:medical|surgical)|\bpmhx?\b|\bpsh\b|medical history", re.IGNORECASE)
_FAMILY_SECTION = re.compile(r"family history|\bfhx?\b", re.IGNORECASE)


@dataclass(frozen=True)
class Sentence:
    """One sentence. Affirmed and negated words are kept apart."""

    affirmed: frozenset[str]
    negated: frozenset[str]
    past: bool


def _negated_parts(text: str) -> list[tuple[int, int]]:
    spans: list[tuple[int, int]] = []
    for cue in _BEFORE.finditer(text):
        stop = _STOP.search(text, cue.end())
        spans.append((cue.end(), stop.start() if stop else len(text)))
    for cue in _AFTER.finditer(text):
        starts = [stop.end() for stop in _STOP.finditer(text, 0, cue.start())]
        spans.append((max(starts, default=0), cue.start()))
    return spans


def _sentence(text: str, section: str, past_words: re.Pattern[str]) -> Sentence:
    negated: set[str] = set()
    kept, position = [], 0
    for start, end in sorted(_negated_parts(text)):
        negated.update(tokens(text[start:end]))
        kept.append(text[position:max(start, position)])
        position = max(position, end)
    kept.append(text[position:])
    past = bool(_PAST_SECTION.search(section) or past_words.search(text))
    return Sentence(frozenset(tokens(" ".join(kept))), frozenset(negated), past)


def read_sentences(text: str, past_words: re.Pattern[str] = _PAST) -> list[Sentence]:
    """Split a chart into sentences, leaving out family history."""
    headers = [(m.start(), m.group(1)) for m in _HEADER.finditer(text)]
    starts = [(0, ""), *headers, (len(text), "")]
    sentences = []
    for (start, name), (end, _) in zip(starts, starts[1:]):
        if _FAMILY_SECTION.search(name):
            continue
        parts = _SENTENCE.split(text[start:end])
        sentences += [_sentence(part, name, past_words) for part in parts if part.strip()]
    return sentences


@dataclass(frozen=True)
class Support:
    """How often a chart affirms, negates, or places a condition in the past."""

    current: int
    past: int
    negated: int


def _covers(term: frozenset[str], words: frozenset[str]) -> bool:
    total = sum(weight(word) for word in term)
    return sum(weight(word) for word in term & words) >= MIN_COVERAGE * total


def find_support(terms: Iterable[frozenset[str]], sentences: Iterable[Sentence]) -> Support:
    """Count sentences that mention any of the terms, by how they mention it."""
    wanted = list(terms)
    current = past = negated = 0
    for sentence in sentences:
        if any(_covers(term, sentence.affirmed) for term in wanted):
            past += sentence.past
            current += not sentence.past
        elif any(_covers(term, sentence.negated) for term in wanted):
            negated += 1
    return Support(current, past, negated)
