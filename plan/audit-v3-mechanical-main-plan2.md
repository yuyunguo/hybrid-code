# Mechanical audit report (RIGOR-9)

Files: body.txt  
Results dirs: study_data/results/test, study_data/results/plan2; ledger values: 13184

## L3.1 Unmatched decimal numbers (10)

| File | Line | Value | Context |
|---|---|---|---|
| body.txt | 65 | 1.4 | \textbf{MDACE} contains MIMIC-III (version 1.4) inpatient records that professional coders recoded in ICD-10-C |
| body.txt | 316 | 36.5 | Age (y): 45-64, n (\%) & 91 (36.5) & 183 (36.6) \\ |
| body.txt | 320 | 42.2 | Sex: F, n (\%) & 105 (42.2) & 226 (45.2) \\ |
| body.txt | 320 | 45.2 | Sex: F, n (\%) & 105 (42.2) & 226 (45.2) \\ |
| body.txt | 321 | 57.8 | Sex: M, n (\%) & 144 (57.8) & 274 (54.8) \\ |
| body.txt | 321 | 54.8 | Sex: M, n (\%) & 144 (57.8) & 274 (54.8) \\ |
| body.txt | 322 | 3.2 | Race and ethnicity: Asian, n (\%) & 8 (3.2) & 21 (4.2) \\ |
| body.txt | 322 | 4.2 | Race and ethnicity: Asian, n (\%) & 8 (3.2) & 21 (4.2) \\ |
| body.txt | 327 | 66.4 | Race and ethnicity: White, n (\%) & 195 (78.3) & 332 (66.4) \\ |
| body.txt | 619 | 61.8 | When language models extracted data from pathology reports, accuracy was 93.8\% to 99.0\% on synthetic cases,  |

## L5.1 Synonym groups (canonical term first)

- **record**: record 109, chart 0, note 14
- **natural error**: natural error 106, real error 0, genuine error 0
- **planted error**: planted error 0, injected error 1, synthetic error 2
- **reject**: reject 25, flag 1
- **verifier**: verifier 112, auditor 0, checker 0

## L5.2 Acronyms without a definition at first use (0)

None

## L5.4 Banned or overclaiming words (0)

