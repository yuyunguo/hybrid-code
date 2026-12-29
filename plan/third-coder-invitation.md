# Third coder: invitation and checklist

**Status 2026-12-29:** the author is looking for a third coder. Nothing has been sent. Amendment 3 is a draft and must be approved and sealed before the first third answer is seen.

## Who can do it

- A certified inpatient coder (CIC or CCS), or equivalent experience.
- Already a credentialed PhysioNet user who has signed the MIMIC-III data use agreement. This is a hard requirement: the records file contains MIMIC-III text and may not be shared with anyone else. If a candidate is not yet credentialed, they would need to complete PhysioNet's training and sign the agreement first, which takes days.
- Not compensated. Named in the acknowledgments only if they wish.

## What they do

- Judge 13 ICD-10-CM diagnosis codes against inpatient records: for each code, answer "Should this code be reported for this admission?" with Correct, Wrong (plus a reason), Not documented, or Unclear.
- Work alone, with the same four coding rules and the same records file the first two coders used. No discussion with anyone until the file is returned.
- About 30 to 60 minutes. Delete the records file afterwards.

## What they receive

1. `third_coder_codes.xlsx` (this folder's copy: `study_data/review/third_coder_codes.xlsx`). Its Instructions sheet holds the rules and an example; its Review sheet has 13 rows with yellow cells.
2. The records file, `study_data/review/second_reviewer_records.html`, sent separately by the author through a channel approved for MIMIC-III (not email or a public link).

They are not told where the codes came from, that the first two coders disagreed on them, or any verifier decision.

## Invitation text (edit as needed)

> Thank you for considering this. I am revising a study of automated checks for ICD-10-CM codes and need one more independent coder. You would judge 13 diagnosis codes against 13 deidentified inpatient records: for each code, say whether it should be reported for that admission. It takes about 30 to 60 minutes, you work alone, and you would not be paid; I will thank you in the paper unless you prefer not to be named. The records are from MIMIC-III, so you need to be a credentialed PhysioNet user who has signed its data use agreement, and I will ask you to delete the file when you are done. I will send a short spreadsheet with the rules and a records file. Please do not discuss the codes with anyone until you return the file.

## Author's checklist

1. Confirm the coder's certification and PhysioNet credentialing before sending anything.
2. Approve and seal amendment 3 (`plan/analysis-plan-v2-amendment-3-draft.md`): rename it to `analysis-plan-v2-amendment-3.md`, save its SHA-256 in `analysis-plan-v2-amendment-3.sha256`, commit, before the first answer arrives.
3. Send the workbook and, separately and securely, the records file.
4. Receive the filled workbook; save it as `study_data/review/third_coder_codes.xlsx` (replacing the blank copy).
5. Run `python3 -m study.coder_run three`. It refuses the file if a code is unanswered or the rows were moved.
6. Run `python3 -m study.build_paper --part test`; the `CoderThree...` macros fill in. The manuscript text for amendment 3 is then written and brought to the author before it is applied.
7. Confirm that the coder deleted the records file; the ethics statement is updated to say three coders.
