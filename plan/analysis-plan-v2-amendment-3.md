# Amendment 3 to analysis plan 2

**Status: approved by the author and locked on 2026-12-31, before any third answer was seen.** Plan 2 and amendments 1 and 2 stay unchanged; this file replaces only the parts named here. The third coder's file arrived on 2026-12-31 and was not opened until this file was sealed.

## Why

Under amendment 2, every code the two coders answered differently counts as "unclear". That rule leaves 34.2% of the natural errors unclear, and Table 6 of the manuscript shows that the H1 difference depends on how these codes are read: it remains if they were errors and disappears if they were acceptable codes. A third coder can settle some of them.

## What would change

| Amendment 2 | Now |
|---|---|
| A code the two coders answered differently is "unclear" | A third certified inpatient coder, blind to the first two answers, judges only the disputed codes. A code takes the answer that two of the three gave. If the third answer matches neither, the code stays "unclear" |

Nothing else changes. The first two answers stay sealed. The third coder receives the same instructions, the same records file, and a workbook with only the disputed codes in their original numbers (`study_data/review/third_coder_codes.xlsx`). The author does not judge or break ties.

## Analyses

The descriptive analyses of amendment 1 are repeated on the three-coder answers and reported beside the two-coder ones: natural errors confirmed as errors, judged correct, and unclear (raw counts and weighted shares with 95% CIs from 10,000 bootstrap samples of patients, seed 42); the share judged correct placed on the label chart; and the count of disputes that remain unclear. Agreement is still reported for the first two coders only.

## What the paper will say

The conclusion of amendments 1 and 2 stands whatever the third coder answers. The paper reports how many disputes were settled and how the shares moved. With 60 codes, the review still cannot confirm the labels.

## Limits known in advance

The third coder sees only disputed codes and so may guess that they were disputed. Seven human-assigned codes cannot check any coder's accuracy. One more coder does not make a reference standard.

## Who and how (added 2026-12-29, while looking for a third coder)

The third coder is a certified inpatient coder who is already a credentialed PhysioNet user and has signed the MIMIC-III data use agreement, works without compensation, and deletes the records file after the review. The coder is told only that 13 codes are to be judged, not that the first two coders disagreed on them. The invitation and the author's checklist are in `plan/third-coder-invitation.md`.
