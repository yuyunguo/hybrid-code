# CREMLS reporting checklist

Items from El Emam et al, 2024 (10.2196/52508). Checked 2026-12-28.

| Item | Where | Reported |
|---|---|---|
| 1.1 Clinical task | Introduction, Background | Yes |
| 1.2 Research question | Introduction, Objective | Yes |
| 1.3 Current practice | Introduction, Background | Yes, brief |
| 1.4 Known predictors and confounders | Methods, Verifiers (judge assignment); Limitations | Yes |
| 1.5 Study design | Methods, Study Design | Yes |
| 1.6 Setting | Methods, Data | Yes |
| 1.7 Target population | Methods, Data; Table 3 | Yes |
| 1.8 Intended use | Introduction; Discussion, Principal Findings | Yes |
| 1.9 Existing benchmarks | Discussion, Comparison With Prior Work | Yes |
| 1.10 Ethics | Methods, Ethical Considerations | Yes; no separate review sought |
| 2.1 Inclusion and exclusion | Methods, Data | Yes |
| 2.2 Data collection | Methods, Data | Yes |
| 2.3 Bias from data collection | Limitations | Yes |
| 2.4 Data characteristics | Table 3 | Yes |
| 2.5 Preprocessing | Methods, Data and Natural Errors | Yes |
| 2.6 Known quality issues | Limitations (reference codes) | Yes |
| 2.7 Sample size | Methods, Statistical Analysis | Yes |
| 2.8 Data availability | Data Availability | Yes |
| 3.1 Missing data | Statistical Analysis (unreadable replies) | Yes |
| 3.2 Class imbalance | Outcomes (equal weights) | Yes |
| 3.3 Dimensionality reduction | - | Not applicable |
| 3.4 Outliers | Natural Errors (long records cut) | Yes |
| 3.5 Data augmentation | - | Not applicable; inserted errors are test items |
| 3.6 Pretraining | Supplement, Model Settings | Yes; no training done |
| 3.7 Reason for choosing the models | Methods, Natural Errors | Yes |
| 3.8 Performance during training | - | Not applicable |
| 3.9 Tuning | Verifiers; Decisions Informed by Pilot Data | Yes |
| 3.10 Output adjustment | Verifiers (70% quote cutoff) | Yes |
| 4.1 Metrics | Study Design; Outcomes | Yes |
| 4.2 Cost of errors | Discussion, Principal Findings | Yes, qualitative |
| 4.3 Internal validation | Methods, Data (separate test sets) | Yes |
| 4.4 Final settings | Supplement, Model Settings | Yes |
| 4.5 External data | Methods, Data; Limitations | Not done; stated |
| 4.6 Data shift | Limitations (one hospital) | Partial |
| 5.1 Important features | Tables S5 and S6 (rule behind each rejection) | Yes |
| 5.2 Plausibility of outputs | Figure 1; Table S1 | Yes, by error class |
| 5.3 Interpretation by users | Discussion | Partial; no user study |

## Round 2 (2026-12-28, evening; locations updated 2025-12-31 after the table moves): follow-up study (analysis plan 2, amendments 1 to 3)

Checked against the same items. Table and section numbers refer to `manuscript_v3/draft-v3-plan2.pdf`.

| Item | Where | Reported |
|---|---|---|
| 1.4 Known predictors and confounders | Methods, Review (passages from a keyword search that shares vocabulary with the verifier; coders blind to source and verdicts); Limitations, first | Yes |
| 1.10 Ethics | Methods, Ethical Considerations | Yes; all three coders credentialed as the author was and deleted the records file after the review (confirmed 2026-12-29 and 2026-12-31) |
| 2.3 Bias from data collection | Limitations, first (labels are disagreements; what a differing code counts as: 7.3% to 36.6% acceptable; coders' possible strictness); Tables 4 and S14 | Yes |
| 2.6 Known quality issues | Results 3.4 (3 of 7 human-assigned codes judged correct, 95% CI 15.8% to 75.0%; 10 of 10 marked spans shown); Methods 2.2 (MDACE protocol, GEM mappings, three charts double-coded); Limitations, first and fourth | Yes |
| 2.7 Sample size | Methods 2.9 (60 codes; why 340 became 60; tests dropped); Limitations, first (achieved ±15.4 points against 6 to 8 planned) | Yes |
| 3.9 Tuning | Methods, Supporting Experiments (corrections chosen from the guidelines, tested on fictional examples and pilot records, fixed before one run) | Yes |
| 4.3 Internal validation | Results 3.4 (descriptive); Results 3.6 and Tables S11 to S13 (ten seeds; both judges; corrected verifiers with paired changes) | Yes |
| 4.6 Data shift | unchanged | Partial |
| 5.3 Interpretation by users | Results, Review (two certified inpatient coders read the codes); Limitations | Partial; no adjudication, no discussion |
| Agreement of human judges | Results 3.4; Table S10 (percent agreement and Cohen kappa over four answers and over error against not, with 95% CIs; the third coder against each of the others) | Yes |
| Deviations from the plan | Methods, Review (dated amendments: outside coders replaced the author; review shrank to 60 codes; tests dropped; answers used as they were) | Yes |
| Model names and sizes | Methods, Review (Qwen 3.8, 27B; Llama 3.1, 8B; parameter counts checked on the serving workstation) | Yes, corrected this round |

## Full-depth audit additions (2025-12-31)

| Item | Where | Reported |
|---|---|---|
| 2.5 Sample description of the judged codes | Table S14 (population, drawn, reviewed, and answered counts per generator and verdict) | Yes |
| 3.4 Outliers and truncation | Methods 2.3 (the 70,670-character cutoff derived) | Yes |
| 3.10 Output adjustment | Methods 2.7 (percentile intervals, seed 42, undefined samples dropped and counted); Methods 2.9 (joint bootstrap for the difference at a share) | Yes |
| 4.1 Metrics | Results 3.5 (H2 also on valid natural errors); Results 3.6 (96 subgroup intervals, counted) | Yes |
| 4.6 Data shift | Limitations, sixth | Partial, unchanged |
| 5.3 Interpretation by users | Discussion, Implications (audit yield depends on the generators' precision; unordered codes) | Partial; no user study |
| 6 Reproducibility (module 8.2) | Supplement: seeds, digests of five models, Ollama version, processor, six prompts, plan hashes | Yes; graphics processor open |
