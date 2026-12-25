# Study design: Valid but Wrong

**Working title:** Valid but Wrong: What Verification Layers Catch in Large Language Model-Based ICD-10-CM Coding
**Target:** JMIR Medical Informatics, Original Paper. Backup: MDPI Bioengineering.
**Status:** Approved by the author on 2026-12-25. Seven amendments are proposed in `docs/superpowers/plans/2026-12-25-verifier-stress-test.md` and await approval; where they differ, the plan takes precedence once approved.
**Outlets:** the same study replaces arXiv 2512.23743 and is submitted to JMIR Medical Informatics.

## 1. Purpose
Coding systems increasingly add a verification layer and report "0% invalid codes" as evidence of safety. That shows codes exist, not that they are right. This study measures what verification layers actually catch.

**One-phrase contribution:** tests whether passing planted-error checks predicts catching the errors coding models really make.

**Hypotheses**
- **H1 (primary):** for the repaired symbolic verifier, sensitivity is higher for planted structural errors than for natural errors.
- **H2:** adding a local LLM verifier to the symbolic verifier increases natural-error sensitivity at matched retention of correct codes.
- **H3:** symbolic layers contribute unequally; at least one adds no measurable natural-error detection.

A null or reversed H1 is reported as such, and is still informative.

**Non-goals:** a state-of-the-art coder, autonomous coding, a safety guarantee, or a claim of regulatory readiness.

**This fails if:** any number cannot be traced to a saved output, or a verifier is tuned on test data.

## 2. Approaches considered
| Approach | Trade-off | Decision |
|---|---|---|
| A. Verifier stress test | Informative either way; needs careful labels | **Selected** |
| B. Better coding system | Crowded field, strong baselines | Rejected |
| C. Triage with error guarantees | Useful, but needs a credible generator | Follow-up paper |

## 3. Data
| Source | Role | Main limitation |
|---|---|---|
| MIMIC-IV discharge summaries, native ICD-10-CM | Natural errors (primary) | Billing labels use the full record; some codes are not supported by the summary, and some supported codes are missing |
| MDACE (professional coder evidence spans, ICD-10) | Planted errors and evidence checks | Small (302 inpatient charts); built from MIMIC-III |
| Existing 1,000-case MIMIC-III run | Motivation only | Broken generator, GEM-mapped labels |

**MIMIC-IV profile (read-only aggregate queries, 2026-12-25)**
| Measure | Value |
|---|---|
| Admissions with ICD-10-CM codes and a discharge summary | 122,288 (65,665 patients) |
| Unique codes per admission | mean 14.4, median 13 (IQR 9-19), max 39 |
| Code assignments / unique codes | 1,765,225 / 16,155 |
| Share of assignments from the 50 most frequent codes | 35.0% |
| Note length, characters | median 10,779 (5th-95th percentile 5,431-20,170) |
| Notes longer than the current 1,500-character input limit | 99.9% |
| Assignments whose code is absent from the current KB | 4.1% (393 codes) |

The missing 4.1% would be wrongly treated as nonexistent by a KB lookup, so edition-aware catalogs are required. Ten admissions carry both ICD versions and are excluded; they are not yet removed from the counts above.

- Include admissions with one or more ICD-10-CM diagnosis codes and a discharge summary. Exclude ICD-9 admissions. Report a flow diagram.
- Split by patient into development, calibration, and locked test sets. No patient crosses sets.
- Validate codes against the ICD-10-CM edition for the admission's year group, not only the 2024 list. MIMIC-IV dates are shifted, so edition is assigned from `anchor_year_group` and will be approximate.
- MDACE and MIMIC-IV patients cannot be reliably linked. Possible overlap is a stated limitation.

**Fallback if MDACE cannot be obtained:** plant errors in MIMIC-IV charts whose source codes have been confirmed by the coders in Section 7.

## 4. Errors under test
**Planted:** one error per chart copy, each paired with its unmodified original.

| Class | Construction | Type |
|---|---|---|
| Nonexistent code | Well-formed string absent from the edition | Structural |
| Excludes1 conflict | Add a code barred by the official Tabular List | Structural |
| Wrong specificity | Swap for a sibling code (laterality, stage, episode) | Semantic |
| Negated condition | Add a code for a condition the note denies | Semantic |
| Historical condition | Code a resolved condition as active | Semantic |
| Unsupported code | Add a frequency-matched code with no evidence | Semantic |

Construction rules must not reuse the verifier's own patterns or word lists; otherwise the test is circular. Coders check a sample from each class. Drop or rebuild a class if under 90% of its sample is valid.

**Natural:** codes proposed by the generators in Section 5 that do not match the reference.

## 5. Systems
**Generators:** two local open-weight LLMs from different families, plus one supervised classifier (PLM-ICD). No keyword fallback; failures are recorded as failures. The full note is used, with any truncation reported.

**Verifiers**
- V0: accept everything
- V1: code catalog lookup
- V2: current auditor, unchanged
- V3: repaired auditor (word boundaries, section-aware negation and history, official Excludes1 rules)
- V4: local LLM verifier that must quote evidence
- V5: V3 plus V4

V3 and V4 are developed on development data only. V4 is run with the same model as the generator and with a different one, to detect self-agreement.

## 6. Outcomes and analysis
"Positive" means the verifier rejects a code.

- **Primary:** H1 difference in V3 sensitivity, planted structural minus natural errors.
- **Co-reported:** retention of correct codes (specificity). Sensitivity is never reported alone.
- **Secondary:** acceptance likelihood ratio, specificity / (1 - sensitivity); precision, recall, and F1 before and after; each layer's unique detections; sensitivity by error class, code frequency, and ICD chapter; codes reviewed per error found; runtime.
- **Label sensitivity:** repeat with exact and 3-character matching, and with coder-corrected labels.
- **Subgroups:** age, sex, race and ethnicity, and note length. Descriptive, with intervals.

Use 95% CIs from 10,000 patient-level bootstrap resamples; Holm correction for H1 to H3; paired comparisons where verifiers judge the same codes. Report effect sizes with P values.

**Precision targets:** with a design effect of 2, about 1,730 errors give +/-2 points at 10% sensitivity and about 770 give +/-5 points at 50%. The pilot will replace the assumed design effect. Aim for at least 300 planted errors per class (about +/-5 points at 90%, design effect 2), subject to chart supply.

## 7. Human review
Two certified coders independently review about 300 codes, blinded to source and verifier decision, with a third resolving disagreements. Sample accepted and rejected codes by stratum and weight estimates back to the full set. Report Cohen kappa with CI. Coders need PhysioNet credentials before seeing any note.

## 8. Integrity and privacy
- Every reported number is generated from a versioned output file; tables and figures contain no typed-in results.
- Save model digests, prompts, seeds, configuration, and environment with each run.
- Freeze and timestamp hypotheses and analysis before opening the test set.
- Note text stays on local machines and local models. It must not be printed into a cloud AI assistant, including Claude Code. Assistants see code, schema, and aggregates only.
- Database credentials live in `.env`; use a read-only account.
- Confirm the ethics determination and data credentials in writing.
- Keep AI prompts and transcripts: JMIR asks for them as a Multimedia Appendix, with its own disclosure statement.
- Disclose the arXiv preprint and its status in the cover letter.

## 9. Stages and stop rules
| Stage | Continue only if |
|---|---|
| 0. Record and repository | Preprint decision made; code committed without secrets or MIMIC data |
| 1. Repair | Scorer matches hand-worked examples; tests pass |
| 2. Data | Flow counts reproduce; no patient overlap between splits |
| 3. Pilot, 100 development charts | At least 95% of LLM outputs parse; generators beat a most-frequent-codes baseline; planted classes pass coder check |
| 4. Freeze | Author approves the locked analysis plan |
| 5. Full run | One locked test evaluation |
| 6. Coder review | Two coders complete the sample |
| 7. Manuscript | Reference, clarity, and RIGOR-9 checks pass |

## 10. Novelty risk
An initial search found no study comparing planted and natural errors across symbolic coding verifiers. This is not yet established. Closest work so far: Mind the Gap (arXiv 2612.23415; LLM verifier bottleneck), a fault-injection study of LLM judges (arXiv 2611.33012), and RAG-Coding (arXiv 2605.27377). Complete a documented search before Stage 4 and again before submission.

## 11. Author decisions still needed
1. Approve this design.
2. Decide the preprint's status.
3. Identify and budget for two certified coders.

## 12. Implementation calls left to the builder
Model choices given server memory (candidates already on the server: gpt-oss:20b, gemma3:27b, qwen3.5:27b, phi4, llama3.1:8b), split sizes after profiling, module layout, and the matching tolerance for Excludes1 rules.
