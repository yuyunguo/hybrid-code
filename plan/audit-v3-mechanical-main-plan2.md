# Mechanical audit report (RIGOR-9)

Files: body.txt  
Results dirs: study_data/results/test, study_data/results/plan2; ledger values: 14719

## L3.1 Unmatched decimal numbers (7)

| File | Line | Value | Context |
|---|---|---|---|
| body.txt | 65 | 1.4 | \textbf{MDACE} contains MIMIC-III (version 1.4) inpatient records that teams of two professional coders coded  |
| body.txt | 274 | 36.5 | Age (y): 45-64, n (\%) & 91 (36.5) & 183 (36.6) \\ |
| body.txt | 278 | 42.2 | Sex: F, n (\%) & 105 (42.2) & 226 (45.2) \\ |
| body.txt | 279 | 57.8 | Sex: M, n (\%) & 144 (57.8) & 274 (54.8) \\ |
| body.txt | 280 | 4.2 | Race and ethnicity: Asian, n (\%) & 8 (3.2) & 21 (4.2) \\ |
| body.txt | 285 | 66.4 | Race and ethnicity: White, n (\%) & 195 (78.3) & 332 (66.4) \\ |
| body.txt | 466 | 61.8 | When language models extracted data from pathology reports, accuracy was 93.8\% to 99.0\% on synthetic cases,  |

## L5.1 Synonym groups (canonical term first)

- **record**: record 103, chart 2, note 14
- **natural error**: natural error 86, real error 0, genuine error 0
- **planted error**: planted error 0, injected error 1, synthetic error 2
- **reject**: reject 23, flag 1
- **verifier**: verifier 106, auditor 0, checker 0

## L5.2 Acronyms without a definition at first use (0)

None

## L5.4 Banned or overclaiming words (0)

