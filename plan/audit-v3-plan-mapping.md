# Plan-to-paper mapping (RIGOR-9 L4.1), 2025-12-31

Every planned item of plan 1, plan 2, and amendments 1 to 3 (with the note on amendment 3), and where it appears. Section numbers refer to `manuscript_v3/draft-v3-plan2.pdf` before the table moves planned for venue compliance; table letters name the file.

## Plan 1 (`plan/analysis-plan-v1.md`, sealed `e6a2fb8d56d75d2f...`)

| Planned item | Plan § | Methods § | Result location | Reported as planned? | Deviation |
|---|---|---|---|---|---|
| MDACE 249 test charts; MIMIC-IV 500 test charts; no patient overlap | 1 | 2.2 | 3.1; Table `table_cohort` | Yes | — |
| Generators, verifiers V0–V5, PLM-ICD descriptive | 2 | 2.3–2.5 | 3.5–3.6 | Yes | — |
| H1: V3 rejects more planted semantic than valid natural errors; equal weights; Holm | 3 | 2.6–2.7 | 3.2; Table `table_main` | Yes; supported | Wording "planted errors versus disagreements with human coders" as the plan required |
| H2: V5 gains sensitivity and loses < 5 points of specificity; Holm; expected to fail | 3 | 2.6–2.7 | 3.5; Table `table_main` | Yes; not supported | — |
| Bootstrap of patients, 10,000 samples, seed 42; unreadable = not rejected, counts reported | 4 | 2.7 | 3.1 (unreadable counts) | Yes | — |
| Descriptive 1: rates by verifier, class, generator | 5 | — | Figure 1; Tables S1, S2 | Yes | — |
| Descriptive 2: H1 comparison for V4 and V5 | 5 | — | Table `table_main`; 3.3 | Yes | — |
| Descriptive 3: precision, recall, F1 before and after each verifier | 5 | — | 3.6; Tables S3, S4 | Yes | — |
| Descriptive 4: codes caught by one rule only; codes reviewed per error found | 5 | — | 3.6; Tables S5, S6 | Yes | — |
| Descriptive 5: age, sex, race and ethnicity, note length; counts only under 20 charts | 5 | — | 3.7; Tables S7, S8 | Yes | — |
| Descriptive 6: PLM-ICD before and after V1 and V3 | 5 | — | 3.6; Table S4 | Yes | — |
| Sensitivity 1: tipping point, reported without a pass mark | 6 | 2.7 | 3.3 | Yes | Tipping point also given under the reference-code rejection rate (added in audit) |
| Sensitivity 2: category match | 6 | 2.7 | 3.3; Table `table_main` | Yes | — |
| Sensitivity 3: unreadable replies left out (H2) | 6 | 2.7 | 3.5 | Yes | — |
| Sensitivity 4: AI-judged codes, pilot only, reported as a failed check | 6 | 2.8, item 4 | 2.8 | Yes | — |
| Pilot disclosures (valid codes only; all mentions labeled; near-exact quotes; cutoff rule; failed AI reviews; confirmation rates 70–90%; V3 tuned on MIMIC-IV only) | 7 | 2.8 | 2.8 | Yes | "No person reviewed codes" superseded by the three-coder review, stated in 2.8 and 2.9 |
| Any analysis not listed is labeled post hoc | 8 | 2.7 | 3.3 | Yes | Post hoc paragraph labeled; see Flag F2 for the abstract |

## Plan 2 (`plan/analysis-plan-v2.md`, sealed `9b8a8988502b45cf...`) with amendments 1–3

| Planned item | Plan § | Methods § | Result location | Reported as planned? | Deviation |
|---|---|---|---|---|---|
| Sample: 120 records; 15/45/40 per stratum; seed 42; short strata reported | 3 | 2.9 (frame: 340 planned, 337 drawn from 111 records) | 2.9 | Yes | Review shrank to 60 codes (amendment 1) |
| Reviewer: the author; optional second reviewer of 60 | 4 | 2.9 | — | No | Author withdrew; two outside coders judged the 60 (amendment 1); a third judged all 60 (amendment 3) |
| Blinding: source, class, generator, verifier decision, reference list, running totals hidden | 4 | 2.9 | — | Yes | — |
| Shown: code, title, sibling codes, passages from keyword search and two models, full record with search | 4 | 2.9 | 3.4 (recall 10 of 10) | Yes | — |
| Guard: warning that passages may be incomplete; "not documented" after opening the record | 4 | 2.9 | — | Yes (warning and instruction in the file) | The "opened the record" condition was an instruction, not a logged gate (see Flag F4) |
| Order: records random; codes random within record | 4 | — | — | Not stated in the paper | S3: add one sentence |
| Question, four answers, reasons | 4 | 2.9 | Table `table_coders` (reasons) | Yes | — |
| Coding rules shown, FY 2022 guidelines named | 4 | 2.9 | — | Yes (cited) | — |
| H3: rejection of confirmed errors, inserted vs natural | 5 | 2.9 | — | Not tested | Dropped by amendment 1 (too few codes); stated |
| 80% check on 40 human-assigned codes | 6 | 2.9 | 3.4 (3 of 7) | Not applied | Dropped by amendment 1; count reported with "would have failed" |
| Meaning of each H3 result; "not shown" conclusion | 6 | — | 4.1, 4.4, 4.6 | Yes | The "not shown" conclusion applied as preset |
| Further analyses 1–6 of the review | 7 | — | — | Replaced by amendment 1 | Stated |
| Experiment A: both models judge every list | 8 | 2.10 | 3.6; Table `table_crossed` | Yes | Verdicts of the main study reused (stated) |
| Experiment B: ten new seeds | 8 | 2.10 | 3.6; Table `table_seeds` | Yes | The final rerun was skipped when the database was off; the seeds of 2026-12-28 kept (same inputs) |
| Experiment C: corrected rules and instructions | 8 | 2.10 | 3.6; Table `table_corrected`; 4.1 | Yes | Corrections chosen after the first results; labeled exploratory |
| Experiment D: label chart with the review's estimate marked | 8 | 2.10 | Figure 2 | Yes | Band marks the three-coder estimate; the two-coder estimate is the dashed line |
| Limits known in advance | 9 | — | 4.4 | Two resolved (outside coders replaced the author; three coders), two stated (shared vocabulary; one hospital, verifier, procedure) | — |
| Amendment 1: two coders, same 60; first answers saved; discussion of disagreements; analyses 1–5 | all | 2.9 | 3.4; Tables `table_coders`, `table_rules` | Analyses 1–5 yes | No discussion (amendment 2); stated |
| Amendment 2: differing code = unclear; analyses for each coder and combined; "differ" reason | all | 2.9 | 3.4 | Yes | — |
| Amendment 3 + note: third coder, two of three decide; prescribed 13-code workbook, full workbook received; agreement with each coder reported | all | 2.9 | 3.4; Tables `table_three`, `table_rules` | Yes | Scope of the workbook; recorded in the note before any answer was read |
