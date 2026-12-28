# RIGOR-9 audit, manuscript v3 (Standard depth)

**Date:** 2026-12-28. **Auditor:** AI assistant. **State:** not ready to submit; author items are open.

| Layer | Verdict | Evidence or action |
|---|---|---|
| L0 Claims | Pass | Title and abstract match `results.json`; "natural error" is defined as disagreement in the abstract and Methods |
| L1 Gap | Pass | Literature search repeated 2026-12-28 (plan/literature-search-v2.md); "first study" claim stands. PeerJ cs-4079 read in full: no inserted-error test |
| L2 Validity | Flag S2 | No independent review of natural errors. Answered in writing: tipping point (34%), category analysis, first limitation |
| L2.2 | Pass | Judge-model confound for V4 and V5 disclosed in Methods, Results, Figure 1, and Limitations |
| L3 Numbers | Pass | All results come from generated files. H1 and H2 were recomputed with separate code. Unmatched items are section numbers and percentages of counts in the same row |
| L4 Plan | Pass | Every planned analysis is reported. Class-by-class gaps are labeled post hoc |
| L4.3 Checklist | Pass | plan/cremls-checklist.md, 37 items |
| L5 Readability | Fix S3 | ICD-10-CM spelled out; "LLM" removed from the figure; "record" used throughout |
| L6.1 Citations | Pass | 20 of 20 valid, see `citation-audit-v3.md` |
| L6.3 Statements | Flag S1 | Data use agreements confirmed by the author 2026-12-28. Funding, conflicts, contributions, and responsibility statement confirmed 2026-12-28. Author stated 2026-12-28 that no separate review was sought; the paper says so. Open S2: a written determination is advised before submission (`irb-request-draft.md`). Code link not public yet |
| L6.3 Withdrawn results | Flag S1 | Kept out of the manuscript by author decision; disclosed in the arXiv comments field and the cover letter (`submission-notes.md`), which the author must approve |
| L7 Blind review | Done | Recommendation C (revise and re-review). 1 S1 and 11 S2; see below |
| L8 Production | Pass | 0 errors, 0 undefined references |

## Planned analyses and where they appear
| Plan item | Location |
|---|---|
| H1, H2 | Table 4, Sections 3.2 and 3.4 |
| 5.1 Rates by verifier and class | Figure 1, Tables S1 and S2 |
| 5.2 H1 for V4 and V5 | Table 4 |
| 5.3 Precision, recall, F1 | Tables S3 and S4 |
| 5.4 Rule behind each rejection; codes read per error | Tables S5 and S6; Section 3.5 |
| 5.5 Patient groups | Tables S7 and S8 |
| 5.6 PLM-ICD | Table S4 |
| 6.1 to 6.3 Sensitivity analyses | Sections 3.3 and 3.4 |
| 6.4 AI-judged codes (pilot) | Section 2.8, item 4 (added in this round: Fix, S2) |

## Reviews of 2026-12-28 and what was done
Author approved the claim changes on 2026-12-28 and kept 14.7 points as the main finding. All planned numbers are unchanged. New numbers come from `study/post_hoc.py` and `study/recheck.py` and are labeled post hoc.

| Finding | Severity | Action |
|---|---|---|
| Headline covered valid codes only; including invalid codes reverses it | S1 | Stated in the abstract, results, table 4, discussion, and conclusions |
| 31 of 100 historical insertions may be correct codes | S1 | Disclosed; analysis without them added; claim about historical codes withdrawn |
| One mention labeled per condition; wording search incomplete | S2 | Method text corrected; 511 inserted codes checked again (120 doubtful); analysis added |
| H2 differs by generator | S2 | Reported by generator; confounding with the judge stated |
| Fragility, class dependence, pilot reversal | S2 | Results, table S9, and limitations |
| Mention rule, quote rule, basic rules, truncation length, nonexistent class misdescribed | S2 | Method text corrected |
| 5-point margin unjustified; H2 P value missing | S2 | Stated as our judgment; P value added |
| No basis given for no separate IRB review | S2 | Open: author decision |
| Class contrasts use different sets of records | S3 | Checked: same-record contrasts differ by at most 1.4 points |
| 18 of 574 mentions got no usable label in the second search | S3 | Recorded here only |
| Small print in tables S1, S2, S7, S8 | S3 | Open |
