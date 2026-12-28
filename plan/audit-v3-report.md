# RIGOR-9 audit, manuscript v3 (Standard depth)

**Date:** 2026-12-28. **Auditor:** AI assistant. **State:** not ready to submit; author items are open.

| Layer | Verdict | Evidence or action |
|---|---|---|
| L0 Claims | Pass | Title and abstract match `results.json`; "natural error" is defined as disagreement in the abstract and Methods |
| L1 Gap | Flag S2 | "First study" claim is hedged, but PeerJ cs-4079 has been read only as an abstract and the literature search must be repeated |
| L2 Validity | Flag S2 | No independent review of natural errors. Answered in writing: tipping point (34%), category analysis, first limitation |
| L2.2 | Pass | Judge-model confound for V4 and V5 disclosed in Methods, Results, Figure 1, and Limitations |
| L3 Numbers | Pass | All results come from generated files. H1 and H2 were recomputed with separate code. Unmatched items are section numbers and percentages of counts in the same row |
| L4 Plan | Pass | Every planned analysis is reported. Class-by-class gaps are labeled post hoc |
| L4.3 Checklist | Pending S2 | CREMLS not yet completed |
| L5 Readability | Fix S3 | ICD-10-CM spelled out; "LLM" removed from the figure; "record" used throughout |
| L6.1 Citations | Pass | 17 of 17 valid, see `citation-audit-v3.md` |
| L6.3 Statements | Flag S1 | Data use agreements confirmed by the author 2026-12-28. Funding, conflicts, contributions, and responsibility statement confirmed 2026-12-28. Author stated 2026-12-28 that no separate review was sought; the paper says so. Open S2: a written determination is advised before submission (`irb-request-draft.md`). Code link not public yet |
| L6.3 Withdrawn results | Flag S1 | Kept out of the manuscript by author decision; disclosed in the arXiv comments field and the cover letter (`submission-notes.md`), which the author must approve |
| L7 Blind review | Pending | Run after the author's edits |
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
