# Mechanical audit report (RIGOR-9)

Files: body.txt  
Results dirs: study_data/results/test, study_data/results/plan2; ledger values: 15564

## L3.1 Unmatched decimal numbers (5)

| File | Line | Value | Context |
|---|---|---|---|
| body.txt | 293 | 36.5 | Age (y): 45-64, n (\%) & 91 (36.5) & 183 (36.6) \\ |
| body.txt | 297 | 42.2 | Sex: F, n (\%) & 105 (42.2) & 226 (45.2) \\ |
| body.txt | 298 | 57.8 | Sex: M, n (\%) & 144 (57.8) & 274 (54.8) \\ |
| body.txt | 304 | 66.4 | Race and ethnicity: White, n (\%) & 195 (78.3) & 332 (66.4) \\ |
| body.txt | 537 | 61.8 | When language models extracted data from pathology reports, accuracy was 93.8\% to 99.0\% on synthetic cases,  |

## L5.1 Synonym groups (canonical term first)

- **record**: record 103, chart 2, note 14
- **natural error**: natural error 103, real error 0, genuine error 0
- **planted error**: planted error 0, injected error 1, synthetic error 2
- **reject**: reject 28, flag 1
- **verifier**: verifier 158, auditor 0, checker 0

## L5.2 Acronyms without a definition at first use (0)

None

## L5.4 Banned or overclaiming words (0)

