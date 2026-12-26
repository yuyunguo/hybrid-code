"""Verifiers V0 to V5. All text is invented."""
import json
from dataclasses import dataclass

import pytest

from study.ollama import ModelTimeout, Reply
from study.verify import AcceptAll, Catalog, Combined, Decision, LlmVerifier, Symbolic
from tests.study.fictional import chart


def verdicts(verifier, text, *codes):
    result = verifier.verify(chart(text=text), list(codes))
    assert [d.code for d in result] == list(codes)
    return {d.code: (d.verdict, d.layer) for d in result}


def test_accept_all_and_catalog():
    assert verdicts(AcceptAll(), "x", "ZZZ") == {"ZZZ": ("accept", "none")}
    found = verdicts(Catalog(), "x", "J189", "E11", "Q9999")
    assert found == {"J189": ("accept", "none"), "E11": ("reject", "catalog"),
                     "Q9999": ("reject", "catalog")}


V3 = Symbolic()


def test_short_words_do_not_match_inside_longer_words():
    # "mi" appears inside "admission"; it must not support a heart attack.
    assert verdicts(V3, "Seen on admission. Family is here.", "I219")["I219"] == ("reject", "evidence")
    assert verdicts(V3, "Admitted with acute MI.", "I219")["I219"][0] == "accept"


def test_negation_covers_only_its_own_list():
    text = "Patient denies chest pain, cough, or fever but has pneumonia."
    found = verdicts(V3, text, "R079", "R509", "J189")
    assert found["R079"] == found["R509"] == ("reject", "negation")
    assert found["J189"][0] == "accept"


def test_condition_affirmed_elsewhere_is_not_negated():
    text = "Denies chest pain at home.\nHospital course: Developed chest pain on day 2."
    assert verdicts(V3, text, "R079")["R079"][0] == "accept"


def test_negation_after_the_condition():
    assert verdicts(V3, "Pneumonia was ruled out.", "J189")["J189"] == ("reject", "negation")


def test_past_acute_condition_is_historical():
    text = "Past Medical History:\nPneumonia 2 years ago\nHospital Course:\nKnee pain improved."
    assert verdicts(V3, text, "J189")["J189"] == ("reject", "history")


def test_past_condition_treated_now_is_not_historical():
    text = "Past Medical History:\nPneumonia\nHospital Course:\nTreated for pneumonia."
    assert verdicts(V3, text, "J189")["J189"][0] == "accept"


def test_chronic_condition_in_past_history_is_kept():
    text = "Past Medical History:\nType 2 diabetes, hypertension\nHospital Course:\nStable."
    found = verdicts(V3, text, "E119", "I10")
    assert found["E119"][0] == found["I10"][0] == "accept"


def test_family_history_is_not_evidence():
    text = "Family History:\nMother had pneumonia.\nHospital Course:\nKnee pain."
    assert verdicts(V3, text, "J189")["J189"][0] == "reject"


def test_official_synonyms_count_as_evidence():
    # The Alphabetic Index sends "heart failure, congestive" to I50.9.
    assert verdicts(V3, "Admitted with CHF exacerbation.", "I509")["I509"][0] == "accept"


def test_everyday_words_are_not_read_as_diseases():
    text = "Mr. Doe and Ms. Doe were seen as planned. PE: normal. Saturation 95% on RA."
    found = verdicts(V3, text, "I340", "G35", "I350", "I2699", "M069")
    assert {layer for _, layer in found.values()} == {"evidence"}


def test_category_wording_supports_a_detailed_code():
    assert verdicts(V3, "Poorly controlled type 2 diabetes.", "E1165")["E1165"][0] == "accept"


def test_administrative_codes_need_no_wording():
    # Z68.41 is a body mass index band; notes give the number, not the title.
    assert verdicts(V3, "Knee pain.", "Z6841", "Y929") == {
        "Z6841": ("accept", "none"), "Y929": ("accept", "none")}


def test_excludes1_keeps_the_better_supported_code():
    text = "Type 2 diabetes. On metformin for type 2 diabetes. Chart lists type 1 diabetes."
    found = verdicts(V3, text, "E119", "E109")
    assert found["E119"][0] == "accept" and found["E109"] == ("reject", "excludes1")


@dataclass
class FakeClient:
    content: str = "{}"
    error: bool = False

    def digest(self, model):
        return "d"

    def chat(self, model, system, user, schema):
        if self.error:
            raise ModelTimeout("slow")
        return Reply(self.content, True, 1, 1)


def _reply(*rows):
    return json.dumps({"decisions": [
        {"code": c, "supported": s, "quote": q} for c, s, q in rows]})


def test_llm_quote_must_appear_in_the_chart():
    text = "Admitted with  community acquired\npneumonia. Has hypertension."
    client = FakeClient(_reply(
        ("J18.9", True, "Community acquired pneumonia"), ("I10", True, "high blood pressure"),
        ("N179", False, "")))
    found = verdicts(LlmVerifier("m", client), text, "J189", "I10", "N179")
    assert found["J189"] == ("accept", "none")
    assert found["I10"] == ("reject", "quote") and found["N179"] == ("reject", "llm")


@pytest.mark.parametrize("client", [
    FakeClient(_reply(("J189", True, "pneumonia"))), FakeClient("broken"), FakeClient(error=True)])
def test_codes_without_a_usable_reply_are_missing(client):
    found = verdicts(LlmVerifier("m", client), "Has pneumonia.", "J189", "I10")
    assert found["I10"][0] == "missing"


def test_combined_rejects_when_either_part_rejects():
    def fixed(*values):
        class Fixed:
            def verify(self, chart, codes):
                return [Decision(c, v, "x") for c, v in zip(codes, values)]
        return Fixed()
    combined = Combined(fixed("accept", "reject", "accept", "reject"),
                        fixed("accept", "accept", "missing", "missing"))
    result = combined.verify(chart(), ["A", "B", "C", "D"])
    assert [d.verdict for d in result] == ["accept", "reject", "missing", "reject"]


def test_quote_match_scores_words_found_in_runs_of_three():
    from study.verify.llm import quote_match

    record = "patient has type 2 diabetes with neuropathy and stable angina on aspirin"
    assert quote_match("type 2 diabetes with neuropathy", record) == 1.0
    assert quote_match("type 2 diabetes ... stable angina on", record) == 1.0
    assert quote_match("type 2 diabetes and gout", record) == 0.6
    assert quote_match("diabetes angina", record) == 0.0
    assert quote_match("", record) == 0.0


def test_llm_decisions_keep_the_quote_score_for_tuning():
    from study.verify.base import Decision

    assert Decision("I10", "accept", score=1.0).score == 1.0
    assert Decision("I10", "accept").score is None


def test_a_quote_with_seventy_percent_of_its_words_in_runs_is_enough():
    from study.verify.llm import LlmVerifier

    record = "a b c d e f g"
    enough = {"supported": True, "quote": "a b c d e f g x y z"}  # 7 of 10 words
    short = {"supported": True, "quote": "a b c d e f x y z"}  # 6 of 9 words
    assert LlmVerifier._decide("I10", enough, record).verdict == "accept"
    assert LlmVerifier._decide("I10", short, record).layer == "quote"
