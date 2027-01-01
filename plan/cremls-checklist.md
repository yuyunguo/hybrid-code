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

## Round 2 (2026-12-28, evening): follow-up study (analysis plan 2, amendments 1 and 2)

Checked against the same items. Table and section numbers refer to `manuscript_v3/draft-v3-plan2.pdf`.

| Item | Where | Reported |
|---|---|---|
| 1.4 Known predictors and confounders | Methods, Review (passages from a keyword search that shares vocabulary with the verifier; coders blind to source and verdicts); Limitations, first | Yes |
| 1.10 Ethics | Methods, Ethical Considerations | Yes; all three coders credentialed as the author was and deleted the records file after the review (confirmed 2026-12-29 and 2026-12-31) |
| 2.3 Bias from data collection | Limitations, first (labels are disagreements; what a differing code counts as decides the result: 7.3% vs 36.6% acceptable); Table 6 | Yes |
| 2.6 Known quality issues | Results, Review (3 of 7 human-assigned codes judged correct; 10 of 10 marked spans shown); Limitations, first | Yes |
| 2.7 Sample size | Methods, Review (60 codes; why the planned 340 became 60; why the tests were dropped) | Yes |
| 3.9 Tuning | Methods, Supporting Experiments (corrections chosen from the guidelines, tested on fictional examples and pilot records, fixed before one run) | Yes |
| 4.3 Internal validation | Results, Review (descriptive, no verifier performance computed); Results, Supporting Experiments (ten seeds); crossed and corrected runs pending | Partial until the two runs finish |
| 4.6 Data shift | unchanged | Partial |
| 5.3 Interpretation by users | Results, Review (two certified inpatient coders read the codes); Limitations | Partial; no adjudication, no discussion |
| Agreement of human judges | Results, Table 5 (percent agreement and Cohen kappa over four answers and over error against not, with 95% CIs) | Yes |
| Deviations from the plan | Methods, Review (dated amendments: outside coders replaced the author; review shrank to 60 codes; tests dropped; answers used as they were) | Yes |
| Model names and sizes | Methods, Review (Qwen 3.8, 27B; Llama 3.1, 8B; parameter counts checked on the serving workstation) | Yes, corrected this round |
