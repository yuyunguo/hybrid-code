# Verifier Stress Test Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task by task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce the evidence and manuscript for one study that replaces arXiv 2512.23743 and is submitted to JMIR Medical Informatics.

**Architecture:** A small `study/` package builds datasets split by patient, plants errors, runs local generators and verifiers, and writes case-level outputs to a git-ignored folder. A separate analysis step turns those outputs into aggregates, LaTeX macros, tables, and figures. The manuscript contains no typed-in results.

**Tech Stack:** Python 3.12, psycopg2, numpy, pandas, pytest, Ollama HTTP API, PyTorch (PLM-ICD only), LaTeX.

**Spec:** `docs/superpowers/specs/2026-12-25-verifier-stress-test-design.md`. Where the two differ, this plan takes precedence once the author approves it.

**Status:** Approved by the author on 2026-12-25, with amendments 8 and 9 added the same day after an early look at pilot charts, and 10 and 11 on 2026-12-26 after the pilot.

## Terms

| Term | Meaning |
|---|---|
| Chart | One hospital admission and the note text given to the models. MIMIC-IV: the discharge summary. MDACE: all annotated notes for the admission. |
| Reference codes | The ICD-10-CM diagnosis codes assigned to a chart by its source dataset |
| Generator | A model that proposes codes for a chart |
| Verifier | A method that accepts or rejects each proposed code |
| Planted error | A wrong code we add to a chart's reference codes on purpose |
| Natural error | A code proposed by a generator that is not in the reference codes |
| Structural error | A planted error that breaks a code-book rule: nonexistent code or Excludes1 conflict |
| Semantic error | A planted error that is a real code but clinically wrong: wrong specificity, negated, historical, or unsupported |
| Sensitivity | Share of wrong codes the verifier rejects |
| Specificity | Share of correct codes the verifier accepts |

**Verifiers:** V0 accepts everything. V1 checks the code list. V2 is the original auditor, unchanged. V3 is the repaired rule-based auditor. V4 is a local LLM that must quote evidence. V5 rejects a code if V3 or V4 rejects it.

## Amendments to the approved design (approved by the author)

1. **H1 uses semantic errors.** The approved H1 compared planted structural errors with natural errors. That is nearly circular, because V3 holds the rules those errors break. Structural errors become positive controls.
2. **H1 is tested within MDACE.** Planted and natural errors come from the same charts, so a difference cannot be caused by comparing two datasets. MIMIC-IV is the larger replication for natural errors.
3. **H1 needs two forms of support.** It is claimed only if the label-based test is statistically significant and the panel-adjusted estimate has the same direction.
4. **H2 gets a fixed margin.** V3, V4, and V5 give yes-or-no decisions, so "matched retention of correct codes" cannot be tested as written. H2 now requires higher sensitivity and a specificity loss of less than 5 percentage points.
5. **H3 becomes descriptive.** "Adds no measurable detection" cannot be shown by a nonsignificant result. Layer contributions are reported with CIs and no hypothesis test.
6. **The calibration set is dropped.** No method in this plan has a threshold to calibrate.
7. **One study, two outlets.** The arXiv replacement and the JMIR submission share the same results. The audit of the archived 1,000-note run is the motivating pilot.
8. **H1 compares valid codes only.** Natural errors that are not valid codes are left out of H1 and reported separately, because semantic plants are always valid codes. *Author approved. This change was prompted by pilot data, before any test chart was opened; the paper must say so.*
9. **A local LLM panel replaces the two certified coders.** *Author preference.* The panel is described as an LLM panel, never as expert or human review. Its accuracy is measured against MDACE's human coder annotations. A human also checks about 100 codes: an independent qualified person if one can be found, otherwise the author, who is an MD.
10. **All candidate mentions are labeled, not 25 per chart.** *Author approved 2026-12-26, after the pilot gave only 7 past-condition plants.* The class stays in H1 with equal weight.
11. **V4 quotes may differ slightly from the chart.** *Author approved 2026-12-26, after the pilot.* A quote's score is the share of its words found in the chart in runs of at least three; an exact quote scores 1, and so does one joined from exact fragments of at least three words. Threshold rule, fixed before any scores were seen: among 0.5, 0.6, 0.7, 0.8, 0.9, and 1.0, choose the value with the highest V5 sensitivity plus specificity on codes the models proposed for the first 100 MIMIC-IV development charts; ties go to the stricter value. The choice is then checked once on 100 MIMIC-IV development charts used for no earlier tuning. The 5-point margin does not change. *Result, 2026-12-26:* the rule chose 0.7. V5 minus V3 loss of correct codes was 6.5 points (95% CI 4.2 to 9.2) on the tuning charts and 11.7 points (8.6 to 15.0) on the confirmation charts, so the margin was not met on either. The cutoff is not tuned again.
12. **A physician judges excerpts; the LLM panel is reported as failed.** *Author approved 2026-12-26, after the panel failed its pilot gate* (no class reached 90%; both models accepted only 30% of human-assigned codes; kappa 0.24). Two local models and a keyword search each list chart lines about a code. A person, blinded to source and to any model opinion, judges the code from those excerpts, with the full chart one click away. Rules fixed before any search result was seen: an excerpt is a listed line with two lines on each side; at most 12 excerpts are shown, those listed by more searches first; the person starts only if the shown excerpts overlap at least 95% of the passages MDACE annotators marked, on the 207 human-assigned pilot codes already sampled for the panel. The share of the chart shown is reported beside it, because showing everything would pass trivially. The keyword search uses only official wording and other patients' annotations. The pilot sample is 20 planted errors from each semantic class, 40 wrong valid model codes (20 per generator), and 20 human-assigned codes. Codes that differ only in detail are shown as unlabeled pairs, from both planted and model errors, so the pair format does not reveal a plant. This review replaces the panel in H1's second form of support and in the 90% gate. *Search result (2026-12-26): passed. Shown excerpts overlap 238 of 246 marked passages (96.7%), with a mean of 18.0% of the chart shown; the keyword search alone reached 88.6% and the two models together 88.2%.*
13. **The physician judges 60 of the 140 pilot codes; local models judge all 140.** *Author approved 2026-12-26, before any physician answer was saved and before any model judged an excerpt.* Reason: to reduce the physician's workload. The two panel models (`qwen3.8:latest`, `llama3.1:8b-instruct-q8_0`), which also searched for evidence, each answer the same questions from the same excerpts, without the full chart, the code's source, or each other's answers. The paper calls these AI judgments, never physician or expert review. The 60 codes are drawn at random within each group of the 140 (seed 42): 8 from each semantic planted class (32), 10 wrong valid codes per generator (20), and 8 human-assigned codes. Rules fixed now: (a) a studied code counts as wrong if the answer is "incorrect", "neither", or the other code of a pair; "both" counts as correct, and "unsure" as not confirmed. (b) The 90% gate uses the physician's answers only and applies to the 32 planted codes together, so at least 29 must be confirmed wrong; single classes are described, not tested. (c) Each code's model score is the mean of the two models (wrong 1, correct 0, unsure or no usable reply 0.5). The share of codes that are wrong is estimated by the regression estimator for double sampling: the physician's mean, minus a slope times the difference between the mean model score in the reviewed codes and in all codes. The slope is fitted within groups and kept between 0 and 1, so models that do not track the physician add almost nothing. (d) Model answers, including totals, are not shown to the physician until the 60 are finished. This replaces the 140-code physician sample in amendment 12; its search gate and display rules stand.
14. **Local models do the whole review; no person reviews codes.** *Author decided 2026-12-26, while the models were running, before any model answer was read and with no physician answer saved.* This withdraws the 60-code physician part and the combined estimate in amendment 13, and the ~100-code human check in Task 9. The questions, excerpts, and models stay as in amendment 13. Rules fixed now: (a) a verdict counts only if both models agree on it; anything else is unresolved. (b) The AI judges are tested against labels that exist without them: both must call wrong at least 90% of the codes in each planted semantic class (at least 18 of 20), and both must accept at least 90% of the 207 human-assigned pilot codes already used to test the search. (c) If both tests pass, the AI-judged estimate is H1's second support, as amendment 12 used the physician's. (d) If either fails, the AI judgments are reported as a failed check and support no claim; H1 then rests on MDACE labels alone and is worded as disagreement with those labels, not as proven error. The AI-judged estimate is reported either way, whatever its direction. (e) No other model, prompt, or threshold will be tried after the results are read. The paper states as a main limitation that no person reviewed the codes for this study beyond MDACE's own annotators. *Result (2026-12-26): failed.* Both models accepted 50% of the 207 human-assigned codes and called 12% wrong (kappa 0.17). Both called wrong 90% of negated, 80% of specificity, 75% of unsupported, and 70% of historical plants. Rule (d) applies. Among codes both called wrong (63 planted, 19 natural), V3's planted-minus-natural gap was -4.9 points (95% CI -34.5 to 29.2).

## Hypotheses and tests

- **H1 (primary).** V3 sensitivity is higher for planted semantic errors than for natural errors that are valid codes in MDACE test charts. The four semantic classes are weighted equally, as are the two LLM generators.
- **H2.** In MIMIC-IV test charts, V5 has higher sensitivity to natural errors than V3, and the lower 95% confidence limit for V5 minus V3 specificity is above -5 points. V4 uses a different model family from the generator.
- **Inference.** 95% CIs come from 10,000 patient-level bootstrap resamples (seed 42). Two-sided P values use the estimate divided by its bootstrap standard error. Holm correction covers H1 and the H2 sensitivity test.
- **Everything else is secondary or descriptive** and is labeled that way.

A null or reversed result is reported as such.

## Global Constraints

- "Positive" means the verifier rejects a code. Sensitivity is never reported without specificity.
- Note text stays on local machines and local models. It must not reach a cloud AI assistant, including through logs, test failures, and error messages.
- There is no keyword fallback; failures are recorded as failures.
- Database credentials live in `.env`. The study uses a read-only account.
- No patient appears in both development and test sets. V3 and V4 are developed only on MIMIC-IV development charts.
- Every number in the manuscript comes from a generated macro or table.
- An assistant never posts to arXiv or JMIR. The author submits.
- Files stay under 400 lines, functions have type hints, and code uses `logging`, not `print`.

## Rigor and clarity gates

| Gate | Pass criterion |
|---|---|
| R1 Traceable | Rebuilding from saved outputs reproduces every macro exactly |
| R2 No leakage | A test finds no shared patients between splits; PLM-ICD is scored only on its published test split |
| R3 Not circular | Planting code imports nothing from the verifiers, and its negation and history cues come from a separate source |
| R4 Locked test | Test outputs are generated once, after the author approves the hashed analysis plan |
| R5 Honest claims | Every claim in the title and abstract maps to a specific result |
| C1 One read | After the abstract and introduction, a new reader can state the problem, design, finding, and main limit |
| C2 Plain terms | Each term is defined at first use and used with one meaning throughout |
| C3 Self-contained | Every table and figure can be understood without the main text |

C1 is checked with `/clarity-review` and by one human reader outside the project.

## Known blockers

| Blocker | Blocks | Owner |
|---|---|---|
| Reviewer with PhysioNet access for about 100 codes: independent person preferred, author (MD) as fallback | Task 9 | Author |
| arXiv confirmation that this study may replace 2512.23743, given how much it differs | Task 10 submission | Author |
| Written ethics determination and current data credentials | Task 8 | Author |

## Review Focus

- **Chart longer than the model's context window:** record the truncation; never drop the chart silently. (Task 4)
- **Code valid only in another plausible edition:** do not call it nonexistent. (Task 2)
- **Model repeats a code:** count it once per chart. (Task 4)
- **Verifier omits a code from its reply:** record it as missing and count it as not rejected. (Task 5)
- **MDACE offsets do not match the local text:** stop and report the count. (Task 3)

---

### Task 1: Clean base and data access
**Files:** Create `study/__init__.py`, `study/config.py`, `study/db.py`, `tests/study/test_db.py`; modify `.gitignore`.
**Interfaces:** Produces `StudyConfig` (frozen dataclass) and `connect(name: Literal["mimiciii", "mimiciv"]) -> connection`, always read-only.
- [ ] Create branch `study/verifier-stress-test`. Add `study_data/` to `.gitignore`. Scan staged files for secrets and note text before the first commit.
- [ ] Write `test_connection_is_read_only`: `CREATE TABLE` raises `ReadOnlySqlTransaction`.
- [ ] Write `test_missing_credentials_raise`: a missing variable raises `KeyError`; no default password is used.
- [ ] Implement, run `pytest tests/study/test_db.py`, and commit.

### Task 2: ICD-10-CM editions and rules
**Files:** Create `study/icd.py`, `tests/study/test_icd.py`; download to `study_data/icd/`.
**Interfaces:** Produces `editions_for(anchor_year: int, anchor_group: str, admit_year: int) -> set[int]`, `is_valid(code: str, editions: set[int]) -> bool`, and `excludes1(code: str, edition: int) -> set[str]`.
- [ ] Download the CDC releases for fiscal years 2016 to 2023 and record their SHA-256 values.
- [ ] MIMIC-IV dates are shifted, so each admission has a three-year window. Return every edition that overlaps it, limited to 2016 to 2023; if none overlaps, return all eight and log a count.
- [ ] MDACE charts predate ICD-10-CM and were recoded later. Use the edition that validates the most MDACE codes, and report the share it validates.
- [ ] Write tests: a code valid in any plausible edition is valid; `E11.9` equals `E119`; the header `E11` is not billable; a parent's Excludes1 note applies to its children; code ranges expand; a window before 2016 returns all eight editions.
- [ ] Implement, run `pytest tests/study/test_icd.py`, and commit.

### Task 3: Charts and planted errors
**Files:** Create `study/charts.py`, `study/mdace.py`, `study/plant.py`, and a test file for each in `tests/study/`.
**Interfaces:** Produces `Chart(chart_id, patient_id, text, codes, evidence, editions)`, `split(patients: list[str], n_dev: int, seed: int) -> dict[str, str]`, and `plant(chart: Chart, error_class: str, rng: Generator) -> PlantedChart | None`.
- [ ] MIMIC-IV: include admissions with ICD-10-CM codes and a discharge summary, exclude the ten with mixed code versions, and save flow counts. Draw test charts from the published PLM-ICD test split and development charts from its training split.
- [ ] MDACE: use the 302 inpatient charts, keep only ICD-10-CM codes, and hold out about 50 charts, split by patient, for the pilot. The rest are the test set.
- [ ] Require each MDACE evidence span to fall within its note and match the text after whitespace normalization, using the repository's own injection script as the check. Stop if fewer than 99% match.
- [ ] Plant one error per chart copy for each of the six classes. Return `None`, and count it, when a chart offers no suitable site.
- [ ] Write tests on fictional charts: exactly one code is added or swapped; the planted code is not in the reference; no patient crosses splits; a misaligned span stops the run; `study.plant` imports nothing from `study.verify`.
- [ ] Implement, run `pytest tests/study`, and commit.

### Task 4: Generators
**Files:** Create `study/ollama.py`, `study/generate.py`, `study/plm_icd.py`, `tests/study/test_generate.py`.
**Interfaces:** Produces `generate(chart: Chart, model: str) -> Generation(codes: list[str], status: Literal["ok", "parse_error", "timeout"], truncated: bool, model_digest: str)`.
- [ ] LLMs: `gemma3:27b` plus either `gpt-oss:20b` or `qwen3.5:27b`, chosen on development charts by parse rate, then speed. Use JSON-schema output and temperature 0. Save every raw response, because temperature 0 does not guarantee identical reruns.
- [ ] PLM-ICD: use the published MIMIC-IV ICD-10 weights on MIMIC-IV test charts only. Keep diagnosis codes and drop procedure codes. Do not run it on MDACE, which it was not trained to code. If the weights cannot be run, report the study without this secondary generator.
- [ ] Write tests with a fake server: duplicates collapse; malformed output gives `parse_error` and no codes; an over-length chart sets `truncated`; a restart skips finished charts.
- [ ] Implement, run `pytest tests/study/test_generate.py`, and commit.

### Task 5: Verifiers
**Files:** Create `study/verify/` with `__init__.py`, `base.py`, `catalog.py`, `legacy.py`, `symbolic.py`, `llm.py`, `combined.py`; create `tests/study/test_verify.py`.
**Interfaces:** Produces `Verifier.verify(chart: Chart, codes: list[str]) -> list[Decision(code: str, verdict: Literal["accept", "reject", "missing"], layer: str, quote: str | None)]`.
- [ ] V2 comes from the pre-run code in `slm_research_2`. If MIMIC-III text is available, rerun it on the archived proposals and report its agreement with the saved decisions.
- [ ] V3 adds word boundaries, section-aware negation and history, and official Excludes1 rules. V4 must quote text found in the chart; a quote that is not found counts as a rejection.
- [ ] Run V4 with the other generator's model family (main analysis) and with the generator's own model (secondary, to detect self-agreement).
- [ ] Write tests: "mi" does not match "admission"; "denies chest pain" negates only chest pain; a past condition that is also treated now is not historical; an unfound quote is rejected; an omitted code is `missing`; V5 rejects when either part rejects.
- [ ] Implement, run `pytest tests/study/test_verify.py`, and commit.

### Task 6: Analysis
**Files:** Create `study/metrics.py` (move the tested functions from `arxiv_v3/anc/audit_saved_run.py`), `study/analyze.py`, `study/report.py`, `tests/study/test_analyze.py`.
**Interfaces:** Produces `sensitivity_difference(planted: DataFrame, natural: DataFrame, n_boot: int, seed: int) -> Estimate(est, lo, hi, p)`, `layer_unique_detections(decisions: DataFrame) -> DataFrame`, `holm(p: list[float]) -> list[float]`, and `write_macros(results: dict, path: Path) -> None`.
- [ ] Write tests: a hand-worked 2x2 table; `holm([0.01, 0.04]) == [0.02, 0.04]`; 95% CIs cover a known zero difference in 93% to 97% of 2,000 simulated datasets.
- [ ] Tables: cohort; planted versus natural sensitivity, with specificity; precision, recall, and F1 before and after verification; layer contributions; reviewer workload; subgroups by age, sex, race and ethnicity, and note length.
- [ ] Sensitivity analyses: 3-character matching; panel-corrected labels; missing decisions excluded.
- [ ] Figure: sensitivity by error class and verifier, with natural errors alongside.
- [ ] Implement, run `pytest tests/study`, and commit.

### Task 7: Pilot gate
- [ ] Run everything on the MDACE pilot charts and 100 MIMIC-IV development charts. Record parse rate, runtime, error counts, and the design effect.
- [ ] The LLM panel checks at least 20 planted errors per class. Before its verdicts are used, measure its agreement with MDACE human annotations on pilot charts. *Fixed before any panel verdict, 2026-12-26:* the panel is `qwen3.8:latest` and `llama3.1:8b-instruct-q8_0`. Each judges one code per request, in random order, with no mention of its source. A planted error counts as confirmed only if both models say incorrect; the denominator is every checked plant, and disagreements are reported as unresolved. Nonexistent codes are confirmed by the official code tables, not by the panel. Agreement with human annotation uses 4 coded and up to 2 uncoded proposed codes per chart and generator.
- [ ] Continue only if at least 95% of LLM outputs parse, each LLM beats a most-frequent-codes baseline on micro-F1, and the panel confirms at least 90% of checked planted errors in each class. Drop or rebuild a class that fails.
- [ ] Report the expected CI width for H1. Set the MIMIC-IV test size from the measured design effect and runtime; the starting assumption is 500 to 1,000 charts.

### Task 8: Freeze and run
- [ ] Complete the documented literature search (spec Section 10).
- [ ] Write `plan/analysis-plan-v1.md`. The author approves it. Record its hash and date, and register it publicly if the author agrees.
- [ ] Generate test outputs once. Save prompts, raw responses, model digests, seeds, and environment details.
- [ ] Label any later analysis as post hoc.

### Task 9: Panel review
- [ ] At least two local models judge about 300 codes, blinded to source and verifier decision. No panel model may be a generator, V4, or the mention labeler. Disagreements are reported as unresolved, not forced.
- [ ] Measure panel sensitivity and specificity on MDACE codes with human annotations, and carry that error into the panel-adjusted estimates.
- [ ] Sample accepted and rejected codes separately within each dataset, and weight the results back to the full test set. Report Cohen kappa between models with CIs.
- [ ] The human reviewer independently checks about 100 of the same codes, blinded to source, verifier decision, and panel verdict. Report agreement with the panel. If the reviewer is the author, state that they are a physician, not a certified coder, and not independent of the study.

### Task 10: Manuscript
**Files:** Create `manuscript_v3/` with `main.tex`, generated `macros.tex`, tables, figures, and a supplement.
- [ ] Write in this order: Methods, Results, Discussion, Introduction, Abstract, title.
- [ ] Follow JMIR requirements: IMRD structure, structured abstract, AMA references, data availability, author contributions, AI-use statement, an appendix of prompts and transcripts, and a reporting checklist (CREMLS unless the editor asks for another).
- [ ] Add a "Correction to version 2" section to the arXiv version, and state the correction in its abstract and arXiv comment too. The author chose replacement over withdrawal; v2 stays accessible, so the correction must be impossible to miss. Disclose the preprint and its correction in the JMIR cover letter.
- [ ] Pass every rigor and clarity gate, the citation audit, and the Full RIGOR-9 audit with no open S1 or S2 findings.
- [ ] Build the arXiv package and compile it in an empty folder. The author reviews and submits.
