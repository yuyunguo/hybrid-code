"""Hand-worked checks for the arXiv v3 audit script."""
import importlib.util
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location(
    "audit", Path(__file__).parents[1] / "arxiv_v3" / "anc" / "audit_saved_run.py")
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)

GEM = {"4019": {"I10"}, "25000": {"E119"}, "41071": {"I214"}}


def case(pid, labels, items):
    return {"subject_id": pid, "hadm_id": pid, "legacy_icd9": labels,
            "coder_candidates": [{"code": c, "confidence": f} for c, _, f in items],
            "auditor_verifications": [{"code": c, "verified": v, "reasoning": "x"} for c, v, _ in items],
            "final_codes": [{"code": c} for c, v, _ in items if v]}


CASES = [
    case("a", "4019,25000", [("I10", True, .5), ("I10", True, .5), ("J18.9", False, .5)]),
    case("b", "41071,99999", [("I21.9", True, .9), ("E11.9", True, .9)]),
]


def test_rows_deduplicate_and_match():
    rows = audit.build_rows(CASES, GEM)
    assert [(r.code, r.exact, r.category) for r in rows] == [
        ("I10", True, True), ("J189", False, False), ("I219", False, True), ("E119", False, False)]


def test_confusion_and_metrics():
    out = audit.evaluate(audit.build_rows(CASES, GEM), "exact")
    assert (out["tp"], out["fp"], out["tn"], out["fn"]) == (1, 0, 1, 2)
    assert out["sensitivity"]["est"] == pytest.approx(1 / 3)
    assert out["precision_before"]["est"] == pytest.approx(1 / 4)
    assert out["precision_after"]["est"] == pytest.approx(1 / 3)
    assert out["acceptance_lr"]["est"] == pytest.approx(1.5)


def test_lr_identity():
    """Posterior odds of an accepted code equal prior odds times the LR."""
    out = audit.evaluate(audit.build_rows(CASES, GEM), "exact")
    p, q = out["precision_before"]["est"], out["precision_after"]["est"]
    assert q / (1 - q) == pytest.approx(p / (1 - p) * out["acceptance_lr"]["est"])


def test_recall_excludes_unmapped():
    out = audit.recall(CASES, GEM, "final_codes", 7)
    assert (out["hit"], out["total"], out["unmapped"]) == (1, 3, 1)
    assert audit.recall(CASES, GEM, "final_codes", 3)["hit"] == 2


def test_misaligned_lists_raise():
    bad = case("c", "4019", [("I10", True, .5)])
    bad["auditor_verifications"][0]["code"] = "E11.9"
    with pytest.raises(ValueError):
        audit.build_rows([bad], GEM)


def test_bootstrap_is_finite_and_brackets_estimate():
    out = audit.evaluate(audit.build_rows(CASES * 5, GEM), "exact")
    gain = out["precision_after"]
    assert gain["lo"] <= gain["est"] <= gain["hi"]
