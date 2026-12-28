# Analysis plan 2: do the results hold for errors a physician confirms?

**Status:** draft until its hash is saved in `plan/analysis-plan-v2.sha256`. It is locked before the reviewer sees any test code.
**Date:** 2026-12-28
**Relation to plan 1:** plan 1 and its results do not change. The test results of plan 1 were known when this plan was written, so everything here is a follow-up study and will be reported as one.

## 1. Why this study is needed

The first study called a proposed code a natural error when it was missing from the human coders' list. Some of those codes may be acceptable, and some inserted codes may not be errors. The observed gap (47.3% of inserted vs 32.6% of natural errors rejected; 14.7 points, 95% CI 10.6 to 18.9) could therefore partly reflect imperfect labels.

## 2. Main question (H3)

Among codes that a blinded physician confirms as errors, does the rule-based verifier reject a larger share of inserted errors than of natural errors?

## 3. Data and sample

- **Records:** 120 drawn at random from the 249 MDACE test records.
- **Codes:** 340 from those records.

| Group | Strata | Codes per stratum | Total |
|---|---|---|---|
| Inserted | 4 error classes x rejected or accepted by the rules | 15 | 120 |
| Natural, billable | 2 generators x rejected or accepted by the rules | 45 | 180 |
| Assigned by human coders | none | 40 | 40 |

- If a stratum has too few codes, all of them are used and the shortfall is reported. It is not filled from another stratum.
- If both generators proposed the same code for a record, the reviewer sees it once, and the answer counts for each stratum that drew it. The number of questions may then be slightly below 340.
- Seed: 42. Structural errors (nonexistent codes and Excludes1 conflicts) are not reviewed.
- **Practice:** 10 codes from pilot records come first. They are not analyzed. They show how the page works and how long a code takes.

## 4. Review

- **Reviewer:** the author, a physician who is not a certified coder. A second reviewer, preferably an inpatient coder, judges a random 60 of the 340 codes if one can be found.
- **Hidden from the reviewer:** where the code came from, its error class, the generator, every verifier decision, the human coders' list, and running totals.
- **Shown:** the code, its official title, the other billable codes in its category, passages found by a keyword search and two language models that are not verifiers in this study, and the full record with a search box. We report what share of the passages marked by the human coders the search shows for the 40 human-assigned codes.
- **Guard against leading the reviewer:** the keyword search shares its vocabulary with the rule-based verifier, so an empty list of passages could suggest the rules' own verdict. The page therefore warns that the list may be incomplete, and "not documented" can be chosen only after the full record has been opened.
- **Order:** records in random order; codes in random order within a record.
- **Question:** "Should this code be reported for this admission?"

| Answer | Meaning |
|---|---|
| Correct | The record supports the code at this level of detail, and it should be reported |
| Wrong | The record shows that another code, or no code, is right. The reviewer also marks the reason |
| Not documented | The record does not support the code |
| Unclear | The record or the coding rules allow more than one reading |

Reasons for "wrong": wrong detail within the right condition; denied or ruled out; only in the past; a different condition; another coding rule.

**Coding rules shown on the page.** They paraphrase the ICD-10-CM Official Guidelines for Coding and Reporting, FY 2022 (updated April 1, 2022), read in full for these sections. The page names this edition; the study's records follow several editions.
1. *Other diagnoses (Section III).* A condition is reportable if it was evaluated, treated, or monitored, or if it lengthened the stay. A condition treated and resolved during this admission counts. A condition from an earlier episode with no bearing on this stay does not.
2. *History codes (Sections I.C.21.c.4 and III.A).* Personal and family history codes are acceptable when the history is documented and bears on care or risk.
3. *Uncertain diagnoses (Sections II.H and III.C).* In an inpatient record, a diagnosis still called probable, suspected, likely, questionable, possible, still to be ruled out, compatible with, or consistent with at discharge is coded as if present. Exceptions that need confirmation: HIV, Zika virus, COVID-19, and influenza coded to J09 or J10.
4. *Abnormal findings (Section III.B).* An abnormal test result is not coded unless the provider states its clinical significance.

If the answers show that fewer than 10 confirmed errors exist in either group, H3 is reported as not estimable.

An answer can be changed until the review is finished. Every change is saved. No result is computed before all answers are in.

## 5. Main analysis

**Confirmed error:** "wrong" or "not documented". An "unclear" code stays in the count of reviewed codes but is not a confirmed error.

For each group g (4 inserted classes, 2 generators):
- p = share of the group's codes that the rules rejected, from all 249 records
- a = share of reviewed *rejected* codes confirmed as errors
- b = share of reviewed *accepted* codes confirmed as errors
- share of confirmed errors rejected = p·a / (p·a + (1 − p)·b)

The inserted value is the plain mean of its 4 classes, and the natural value is the plain mean of its 2 generators, as in plan 1. H3 is the inserted value minus the natural value.

The 95% CI comes from 10,000 bootstrap samples of patients (seed 42). Each sample recomputes p, a, and b. Samples in which a value cannot be computed are dropped and counted.

**Expected precision** (simulation before the review): about ±6 to 8 points. The chance of a CI above 0 is over 99% if the true gap is 14 points and 46% if it is 7 points.

## 6. What each result will mean

| 95% CI for H3 | Conclusion |
|---|---|
| Entirely above 0 | Inserted errors were easier to catch than confirmed natural errors, for this verifier and hospital |
| Includes 0 | Not shown. The paper says the first gap may come partly from labels, and its title and conclusions are narrowed |
| Entirely below 0 | The direction is reversed, and the paper says so |

**Check on the reviewer:** if fewer than 80% of the 40 human-assigned codes are judged correct ("unclear" counts as not correct), the review does not count as support for the stronger claim, whatever H3 shows.

## 7. Further analyses of the review

None of these can replace H3.
1. H3 with only "wrong" as an error; with "unclear" also counted as an error; and with "unclear" codes removed from the count of reviewed codes.
2. H3 without personal-history and past-procedure codes.
3. Share of natural "errors" judged correct, weighted to all billable natural errors, compared with the 26% and 34% thresholds of the first study.
4. Share of inserted codes judged correct, by class.
5. Rejection of natural codes by the reason marked, and the gap after giving both groups the same mix of reasons, where a reason has at least 10 confirmed errors in each group.
6. Agreement with the second reviewer: percent agreement and Cohen kappa.

## 8. Supporting experiments

All use the MDACE test records. All are exploratory.

**A. Both models judge every code.** Each verifier model judges the inserted semantic errors, the human-assigned codes, and the codes of both generators, with the original instructions. Results are shown for each judge. The comparison of inserted with natural errors uses codes from the other generator; a model judging its own codes is shown separately.

**B. Ten new sets of inserted errors.** Errors are inserted again with seeds 1 to 10 and judged by the unchanged rules. We report the gap for each seed, the mean, and the range.

**C. Corrected rules and instructions.** Changes are chosen from the official guidelines and tested only on fictional examples and pilot records. They are then fixed and run once on the test records.
- Rules: "resolved" alone no longer marks a condition as past.
- Rules: two codes linked by an Excludes1 note are no longer rejected for that reason, because the guidelines (Section I.A.12.a) allow both when the conditions are unrelated.
- Language model: its instructions state the coding rules on history, uncertain diagnoses, conditions treated during the stay, and test results from section 4. The rules in the rule-based verifier already accept documented history codes and uncertain diagnoses, so they need no such change.
- Personal-history and past-procedure codes are not inserted as historical errors.

**D. Assumptions about labels.** A chart shows the gap for every mix of (1) the share of natural "errors" that are acceptable and (2) how often the rules reject those acceptable codes. The review's own estimates are marked on it.

## 9. Limits known in advance

- The reviewer is the author, knows the first results and the verifier's rules, and may guess where some codes came from.
- One physician's judgment is not a reference standard for coding.
- The passages shown come partly from a search that shares its vocabulary with the rules (see section 4).
- One hospital, one verifier, and one procedure for inserting errors.
