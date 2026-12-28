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
| 2.2 Data collection | Methods, Data | Yes; MIMIC-IV version pending |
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
| 3.7 Reason for choosing the models | - | Partial: open-weight models that run locally |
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
