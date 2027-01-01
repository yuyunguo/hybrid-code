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

## Round 2 (2026-12-28, evening): follow-up study (analysis plan 2 with amendments 1 and 2)

**State: not ready to circulate. Four author items are open (S1); two model runs are unfinished.**

What changed: the two outside coders' review (60 codes) is reported in Methods, Results, Table 5, and Figure 2; ten new sets of inserted errors in Results and Table 6; the supporting experiments (both models as judges; corrected rules and instructions) are written with their numbers pending; the title, abstract, principal findings, first and fifth limitations, and conclusions are narrowed as amendments 1 and 2 preset; the AI-use statement, data availability, acknowledgments, and ethics name the follow-up study. Two references were added and verified (`citation-audit-v3.md`, round 2). Every new number comes from `study/paper_coders.py` and `study/paper_plan2.py`, which read `study_data/results/plan2/*.json|csv` and the decision files; nothing is typed by hand.

| Layer | Verdict | Evidence or action |
|---|---|---|
| L0 Claims | Pass, pending author | Title now says "disagreements with human coders" instead of "naturally occurring errors" (amendment 1). Abstract conclusions: "the labels remain unconfirmed". Author to approve the title |
| L2 Validity | Flag S2, reduced | Natural errors were reviewed: combined, 7.3% judged acceptable (95% CI 0 to 19.8), 58.5% confirmed as errors, 34.2% unclear. The 80% check on human-assigned codes was not met (3 of 7) and is reported; the coders' judgments are therefore not treated as a reference standard. First limitation rewritten |
| L3 Numbers | Pass | Mechanical audit: 10 unmatched decimals, all of the known benign classes (version 1.4; cohort-table percentages computed from the row; one cited paper's 61.8). New acronyms HIV, COVID-19, GLM defined at first use (Fix, S3) |
| L4 Plan | Pass | Plan 2 and amendments 1 and 2 reported in full: agreement (analysis 1), natural errors (2), inserted (3), human-assigned (4), reasons (5); H3 not tested, and the paper says why. Deviations are dated and described in Methods. Seeds (experiment B) reported; A and C pending their runs |
| L6.1 Citations | Pass | 22 of 22 valid |
| L6.3 Statements | Flag S1 | Four `\pending{}` items must be completed by the author before circulation: coders' credentials and compensation; the agreement under which the coders could read MIMIC-III records; whether to name the coders; confirmation of the revised AI-use statement (it now names GLM through OpenCode) |
| L6.3 Unfinished runs | Flag S1 | Crossed and corrected experiments show red `\pending{}` macros until `logs/finish_plan2.sh` completes; the builder refuses incomplete files. Interpretive sentences for A and C are deliberately absent until the numbers exist |
| L7 Blind review | Not redone | To be repeated before submission (Full depth) |
| L8 Production | Pass | 0 errors, 0 undefined references or macros; 24 pages |

Findings of this round and actions:

| Finding | Severity | Action |
|---|---|---|
| Label chart first used a mixture model under which acceptable codes could never erase a positive gap; the paper's tipping point uses the dilution model | S1 (caught before any number was printed) | `label_gap` rewritten to the paper's definition; a test now checks that the gap is 0 at `tipping_point` |
| Chart drew the coders' own estimates on the zero line, where they read as data points | S2 | Moved to ticks under the axis; legend names both reference lines |
| Review's check on human-assigned codes (80% of 40) could not be applied to 7 codes | S2 | Count reported with the sentence that it would not have been met; carried into the first limitation |
| Coder-alone intervals for the share judged correct reach 26.9% and 30.0%, above the 26% fragile share | S2 | Stated in Results; the combined estimate is the one the paper relies on, and the text says so |
| Ten seeds: smallest gap 14.5 points, below the main 14.7 | S3 | Text says "close to", not "at least" |
| "Both coders", "combined judgment", "judged together" used as variants | S3 | Defined once in Methods ("Both coders" in the table means ...); clarity review pending |

### Clarity gate (Section 15), run 2026-12-28 evening on the revised sections

Reviewer: `clarity-reviewer` subagent, read-only. Verdict as compiled: FAIL on one S1 (the Supporting-Experiments results are placeholder macros until the two runs finish; by design and logged above); the coder-review content passes the one-read test after fixes. All findings and actions:

| # | Finding | Severity | Action taken |
|---|---|---|---|
| 1 | Supporting-experiments results are placeholders; limitation 5 points to them | S1 | Open until `logs/finish_plan2.sh` finishes; interpretive sentences withheld |
| 2 | Four surface forms for one concept ("judged together", "combined judgment", "both coders", "combined") | S2 | One term, "combined answers", defined once in Methods and at first use in the abstract; table column renamed "Combined"; "judged together" removed everywhere |
| 3 | Abstract introduced the review without its purpose | S2 | "to estimate how many natural errors were acceptable codes" added |
| 4 | Author-as-reviewer had to be inferred | S2 | "The plan named the author, a physician, as reviewer" |
| 5 | 80% check never stated in Methods; shrink from 340 to 60 uncounted among the amendments | S2 | Both tests stated where the plan is described; amendments listed as three changes including the shrink |
| 6 | Sampling frame and weighting population unstated; "billable" vs "all" natural errors | S2 | Frame stated (strata, 15/45/40, 340 from 120; drawn 337 from 111, as generated macros); "valid natural errors" used throughout; Results and caption say "all valid natural errors" |
| 7 | "Close to the main analysis" shaped belief more than the numbers support | S2 | Now: range 14.5 to 18.9, mean 16.9; "the 14.7 points of the main analysis fall within this range, near its low end"; conclusions give the range |
| 8 | Wrong antecedent for "the intervals" | S2 | "the upper limits of their CIs for the share judged correct ... so the review cannot rule out a share large enough to make the H1 interval include 0" |
| 9 | Four `\pending{}` author items | S1 | Open; listed for the author |
| 10 | Title: double "With", misparsing | S3 | "Inserted Errors Versus Disagreements With Human Coders in Testing Safety Checks for AI-Assisted Medical Coding" |
| 11 | Abstract conclusions repeated "small"; "often disagreed" sat oddly beside 78% | S3 | Rewritten with the unclear share |
| 12 | Seed 42 used for two draws; main insertion seed revealed late | S3 | "the study's fixed random seed" / "in place of the study's seed" |
| 13 | "Three experiments" followed by four blocks; results in a different order with no framing | S3 | "three exploratory experiments and one display"; results reordered to the Methods' order with a framing sentence |
| 14 | "human-assigned codes" never linked to "reference codes" | S3 | Linked at first use |
| 15 | "fade" as a new synonym; ambiguous "which" | S3 | Thresholds named with macros and the figure; "a difference that may come partly from mislabeled natural errors" |
| 16 | Bare "coders" after a paragraph where it meant the reviewers | S3 | "human coders miss acceptable codes" |
| 17 | "not well checked" conflated a weak and a failed check; "certified coders" introduced once; 80% bar at n=7 is a coin flip for a true-80% reviewer | S2 | Results: "too few to test the coders' accuracy either way"; limitation: "included no check of how well the coders read the records"; closing sentence no longer presumes certification |
| 18 | Figure caption: "rate named"; assumption clause seemed to cover one line; "own" reused | S3 | Caption rewritten |
| 19 | "as rarely as" vs "as often as" | S3 | Unified on "as often as" (abstract and results) |
| 20 | "Qwen 3.8" may read as a version number | S3 | Author to confirm the model's name; left as the pilot section has it |
| 21 | "every inserted code was valid" untrue of structural errors | S3 | "every inserted semantic error was a valid code" |
| 22 | Review results opened on statistics with no role statement | S3 | Opening sentence added |

**Author decisions, 2026-12-28 evening:** the two coders are Certified Inpatient Coders (CIC, American Academy of Professional Coders; the credential's name checked against AAPC's own pages) and asked not to be named. Methods, abstract, table caption, discussion, and acknowledgments now say so; the credentials `\pending{}` is closed. Open S1 statements for the author: the agreement under which the coders could read MIMIC-III records (ethics), and the public code link. Whether the coders were compensated is not stated in the paper; if they were paid, the author should say so in the Funding statement.

**Author decision, 2026-12-28 evening:** the coders were not paid; the acknowledgments now say so. The only open S1 author statements are the coders' MIMIC-III data-access agreement and the public code link.

### Round 3 (2026-12-28, night): weaknesses named by the question "is the work rigorous enough?" and what was done

| Weakness | Action |
|---|---|
| The combination rule (differing code = unclear) was chosen after agreement was seen | Sensitivity analysis added (Table 6): if every differing code was acceptable, 36.6% (95%% CI 18.3 to 55.5) of natural errors are acceptable and the H1 difference is gone ($-$1.9 points); if they were errors, the rule used holds (7.3%, 12.4 points). Stated in the abstract, Results, and the first limitation as the strongest reason the labels stay unconfirmed |
| Plan 2 promised to report the evidence search's recall on human-assigned codes; not reported | Generated and stated: 10 of 10 marked spans shown on 7 codes (`study.coder_run recall`, `recall.json`) |
| Plan 2's own limitation (keyword search shares vocabulary with the verifier) omitted | Stated in Methods (with the warning the coders saw) and the first limitation |
| "Qwen 3.8" name and size unchecked | Checked on the serving workstation: a distinct model from qwen3.5:27b (27.3B parameters, renderer qwen3.8); sizes added: Qwen 3.8 (27B), Llama 3.1 (8B) |
| Ten seeds could be read as testing the insertion procedure | Methods and limitation 3 now say the classes and labeled mentions stayed the same; only the random choice changed |
| CREMLS checklist not updated for the follow-up study | Updated (round 2 section); one open item: coders' data-access agreement |

Mechanical audit after this round: 10 unmatched decimals (unchanged benign set), 0 undefined acronyms, 0 banned words; 0 LaTeX errors.

### L7 Blind review, second run (2026-12-28 night), on the macro-expanded text

Reviewer: a general subagent with no prior involvement, instructed to write the harshest competent methodological review. Recommendation: **major revision.** 14 major and 13 minor findings. Triage:

**Fixed in this round (claim-neutral):**

| Finding | Action |
|---|---|
| Methods' strata sentence read as 190 codes, not 340 | Rewritten: 15 per class per verdict (30 a class), 45 per generator per verdict (90 a generator), plus 40 |
| "Every code either coder called not documented was called so by both" was false | Corrected with generated counts: Coder 1 called 16 not documented, all also by Coder 2; Coder 2 called 19 |
| "No verifier raised $F_1$ above 0.25" contradicted the supplement (0.251) | "The highest $F_1$ was 0.25 (gpt-oss with the rule-based verifier)" |
| Abstract omitted the historical class | Added |
| Seeds framed as "similar overstatement" | Abstract and Methods now say what the seeds vary and do not; caption says point estimates without intervals |
| Corrected rules: selection made after the results; crossed verdicts reused or rerun unstated | Both stated; experiment labeled exploratory |
| Plan hashes not printed | First 16 digits of the four plan hashes printed in Data Availability (all match their seals) |
| Tipping point rests on one false-alarm rate | Reference-code rejection (10.4%) reported beside proposed-correct rejection (3.9%); tipping point under it: 40% |
| 3 of 7 called "no check" | "Had it applied, it would have failed" |
| Four-answer breakdown for human-assigned codes missing | Table 5 rows added |
| Number of records behind the 60 codes | Stated (50) |
| "Combined" conflates disagreement on type and on status | Methods: a wrong-against-not-documented disagreement cannot affect the share judged acceptable |
| About 30 subgroup comparisons, one non-overlap expected by chance | Stated |
| Abstract 580 words against JMIR's 250 | Rewritten to about 250 words; long version kept as `abstract_long.tex` (not compiled) |

**The abstract now also carries the leave-two-classes-out estimate (−3.5 points), the reviewer's first major point.** This is a claim-emphasis change and needs the author's approval (see below).

**Open, for the author (claims, new analyses, or compliance):**

| # | Finding | Options |
|---|---|---|
| 1 | Three of four inserted classes are built by the verifier's own rejection criteria; the −3.5 without them sits in a post hoc table | Approve the abstract sentence now present; consider promoting it to the Conclusions too |
| 2 | Natural errors were never classified, so inserted vs natural confounds origin with class mix | Have coders classify natural errors (all 2,599, or a sample) into the four classes plus other; report within-class differences. The strongest scientific fix; needs coder time |
| 3 | Review too small; 3 of 7 human-assigned codes correct | Complete the 337-code draw with the two coders and a consensus stage, or add a third coder for the 13 disputes (workbook ready, `coder_run third`); requires amendment 3 |
| 4 | Blinding: passages from the verifier's own vocabulary; report the 16 not-documented codes by verifier decision | A descriptive cross-tab of coder answer by source and verifier decision was excluded by amendment 1 as too few for estimation; the author may amend to show it descriptively |
| 5 | Phi-4 labels never validated against annotator spans; doubtful-rate denominators by class | New analysis; recommended |
| 6 | H2 "a foregone conclusion"; report on valid codes; per-judge decomposition | Valid-code H2 is computable from saved results; per-judge arrives with the crossed run |
| 7 | PLM-ICD result buried | Author's emphasis decision |
| 8 | Ethics: coders' data access; file transfer and deletion; IRB determination | Author; compliance |
| 9 | Repository public; independent review of AI-written code; pinned model digests | Author |

**Author decision, 2026-12-28 night:** the two coders are credentialed as the author is (PhysioNet credentialing and the MIMIC-III data use agreement). The ethics statement now says so; the data-access S1 is closed. One small statement remains open there: whether the coders deleted the records file after the review.

### Runs finished (2026-12-29 06:45); all plan 2 numbers are in the manuscript

Crossed (experiment A): Gemma 3 rejected 70.2% of inserted errors, 23.6% of gpt-oss's natural errors, 30.8% of its own; gpt-oss 85.0%, 62.2%, 55.7%. Both inserted-minus-natural differences are positive for both judges and for own and other codes. Corrected (experiment C, same lists without the 31 personal-history inserts): rules 18.3 points as tested against 19.4 corrected; language model 27.5 against 25.7; each corrected verifier rejected slightly fewer correct codes (3.9 to 3.4; 9.6 to 8.1). Interpretation for the Discussion awaits the author's approval; Results carry descriptive sentences only. The crossed and corrected tables are now saved as CSVs (`paper_crossed.csv`, `paper_corrected.csv`) so the mechanical audit can check every number: 8 and 6 unmatched decimals remain, all of the known benign classes. The finalizer rebuilt the paper automatically; the reseed step was not rerun because the MIMIC-III server was off, and the ten seeds of 2026-12-28 are kept (same inputs, deterministic).
--- L6.3 author decisions:
Approved 2026-12-29: the interpretive sentence on the crossed experiment (fifth limitation). The sentence on the corrected experiment is not yet approved and is absent.
Approved 2026-12-29: the abstract keeps the leave-two-classes-out estimate (−3.5 points) beside the main 14.7 points. Not yet approved: promoting it to the Conclusions.
**Author decision, 2026-12-29:** both coders deleted the records file after the review. Ethics statement completed; the only remaining red text in the PDF is the repository-link note.

### Third coder (2026-12-31)

Amendment 3 (two of three decide) was approved by the author and sealed (`aa362989e756f795...`) before the file was opened. The file proved to be the full 60-code workbook, not the 13-code one; a dated note records this before any answer was read. Results: the third coder settled 9 of the 13 disputes (4 three-way splits); with three coders, 20 of 29 natural errors confirmed, 5 judged acceptable, 4 unclear; weighted acceptable share 19.5% (95% CI 4.8 to 35.6), unclear 17.1% (3.3 to 33.1); the H1 difference at that share 7.7 points ($-$1.2 to 13.3). The third coder alone: 5 acceptable, 3 unclear, 23 of 24 inserted errors confirmed, 3 of 7 human-assigned codes correct; agreement with Coder 1: 80.0%, kappa 0.68; with Coder 2: 88.3%, kappa 0.83 (error status: 85.0%, kappa 0.52; 96.7%, kappa 0.91). Methods and Results carry the preset descriptive reporting (Table 7, a row of Table 6). The interpretation for the abstract and the first limitation is put to the author before it is written.

**Author decisions, 2026-12-31:** the first limitation now states that the review suggests the difference may come partly from the labels and cannot show that it does not; the abstract carries the three-coder result (19.5% acceptable, 95% CI 4.8 to 35.6; difference at that share 7.7 points, −1.2 to 13.3) and is 253 words with the headings; the principal findings and conclusions match; Figure 2 marks the three-coder estimate. Open statements for the author: confirm that the third coder deleted the records file; the public repository link.
**Author decision, 2026-12-31:** the third coder confirmed deleting the records file. The ethics statement is complete for all three coders; the only red text left is the repository-link note.
Approved 2026-12-31: the interpretive sentence on the corrected experiment (Principal Findings).

---

# RIGOR-9 audit: manuscript v3 with the follow-up study, round 4 (2025-12-31), Full depth

Framework version: 1.1. Depth: Full. Venue: JMIR AI, Original Paper. Modules: 8.2 (LLM and AI-system evaluation).
Packet: `body.txt` hash `26fcdc4f3f368fc2...`, `supp.txt` hash `7d639b92e9488278...` at freeze; the manuscript changed during the round as fixes were applied, and the mechanical checks were rerun on the final text. Artifacts: `audit-v3-claims.md` (L0), `audit-v3-plan-mapping.md` (L4.1), `audit-v3-review-synthesis.md` (L7), `citation-audit-v3.md` (L6.1), `cremls-checklist.md` (L4.3).

## Readiness
Open S1: 1 (the repository URL returns 404). Open S2: 3 needing new data or an author decision (classify natural errors by type; enlarge or repeat the review; rebuild the insertion), 1 fixed pending the author's approval (F3), 1 compliance statement (F7). Open S3: 6 (F5, F6, F8, F9, and two optional analyses). Readout: C (revise and re-review) by the framework's table, because open S2 items need new analysis; the reviewers' own recommendation was C. Submission criterion met: **no**, until F1 is closed; every other S2 is resolved or answered in writing below.

## Layer summary
| Layer | Pass | Fix | Flag | Pending | NA | Notes |
|---|---|---|---|---|---|---|
| L0 Claims | 7 | 2 | 1 | 0 | 0 | Claim map in `audit-v3-claims.md`; post hoc labels added to the abstract (L0.2); the abstract's "95% CI" is now a true interval (L0.3) |
| L1 Gap | 4 | 0 | 1 | 0 | 0 | Fit with the venue (L1.5) not rechecked against the aims page this round; the earlier search stands (`literature-search-v2.md`) |
| L2 Validity | 2 | 4 | 3 | 0 | 0 | Construct (L2.1), confounding (L2.2), robustness (L2.6): weight formula, stratum table, joint intervals, doubtful-code rates, paired changes; classification of natural errors, the review's size, and the insertion's signals remain flags |
| L3 Numbers | 5 | 0 | 0 | 0 | 0 | 22 headline fields checked by name; 7 and 5 unmatched decimals, all benign (version 1.4; cohort-table percentages computed in-row; one cited paper's figures); no overfull tables |
| L4 Plan and reporting | 4 | 1 | 0 | 0 | 0 | Mapping covers plan 1, plan 2, amendments 1 to 3; venue rules applied (five tables, keywords, no URL in body, sentence-case titles) |
| L5 Readability | 5 | 2 | 0 | 0 | 0 | Acronyms 0 undefined; banned words 0; paragraph logic and captions reread after edits (L5.3, L5.6) |
| L6 Integrity | 4 | 1 | 2 | 0 | 0 | Citations 22 of 22 valid plus the repository entry; self-citation none; restricted data none in the repository; S1: URL 404 |
| L7 Adversarial review | 4 | 0 | 0 | 0 | 0 | Three blind reviewers and a forensic auditor; synthesis in `audit-v3-review-synthesis.md` |
| L8 Production | 4 | 1 | 1 | 0 | 0 | 0 errors, 0 undefined, 0 overfull; all 12 prompts verbatim in the extracted PDF; submission files need Word format and 1200-pixel figures (F9) |
| Module 8.2 | 5 | 1 | 0 | 0 | 0 | Model identifiers, settings, prompts, parse rates, and judge validity stated; reviewer-model digests added |

## Fixes applied
| ID | Check | Severity | Location | Before → after | Evidence |
|---|---|---|---|---|---|
| 1 | L2.3, L0.3 | S2 | Abstract; Results 3.4; Table 4; Discussion | "95% CI −1.2 to 13.3" (a range over the share's interval) → joint bootstrap of rates and share: three coders 7.7 (−2.2 to 14.8), two coders 12.4 (5.9 to 17.6) | `three.json` joint; `coder_review.joint_gap`; test `test_joint_gap_resamples_both_the_rates_and_the_share` |
| 2 | L2.2 | S2 | Methods 2.9; Table S14 | "weighted to all valid natural errors" → the verdict-stratified estimator stated; stratum table added | `three.json` strata; the weights reproduce 19.5% |
| 3 | L4.2, L0.2 | S2 | Abstract; Results 3.4; Discussion | Review estimates presented without a post hoc label in the abstract → "in a post hoc review"; "exploratory" in Results and limitations | Reviewer consensus 7 |
| 4 | L2.6 | S2 | Results 3.3; Discussion | "this problem probably led us to understate it" → doubtful codes were rejected less often in every class; bounded statement | `post_hoc.doubtful`; macros `Doubtful*Rejected` |
| 5 | L2.3 | S2 | Results 3.5, 3.6 | "similar", "did no better", "did not change the result" without intervals → estimates with 95% CIs; paired changes of the corrected verifiers; H2 on valid codes; 96 subgroup comparisons | `paper_corrected.csv`; `HTwoValid*`; `SubgroupComparisons` |
| 6 | L4.1 | S2 | Results 3.4; Table 5 | Reasons for wrong natural errors pooled with inserted codes → reported for natural errors alone | `settled_counts` wrong_reasons per kind |
| 7 | L3.3 | S2 | Table 12 | Caption promised differences the table lacked → difference rows added | `paper_crossed.csv` |
| 8 | L6.6 | S2 | Supplement | Seeds, reviewer-model digests, Ollama version, processor, six prompts, amendment 3's hash were missing → added | Workstation query 2025-12-31 |
| 9 | L8.4 | S2 | Supplement, prompts | Line-break symbols made the extracted text differ from the prompts → symbols removed; 12 of 12 prompts verbatim | Scripted comparison against the extracted PDF |
| 10 | L2.1 | S2 | Methods 2.9; Discussion | Review size, coder bias direction, 3-of-7 interval (15.8% to 75.0%), achieved precision (±15.4) → stated | `CoderThreeHumanCorrect*`, `CoderThreeShareHalfWidth` |
| 11 | L2.1 | S2 | Methods 2.2; Discussion | MDACE described as "recoded" → coded from scratch with the original codes and mappings at hand; three charts double-coded; GEM mappings in the reference → stated | MDACE paper, ACL 2023, sections 3.1 to 3.4 and 8 |
| 12 | L2.1 | S2 | Discussion, second limitation | Negated insertions may rest on "ruled out" wording → stated with the labeler's definition | `study/mentions.py` prompt |
| 13 | L4.4 | S3 | Main text | 10 tables, no keywords, a URL in the body, title-case references, abstract cut to 250 words on a false premise → 5 tables, 8 keywords, repository cited as a reference, sentence case, abstract 281 words (limit 450) | JMIR author instructions, fetched 2025-12-31 |
| 14 | L3.3 | S3 | Results, Methods, captions | Eleven smaller inconsistencies from the forensic audit (unclear ≠ disagreed by one code; F1 "did no better" off by 0.3; a range excluding one group; pilot-record counts; figure captions; "about 30" comparisons) → corrected | `audit-v3-review-synthesis.md` |

## Flags (author decisions)
| ID | Check | Severity | Issue | Options | Recommendation | Decision (author, date) |
|---|---|---|---|---|---|---|
| F1 | L6.3 | S1 | `https://github.com/yuyunguo/hybrid-code` returns 404 | Make the repository public before submission, with code, tests, plans, and no `study_data` | Publish; the plan hashes printed in the paper must match the files | Closed 2027-01-01: public; the URL returns 200; one file per category fetches from the default branch; the five sealed plan files there match their seals and the hashes printed in the paper |
| F2 | L2.2 | S2 | Natural errors were never classified into the inserted classes | (a) have coders classify a sample of natural errors; (b) report the reasons now given and state the confound; (c) nothing | (a) if coder time exists; (b) is in place | Decided by the author 2027-01-01: (b) for this submission; answered in writing: the reasons are reported, the confound is stated in the second limitation and the Discussion |
| F3 | L2.6 | S2 | The sentence inferring an understatement from the doubtful-code analysis is now bounded | Approve the new wording, or restore the old sentence | Approve; the old sentence is contradicted by the rejection rates | Closed 2027-01-01: the author delegated the remaining items; the bounded wording stays |
| F4 | L2.1 | S2 | The review covers 29 natural errors; coders confirmed 3 of 7 reference codes | (a) more codes from the three coders; (b) a further coder without retrieved passages; (c) keep as exploratory | (c) for this submission, with (a) as future work, unless coder time is available | Decided by the author 2027-01-01: (c); the review is reported in brief and labeled exploratory |
| F5 | L3.2 | S3 | The manuscript does not say what the rule-based verifier was tuned against on the 300 MIMIC-IV pilot records | State the target (billing codes, or another reference) | Author to state; not recorded in the repository | Open |
| F6 | L1.5 | S3 | No positioning against the edit sets of encoders and computer-assisted coding | Add two sentences in Comparison With Prior Work | Optional; recommended | Open |
| F7 | L6.3 | S2 | No institutional determination is cited for "no separate review was sought" | Obtain and cite one, or keep the author's statement | Obtain before submission (`irb-request-draft.md`) | Open |
| F8 | L6.6 | S3 | Graphics processor of the workstation not named | Name it in the supplement | Author; the driver query failed | Closed 2027-01-01: NVIDIA RTX A4500, stated in the supplement |
| F9 | L8.5 | S3 | JMIR wants a Word file with tables inline, PNG figures of at most 1200 by 1200 pixels (ours are 1994 by 1183 and 1757 by 1356), and the reporting checklist as a Multimedia Appendix | Convert at submission | Do after F1 and F7 | Closed 2027-01-01: `submission/jmir/` holds `manuscript.docx` (3 tables and 2 figures inline, 23 numbered Vancouver references), the two figures at 1200 pixels wide, `multimedia_appendix_1.docx` (Tables S1 to S17, the review's full account, settings, prompts) and `multimedia_appendix_2.docx` (CREMLS checklist); built by `study/build_docx.py` with tests; cross-references and captions numbered across both documents; no LaTeX residue |
| F10 | L2.2 | S3 | Two optional analyses: rejections resting on "rule out" phrasing; how often the verifier rejected the correct code in Excludes1 conflicts | Run, or leave as future work | Leave; both need new passes over the records | Open |

## Pending
| ID | Dependency | Affected text | Layers to re-run |
|---|---|---|---|
| P1 | Closed 2025-12-31: MDACE protocol read from the paper and stated | Methods 2.2; fourth limitation | L2, L3 done |

## Passed checks (evidence)
- L3.2: 22 headline numbers traced to named fields of `results.json`, `post_hoc.json`, `agreement.json`, `three.json`, `coders.json`; arithmetic identities hold (47.3 − 32.6 = 14.7; the three-coder counts sum to 29; the agreement table sums to 60; 13 disagreements equal 60 minus the diagonal).
- L3.3: the forensic auditor recomputed about 385 intervals, 120 percentages, 50 differences, and 60 count sums; the twelve discrepancies it found are fixed.
- L3.6: Figures 1 and 2 agree with Tables S1, 4, and 5 (pixel-measured by the auditor; the figure functions are tested).
- L4.1: every planned item of plan 1, plan 2, and amendments 1 to 3 is reported or its deviation dated (`audit-v3-plan-mapping.md`).
- L6.1: 22 references and the repository entry valid or primary-sourced (`citation-audit-v3.md`).
- L8.1: 0 errors, 0 undefined references, 0 overfull boxes; 30 pages.
- L8.4: 12 of 12 prompts verbatim in the extracted PDF; 10 identifiers present.
- Module 8.2: model names, sizes, digests, quantization context, temperature, seed, token limits, prompts, parse rates (18 unreadable of 9,212 and 18 of 10,244, verified in `results.json`), and the limits of LLM judges stated.

## Round 5 (2027-01-01): review condensed, as the author decided

The author chose to keep the review but report it briefly. Methods and Results now carry one paragraph each; the full former text, the two review tables, and all disclosures moved verbatim into a supplement section ("Review of the Codes: Methods and Detailed Results"); Figure 2 stays in the main text; the abstract carries one sentence with the acceptable share and its interval and calls the review small and exploratory. Nothing planned was removed (L4.1 holds; every claim of the claim map is still reported). Abstract 237 words; main text from the abstract to the end of the Conclusions 8,717 words, under the venue's 10,000-word recommendation; 0 errors, 0 overfull boxes; mechanical audit unchanged (7 and 5 unmatched decimals, all benign).

## Round 6 (2027-01-01): closing F5 and F8, preparing F1

- F5 closed: the one tuned setting is the mention-coverage threshold (`study/context.py`, `MIN_COVERAGE = 0.5`), chosen on 300 MIMIC-IV development charts as the value that kept the most reference codes while rejecting the most random codes; the Methods now say so.
- F8 closed: NVIDIA RTX A4500 (author, 2027-01-01), stated in the supplement.
- F1 preparation: a scan of every tracked file found no credentials, no record text, and no answer files; two exposures were removed before publication: the coders' initials, used as labels in the code and in the note on amendment 3 (labels replaced by C1 and C2; the note redacted with a dated line and re-sealed, hash `89559a5dc16a26d5...`, the manuscript's hash list updated; the sealed answer files were renamed with content and digests unchanged), and a private network address in an archived document. `coding/` and `data/` were added to `.gitignore`. The repository's earlier commits keep the original labels and file name in their history; the author may prefer to publish a squashed history if that matters.

## Readiness after round 6 (2027-01-01)

Open S1: 0. Open S2: 1 (F7, the institutional ethics determination; the manuscript states that no separate review was sought, which is the author's answer in writing until a determination is obtained). Open S3: 3 (F6 positioning, optional; F9 production files, in progress; F10 two optional analyses). Submission criterion (no open S1; every S2 resolved or answered in writing; clean build): **met**, with F7 answered in writing. Readout by the framework's table: B (minor) if the journal's reviewers accept the written answers on F2 and F4, C (revise and re-review) if they ask for the classification of natural errors; the three blind reviewers recommended C before this round's fixes.

**Note on F1 (2027-01-01, later):** the first publication exposed the old tag `v1.0.0` (its tree held a file that the earlier README labeled as de-identified MIMIC-III data: 100 cases of 59-word summaries without MIMIC identifiers, which look synthetic). The repository was made private again at once, the tag was deleted from the remote, and no other ref reaches the old history; the repository was then made public again. Lesson recorded in the framework's register.

## Round 7 (2027-01-01): submission package and final checks

- `study/build_docx.py` builds the Word package from the LaTeX sources (tests: 4). A duplicate label left in the supplement by the condensation made a pointer resolve to itself; fixed ("Section 2.9" now).
- A regression from round 4 (the subgroup-comparison count assumed columns that small fixtures lack) was caught by the full test suite and fixed.
- Final state: 0 LaTeX errors, 0 undefined references, 0 overfull boxes; mechanical audit: 7 and 5 unmatched decimals, all of the known benign classes; 0 undefined acronyms; 0 banned words. Full test suite: 336 passed; the 5 failures all open the MIMIC databases from this session's sandbox and pass where the databases are reachable.
- Open for the author: F7 (an institutional ethics determination, if it is to be cited; the manuscript states the author's position); a license for the public repository; posting the replacement on arXiv; uploading the package. The cover letter is in `plan/cover-letter-draft.md`; the package and steps are listed in `plan/submission-notes.md`.

## Round 8 (2027-01-01): title

The author chose a new title from a set of alternatives: "Inserted Errors Versus a Model's Own Disagreements: A Test of Rule-Based Verification for AI-Assisted ICD-10-CM Coding." It names the comparison and the verifier tested without stating the outcome, and "own disagreements" keeps amendment 1's label definition; it claims nothing from the exploratory review or the post hoc class analysis (L0.4, L0.5). Applied to the manuscript, the Word package, the cover letter, the README, the repository citation, and the claim map. The arXiv source package (`submission/arxiv/source-v3.tar.gz`) was compiled from scratch in a clean directory (30 pages, 0 errors, 0 undefined); the arXiv metadata are in `submission/arxiv/metadata.md`. The preprint's earlier title ("Hybrid-Code v2: Zero-Hallucination ...") is not reused, because it describes the withdrawn study and asserts a claim this paper does not make.

## Round 9 (2027-01-01): Tier A reframing around the circularity of inserted-error tests

The author asked for a hostile review of the manuscript, then for the problems to be addressed head on, and approved Tier A. The thesis changed from "inserted errors overstated how well a verifier detects errors" to "an inserted-error test is circular where the insertion criterion is a rule the verifier applies; only the independent class tests the verifier's judgment." H1 is unchanged and still reported as pre-specified; the class-level analysis is post hoc and labeled so in Methods 2.9, Results 3.3, the abstract, and Table 4.

New analysis (`study/circularity.py`; 3 tests in `tests/study/test_circularity.py`):
- `class_table` reports, per verifier, the rejection rate of each inserted class and of natural errors, the circular classes' mean and the independent class each minus natural (bootstrapped over patients, equal class weights), and the independent class minus the circular classes (a contrast between two inserted groups, no natural errors involved).
- Results: circular minus natural is 12.5 to 54.7 points, all six CIs above 0; independent minus natural is -9.4 to 8.8 points (above 0 for 3 verifiers, below 0 for 2, not clear for 1); independent minus circular is negative for 5 of 6 verifiers with CI below 0, and -4.7 (-11.5 to 2.3) for the basic rules. For the rule-based verifier: +21.7 (17.0 to 26.8), -6.4 (-12.2 to -0.5), and -28.2 (-35.2 to -21.0).
- New Table 4 (`table_circularity.tex`, two panels); generated by `study/paper_plan2.circularity_parts`, saved at `study_data/results/plan2/paper_circularity.csv`.
- PLM-ICD removal counts added to `study/build_paper.py` (`Plm*`, `GemmaMimic*`, `GptMimic*`; asserted to reconcile with the score table's kept counts): the rule-based verifier removed 337 correct and 404 wrong codes from PLM-ICD and lowered its F1 from 0.56 to 0.54.

Text changed: abstract, introduction (the objective and one sentence on circularity), methods 2.9 (the grouping, labeled post hoc), results 3.3 (new subsection), results on accuracy (PLM-ICD removal counts), discussion 4.1, 4.2, 4.3, 4.4, 4.6, and conclusions. The claim map was extended with claims 32-41 (`plan/audit-v3-claims.md`); claims 5, 9, 10, and 11 there are superseded. Title unchanged (the author's choice of 2027-01-01).

Checks: `python3 -m study.build_paper --part test` (698 numbers, 19 tables); `latexmk` clean (0 errors, 0 undefined, 0 overfull, 33 pages); mechanical audit clean (L3.1 5 unmatched numbers, all pre-existing table/literature values; L5.1 0 new synonyms after one "checker" to "verifier" fix; L5.2 and L5.4 zero); abstract 357 words (limit 450); docx rebuilt (4 main tables and 2 figures; `tidy_panels` puts the two-panel table's caption first and removes the caption pandoc repeats); figures at 1200 pixels.

Removed: `manuscript_v3/abstract_long.tex`, an uncompiled long abstract from the pre-reframing draft (it predated both the third coder and the reframing, and contradicted the current conclusions).

F2 (abstract post hoc label) is closed by the abstract's "In a post hoc grouping" and "A post hoc review". F1 (repository) remains closed. Open for the author: F7 (institutional ethics determination), a repository license, arXiv posting, journal upload.
