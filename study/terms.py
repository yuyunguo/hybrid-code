"""Wording that can support a code, from official sources only.

Terms come from CDC code titles and inclusion terms. Chronic status comes from
the AHRQ Chronic Condition Indicator. A short list expands common abbreviations.
"""
import csv
import math
import re
import xml.etree.ElementTree as ElementTree
from collections import Counter
from functools import lru_cache

from study.config import StudyConfig
from study.icd import load_edition, normalize

DATA = StudyConfig().data_dir / "icd"
TERM_EDITION = 2022
INDEX_EDITIONS = (2020, 2022)
# Left out because they are also everyday words in notes: as, mr, ms, pe, ra.
ABBREVIATIONS = {
    "afib": "atrial fibrillation", "af": "atrial fibrillation", "aki": "acute kidney injury failure",
    "arf": "acute renal kidney failure", "bph": "benign prostatic hyperplasia",
    "cad": "coronary artery atherosclerotic heart disease", "chf": "congestive heart failure",
    "ckd": "chronic kidney disease", "copd": "chronic obstructive pulmonary disease",
    "cva": "cerebral infarction", "dm": "diabetes mellitus", "dm2": "type 2 diabetes mellitus",
    "dvt": "deep vein thrombosis", "esrd": "end stage renal disease",
    "etoh": "alcohol", "gerd": "gastro esophageal reflux disease", "gib": "gastrointestinal hemorrhage",
    "hcv": "hepatitis c", "hld": "hyperlipidemia", "hl": "hyperlipidemia",
    "htn": "hypertension", "mi": "myocardial infarction", "nstemi": "nstemi myocardial infarction",
    "osa": "obstructive sleep apnea", "pna": "pneumonia",
    "pvd": "peripheral vascular disease", "sob": "shortness of breath",
    "stemi": "stemi myocardial infarction", "tia": "transient cerebral ischemic attack",
    "uti": "urinary tract infection", "t2dm": "type 2 diabetes mellitus",
    "t1dm": "type 1 diabetes mellitus", "dmii": "type 2 diabetes mellitus",
    "iddm": "diabetes mellitus", "niddm": "type 2 diabetes mellitus", "ii": "2",
    "smoker": "nicotine tobacco dependence", "smoking": "nicotine tobacco dependence",
    "tobacco": "nicotine tobacco dependence", "cirrhotic": "cirrhosis liver",
    "hfref": "systolic congestive heart failure", "hfpef": "diastolic congestive heart failure",
    "hf": "heart failure", "nash": "nonalcoholic steatohepatitis", "mdd": "major depressive disorder",
    "ptsd": "post traumatic stress disorder", "gi": "gastrointestinal", "ibd": "inflammatory bowel",
    "sbo": "small bowel intestinal obstruction", "vte": "venous thromboembolism embolism thrombosis",
    "svt": "supraventricular tachycardia", "vt": "ventricular tachycardia",
    "hcc": "liver cell carcinoma",
    "nsclc": "lung cancer", "mets": "secondary malignant neoplasm", "metastatic": "secondary malignant",
    "metastasis": "secondary malignant neoplasm", "metastases": "secondary malignant neoplasm",
    "obese": "obesity", "anemic": "anemia", "septic": "sepsis", "malnourished": "malnutrition",
    "depressed": "depression", "anxious": "anxiety", "hypoxic": "hypoxia", "delirious": "delirium",
}
SAME = {"renal": "kidney", "cardiac": "heart", "hepatic": "liver", "hypertensive": "hypertension",
        "diabetic": "diabetes", "tumor": "neoplasm", "cancer": "neoplasm", "carcinoma": "neoplasm",
        "bleeding": "hemorrhage", "bleed": "hemorrhage", "stroke": "infarction",
        "injury": "failure"}
_NOISE = frozenset(
    "a an and as at by classified due elsewhere encounter for from in initial is not nos nec of "
    "on or other otherwise personal specified subsequent sequela the to type unspecified with "
    "without disease disorder condition status mellitus organism essential primary site "
    "part".split()
)
_WORD = re.compile(r"[a-z0-9]+")
_QUALIFIER = re.compile(r",? (?:unspecified|without|not elsewhere)\b.*")


def tokens(text: str) -> list[str]:
    """Split into whole words, expanding abbreviations and merging close synonyms."""
    words: list[str] = []
    for word in _WORD.findall(text.lower()):
        words += [_stem(w) for w in ABBREVIATIONS.get(word, word).split()]
    return words


def _stem(word: str) -> str:
    word = SAME.get(word, word)
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 4 and word.endswith("s") and not word.endswith(("ss", "is", "us")):
        return word[:-1]
    return word


@lru_cache(maxsize=None)
def _inclusion_terms() -> dict[str, tuple[str, ...]]:
    root = ElementTree.parse(DATA / "raw" / str(TERM_EDITION) / "tabular.xml").getroot()
    return {
        normalize(node.findtext("name") or ""): tuple(
            note.text or "" for block in node.findall("inclusionTerm") for note in block
        )
        for node in root.iter("diag")
    }


@lru_cache(maxsize=None)
def _weights() -> dict[str, float]:
    """Rare title words carry more meaning than common ones."""
    titles = load_edition(TERM_EDITION).billable.values()
    counts = Counter(word for title in titles for word in set(tokens(title)))
    return {word: math.log(len(titles) / n) for word, n in counts.items()}


def weight(word: str) -> float:
    """Return a word's weight; words unseen in titles count as rare."""
    return _weights().get(word, 11.0)


@lru_cache(maxsize=None)
def _index_terms() -> dict[str, tuple[str, ...]]:
    """Read the Alphabetic Index: each code with the full wording that leads to it."""
    found: dict[str, list[str]] = {}

    def walk(node: ElementTree.Element, path: str) -> None:
        title = node.find("title")
        words = f"{path} {title.text or '' if title is not None else ''}"
        code = normalize(node.findtext("code") or "").rstrip("-")
        if code:
            found.setdefault(code, []).append(words)
        for child in node.findall("term"):
            walk(child, words)

    # Two years are read because common wording changed codes (depression, FY2022).
    for year in INDEX_EDITIONS:
        root = ElementTree.parse(DATA / "raw" / str(year) / "index.xml").getroot()
        for entry in root.iter("mainTerm"):
            walk(entry, "")
    return {code: tuple(phrases) for code, phrases in found.items()}


@lru_cache(maxsize=None)
def _category_titles() -> dict[str, str]:
    root = ElementTree.parse(DATA / "raw" / str(TERM_EDITION) / "tabular.xml").getroot()
    return {
        normalize(node.findtext("name") or ""): node.findtext("desc") or ""
        for node in root.iter("diag")
    }


@lru_cache(maxsize=None)
def terms_for(code: str, edition: int) -> tuple[frozenset[str], ...]:
    """Return sets of content words, each of which describes the code or its category.

    Wording for a parent also supports its children, so this shows whether the
    disease is documented, not whether every detail in the code is.
    """
    phrases = [load_edition(edition).billable.get(code, "")]
    for length in range(3, len(code) + 1):
        parent = code[:length]
        phrases.append(_category_titles().get(parent, ""))
        phrases += _inclusion_terms().get(parent, ())
        phrases += _index_terms().get(parent, ())
    phrases += [_QUALIFIER.sub("", phrase) for phrase in phrases]
    sets = {frozenset(tokens(phrase)) - _NOISE for phrase in phrases}
    return tuple(sorted((s for s in sets if s), key=sorted))


def needs_wording(code: str) -> bool:
    """Return False for status, external cause, and place codes, which notes rarely name."""
    return code[0] not in "VWXYZ"


@lru_cache(maxsize=None)
def _acute_codes() -> frozenset[str]:
    with open(DATA / "ccir" / "CCIR_v2023-1.csv", encoding="latin-1") as lines:
        rows = list(csv.reader(lines))[3:]
    return frozenset(row[0].strip("'") for row in rows if row[-1].strip() == "0")


def is_acute(code: str) -> bool:
    """Return whether AHRQ classes the code as not chronic. Z codes never count."""
    return code in _acute_codes() and not code.startswith("Z")
