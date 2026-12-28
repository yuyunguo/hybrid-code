# Confirmed-Error Study Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and run the physician review and the supporting experiments in `plan/analysis-plan-v2.md`.

**Architecture:** New small modules beside the existing ones in `study/`. The review page, evidence search, bootstrap, and verifiers are reused. Saved results of plan 1 are read, never rewritten.

**Tech Stack:** Python, numpy, pandas, pytest, the local page server in `study/review.py`, Ollama.

**Spec:** `plan/analysis-plan-v2.md`

## Global Constraints

- Never edit `plan/analysis-plan-v1.md` or any existing file in `study_data/generations`, `decisions`, `mentions`, or `results/test`.
- Record text stays on local machines. It is never printed, logged, or committed. Logs hold counts only.
- The page listens on 127.0.0.1 only. The reviewer never receives source, group, verdict, or human code list.
- Seed 42; 10,000 bootstrap samples of patients.
- Type hints, docstrings, logging, files under 400 lines. Tests are seen to fail first.
- Before each code commit: mypy, ruff, pytest, secret scan. Commit locally; do not push.
- Results of the review are not computed until every question has an answer.

## Review Focus

1. The same code drawn for two strata: asked once, counted in both.
2. A stratum with fewer codes than planned: all used, shortfall logged, weights still right.
3. A bootstrap sample with no reviewed code in a stratum: dropped and counted, never NaN in the result.
4. The page's data for one question: must not contain source, group, or verdict under any name.
5. The review is stopped and resumed, or an answer is changed: the latest answer wins and none is lost.

---

### Task 1: Draw the sample

**Files:** Create `study/confirm_sample.py`; test `tests/study/test_confirm_sample.py`

**Interfaces**
- Consumes: the table from `study.final.by_code` (columns `chart_id`, `patient_id`, `kind`, `group`, `code`, `correct`, `V3`), `semantic_plants`, `natural_errors`.
- Produces: `Draw(chart_id: str, code: str, strata: tuple[Stratum, ...])`, `Stratum = tuple[str, str, bool]` (kind, group, rejected), `draw_sample(codes: pd.DataFrame, n_charts: int, planned: Planned, seed: int) -> list[Draw]`, `Planned(planted: int, natural: int, reference: int)`, `PLANNED = Planned(15, 45, 40)`.

- [ ] Write failing tests: 15/45/40 per stratum when enough codes exist; only the drawn records appear; same seed gives the same draw; a short stratum gives all its codes; a code drawn for two strata is one `Draw` with both; codes of one record stay together.
- [ ] Implement, run the tests, and check counts on the saved test table (totals only).

### Task 2: Estimate the gap among confirmed errors

**Files:** Create `study/confirm.py`; test `tests/study/test_confirm.py`

**Interfaces**
- Consumes: `Draw`; answers as `dict[tuple[str, str], str]` keyed by record and code.
- Produces: `confirmed_gap(codes, draws, answers, errors: frozenset[str], removed: frozenset[str], n_boot, seed) -> ConfirmedGap` with `est`, `lo`, `hi`, `planted`, `natural`, `dropped`; `acceptable_share(...) -> Estimate`; `reviewer_check(...) -> float`.

- [ ] Write failing tests: a hand-worked example of p·a / (p·a + (1 − p)·b); all codes confirmed gives the gap of the first study; "unclear" stays in the denominator unless removed; fewer than 10 confirmed errors in a group gives "not estimable"; patients, not codes, are resampled; undefined samples dropped and counted; missing answers raise an error.
- [ ] Implement and run the tests.
- [ ] Simulate 200 data sets with a known gap and check that the CI covers it in 92% to 98%.

### Task 3: Review page

**Files:** Create `study/confirm_page.html`, `study/confirm_review.py`; test `tests/study/test_confirm_review.py`

**Interfaces**
- Consumes: `Draw`, the server in `study.review`, `study.evidence`.
- Produces: `ConfirmQuestion.public()`; `ConfirmSession` with the four answers and the five reasons; answers in `study_data/review/confirm_<reviewer>.jsonl`.

- [ ] Write failing tests: public data has only id, code, title, sibling codes, passages, and answers; "wrong" needs a reason and other answers refuse one; "not documented" is refused until the full record was opened; latest answer wins after a restart; practice codes come first and are saved apart; progress shows counts only.
- [ ] Implement. The page has a search box for the full record, the four coding rules, keyboard shortcuts, and "go back".
- [ ] Open it in a browser with fictional records and answer several questions.

### Task 4: Ten new sets of inserted errors

**Files:** Create `study/reseed.py`; test `tests/study/test_reseed.py`

- [ ] Write failing tests: different seeds give different codes; seed 42 gives the original codes; one row per seed.
- [ ] Implement `gaps_by_seed(charts, context, natural, seeds, verifier) -> pd.DataFrame`.

### Task 5: Corrected rules and instructions

**Files:** Create `study/verify/corrected.py`; modify `study/context.py` only by adding parameters whose defaults keep today's behavior; test `tests/study/test_corrected.py`

- [ ] Write failing tests on fictional notes: family history code with and without a family history section; acute condition "resolved" during the stay; personal history code; "probable pneumonia" at discharge accepted, "suspected COVID-19" not; ruled-out diagnosis still rejected; Excludes1 pair flagged and kept; wrong detail not newly accepted because of these changes.
- [ ] Implement; run the original verifier tests to show that its behavior did not change.
- [ ] Compare with the original on pilot records. Fix the corrected version before any test run and note its commit.

### Task 6: Both models judge every code

**Files:** Create `study/crossed.py`; test `tests/study/test_crossed.py`

- [ ] Write failing tests: every judge gets every source; judgments already saved under plan 1 are reused, not rerun; own codes are marked; an interrupted run resumes.
- [ ] Implement, writing to `study_data/decisions/mdace_test_crossed.jsonl` and `mdace_test_corrected.jsonl`.

### Task 7: Lock and run

- [ ] Run all checks. Save the hash of plan 2 and commit.
- [ ] With the MIMIC-III server and the Ollama workstation on: evidence search for the sample, then open the page for the author.
- [ ] Run the crossed and corrected model experiments after the evidence search, one at a time. About 1,500 calls each; at the first study's pace of about 33 seconds per call, about 14 hours each.
- [ ] Run the ten seeds.

### Task 8: Results and paper

- [ ] Compute H3 once, after the last answer. Then the further analyses.
- [ ] Bring the results and the matching conclusion from section 6 to the author before the paper changes.
- [ ] Revise the paper for JMIR AI, then repeat the citation check, clarity check, and manuscript audit.
