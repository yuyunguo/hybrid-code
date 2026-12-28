# Amendment 1 to analysis plan 2

**Status: approved by the author and locked on 2026-12-28.** No review answer had been seen by the author or used in any analysis. `plan/analysis-plan-v2.md` stays unchanged; this file replaces only the parts named here.

## Why

The author withdrew as reviewer before answering any code, because judging one's own study is weak evidence. Outside coders are used instead. Judging all 337 codes was considered too much work to ask of them. This choice was made for workload, before any answer was seen. The effect on precision was known and accepted.

## What changes

| Plan 2 | Now |
|---|---|
| The author judges all codes; an optional second reviewer judges a random 60 (section 4) | Two outside coders each judge the same 60 codes, the random 60 already drawn with seed 42. The author judges none |
| Review page, with practice codes (sections 3 and 4) | A spreadsheet and an offline records file with the same question, answers, coding rules, passages, and full records. No practice codes |
| H3 is the main analysis (sections 5 and 6) | H3 is **not tested**. The 60 codes include 29 natural, 24 inserted, and 7 human-assigned codes, too few for a useful estimate |
| Check that 80% of 40 human-assigned codes are judged correct (section 6) | Not applied, because only 7 are included. Their count is reported |
| Further analyses 1 to 6 (section 7) | Replaced by the analyses below |

Section 8 (supporting experiments) is unchanged, except that chart D marks the estimate from the coders.

## Review

1. The coders work separately and do not discuss codes until both have finished. They are not told where codes came from, any verifier decision, or the expected result.
2. Their first answers are saved unchanged before any discussion.
3. They then discuss only the codes on which they disagree. A code they cannot settle counts as "unclear". The author does not break ties.
4. If only one coder finishes, that coder's answers are reported as one coder's judgment, without agreement.

## Analyses, all descriptive

1. **Agreement before discussion:** percent agreement and Cohen kappa over the four answers, and over error ("wrong" or "not documented") versus not error, with 95% CIs.
2. **Natural "errors":** the share confirmed as errors, judged correct, and unclear, from the settled answers. Raw counts and shares weighted to all billable natural errors are both given, with 95% CIs from 10,000 bootstrap samples of patients (seed 42). The share judged correct is shown beside the 26% and 34% thresholds of the first study.
3. **Inserted codes:** the count confirmed as errors, in total and by class.
4. **Human-assigned codes:** the count judged correct, out of 7.
5. **Reasons** marked for "wrong", as counts.

No verifier's performance on confirmed errors is computed from these 60 codes.

## What the paper will say

The conclusion preset in plan 2 for "not shown" applies, whatever the coders answer: the gap in the first study may come partly from labels, and the title and conclusions are narrowed. The gap is described as one between inserted errors and disagreements with the human-assigned codes. The paper reports that the planned test of confirmed errors was dropped, and why.
