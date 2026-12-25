"""ICD-10-CM editions, code validity, and Excludes1 rules from CDC files.

Only exclusion notes whose code list can be read exactly are used. Notes with
extra conditions ("with final character 5") or no code list are counted and
skipped, so the rules never bar more than the source text says.
"""
import logging
import re
import xml.etree.ElementTree as ElementTree
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from study.config import StudyConfig

logger = logging.getLogger(__name__)

CONFIG = StudyConfig()
EDITIONS = frozenset(range(CONFIG.first_edition, CONFIG.last_edition + 1))

Target = tuple[str, str]
_CODE = r"[A-Z]\d[0-9A-Z](?:\.[0-9A-Z]{1,4})?"
_TARGET = re.compile(rf"({_CODE})(?:\s*-\s*({_CODE})|\.?-)?")
_LAST_GROUP = re.compile(r"\(([^()]*)\)\s*$")


@dataclass(frozen=True)
class Rule:
    """Codes in `source` must not be reported with codes in `targets`."""

    source: Target
    targets: tuple[Target, ...]


@dataclass(frozen=True)
class Edition:
    """One fiscal-year release."""

    year: int
    billable: dict[str, str]
    rules: tuple[Rule, ...]
    total_notes: int
    parsed_notes: int


def normalize(code: str) -> str:
    """Return the code in upper case without dots or spaces."""
    return code.strip().upper().replace(".", "")


def editions_for(anchor_year: int, anchor_group: str, admit_year: int) -> set[int]:
    """Return every fiscal-year edition that a date-shifted admission could use.

    A calendar year overlaps two fiscal years, because editions start in October.
    """
    first, last = (int(part) for part in anchor_group.split("-"))
    shift = admit_year - anchor_year
    window = set(range(first + shift, last + shift + 2)) & EDITIONS
    if not window:
        logger.warning("No overlapping edition for an admission; using all editions")
        return set(EDITIONS)
    return window


def parse_targets(note: str) -> list[Target]:
    """Read the code list that ends an exclusion note, or [] if it is unclear."""
    group = _LAST_GROUP.search(note)
    if not group:
        return []
    text = group.group(1)
    if _TARGET.sub("", text).strip(" ,;"):
        return []
    return [
        (normalize(low), normalize(high or low)) for low, high in _TARGET.findall(text)
    ]


def _within(code: str, target: Target) -> bool:
    low, high = target
    return code[: len(low)] >= low and code[: len(high)] <= high


def _read_rules(path: Path) -> tuple[tuple[Rule, ...], int, int]:
    rules: list[Rule] = []
    total = parsed = 0
    root = ElementTree.parse(path).getroot()
    for node in root.iter():
        source = _source_of(node)
        if source is None:
            continue
        for note in (n for block in node.findall("excludes1") for n in block):
            total += 1
            targets = parse_targets(note.text or "")
            if targets:
                parsed += 1
                rules.append(Rule(source, tuple(targets)))
    return tuple(rules), total, parsed


def _source_of(node: ElementTree.Element) -> Target | None:
    """Return the codes a Tabular List node covers."""
    if node.tag == "diag":
        name = normalize(node.findtext("name") or "")
        return (name, name)
    if node.tag == "section":
        ends = [normalize(part) for part in (node.get("id") or "").split("-")]
        return (ends[0], ends[-1])
    if node.tag == "chapter":
        match = re.search(rf"\(({_CODE})-({_CODE})\)", node.findtext("desc") or "")
        return (match.group(1), match.group(2)) if match else None
    return None


@lru_cache(maxsize=None)
def load_edition(year: int) -> Edition:
    """Load one release from the CDC order file and Tabular List."""
    folder = CONFIG.data_dir / "icd" / "raw" / str(year)
    billable: dict[str, str] = {}
    with open(folder / "order.txt", encoding="latin-1") as lines:
        for line in lines:
            if line[14:15] == "1":
                billable[line[6:13].strip()] = line[77:].strip()
    rules, total, parsed = _read_rules(folder / "tabular.xml")
    return Edition(year, billable, rules, total, parsed)


def is_valid(code: str, editions: set[int]) -> bool:
    """Return whether the code is billable in at least one of the editions."""
    return any(normalize(code) in load_edition(year).billable for year in editions)


@lru_cache(maxsize=None)
def _targets_for(code: str, year: int) -> tuple[Target, ...]:
    rules = load_edition(year).rules
    return tuple(t for rule in rules if _within(code, rule.source) for t in rule.targets)


@lru_cache(maxsize=None)
def _sorted_codes(year: int) -> list[str]:
    return sorted(load_edition(year).billable)


@lru_cache(maxsize=None)
def _barred(code: str, year: int) -> frozenset[str]:
    codes = _sorted_codes(year)
    barred: set[str] = set()
    for low, high in _targets_for(code, year):
        # "~" sorts after every code character, so this covers all children of high.
        barred.update(codes[bisect_left(codes, low): bisect_right(codes, high + "~")])
    return frozenset(barred - {code})


def excludes1(code: str, edition: int) -> set[str]:
    """Return billable codes that Excludes1 notes on this code or its parents bar."""
    return set(_barred(normalize(code), edition))


@lru_cache(maxsize=None)
def conflicts(first: str, second: str, edition: int) -> bool:
    """Return whether an Excludes1 note on either code bars the other."""
    a, b = normalize(first), normalize(second)
    if a == b:
        return False
    return any(_within(b, t) for t in _targets_for(a, edition)) or any(
        _within(a, t) for t in _targets_for(b, edition)
    )
