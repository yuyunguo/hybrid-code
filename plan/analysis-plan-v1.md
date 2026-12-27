# Analysis plan, version 1

**Study:** Do verifiers of automated ICD-10-CM codes catch planted errors more often than natural ones?
**Status:** Approved by the author on 2026-12-26, before any test chart was opened. The file's SHA-256 hash is saved in `plan/analysis-plan-v1.sha256`; the program refuses to open test charts if the file changes.
**Written:** 2026-12-26, after pilot work and before any test chart was opened.

## 1. Data
| Dataset | Pilot (seen) | Test (locked) | Use |
|---|---|---|---|
| MDACE inpatient ICD-10 charts (MIMIC-III notes) | 53 charts, 50 patients | all 249 remaining charts | H1 |
| MIMIC-IV discharge summaries, published split (Edin et al, 2023) | 400 charts from the train split: 300 used to tune V3 (the first 100 also tuned the quote cutoff) and 100 used to confirm the cutoff | 500 charts drawn at random (seed 42) from the test split | H2 |

No patient is in both the pilot and test parts of MDACE. The two datasets come from the same hospital and may share patients, so neither is an external validation of the other.

**Why these sizes.** With all 249 MDACE charts, the pilot variance gives an expected 95% CI of about ±3.5 points for H1 and 80% power for a true gap of 5.0 points. With 500 MIMIC-IV charts, the expected CI is about ±1.0 point for the gain and ±1.3 points for the loss in H2 (pilot design effect 1.6). More charts would not change a conclusion.

## 2. Methods compared
- **Generators:** `gemma3:27b` and `gpt-oss:20b`, equally weighted. PLM-ICD is a descriptive comparison on MIMIC-IV only.
- **Verifiers:** V0 accepts all; V1 code list; V2 original auditor; V3 repaired rules; V4 an LLM that must quote the chart (never the model that proposed the code; quote cutoff 0.7); V5 rejects if V3 or V4 rejects.
- **Planted errors (MDACE):** semantic classes are wrong specificity, negated, historical, and unsupported, equally weighted. Nonexistent codes and Excludes1 conflicts are positive controls, reported separately.
- **Natural error:** a code a generator proposed that is not among the chart's reference codes. It is a disagreement with human coders, not proof of an error.

Prompts, models, rules, and cutoffs do not change after approval.

## 3. Hypotheses
**H1 (primary).** On MDACE test charts, V3 rejects a larger share of planted semantic errors than of natural errors that are valid codes.
- Estimate: difference in mean rejection rates, classes and generators equally weighted.
- Supported if the Holm-adjusted two-sided P value is below .05 and the difference is positive.
- Wording: "planted errors versus disagreements with human coders". The AI judges failed their preset test, so no second source supports H1. This is weaker than the approved design, and the paper must say so.

**H2.** On MIMIC-IV test charts, V5 rejects more natural errors than V3 and loses fewer than 5 points of specificity.
- Supported only if the 95% CI for the gain is above 0, the lower limit for the specificity change is above -5 points, and the Holm-adjusted P value is below .05. P is the larger of the two tests' P values.
- **We expect H2 to fail.** In the 200 pilot charts run through every verifier, the gain was 15.0 points (95% CI 13.5 to 16.7) and the specificity change was -9.0 points (-11.1 to -7.1). The author chose to keep H2 and its margin unchanged.

Holm correction covers H1 and H2. A null or reversed result is reported the same way.

## 4. Statistics
- 95% CIs from 10,000 bootstrap samples of patients (seed 42). The same patients are resampled in both arms.
- A reply that cannot be read counts as "not rejected". Counts are reported.
- P values come from the bootstrap standard error and a normal approximation.

## 5. Descriptive results, without hypothesis tests
1. Rejection rates by verifier, error class, and generator.
2. The H1 comparison repeated for V4 and V5.
3. Precision, recall, and F1 before and after each verifier.
4. Errors caught by one rule of V3 only, and codes reviewed per error found.
5. Results by age, sex, race and ethnicity, and note length. Groups with fewer than 20 charts are shown as counts, without a comparison.
6. PLM-ICD codes before and after V1 and V3 on MIMIC-IV.

## 6. Sensitivity analyses
1. **Tipping point (H1).** The share of natural "errors" that would have to be acceptable codes to erase the gap, if V3 rejects those as often as listed correct codes. It assumes every planted code is wrong. Pilot value: 32% (27% for gemma, 38% for gpt-oss). It is reported without a pass mark.
2. **Category match (H1).** Natural errors that share a 3-character category with a reference code are left out. Pilot: 10.1 points (2.7 to 17.6), compared with 12.8 (5.6 to 20.1) in the main analysis.
3. Charts with an unreadable reply left out.
4. **AI-judged codes (pilot only).** Reported as a failed check: among codes both judges called wrong, the gap was -4.9 points (-34.5 to 29.2; 63 planted, 19 natural). The judges are not run on test charts.

## 7. Pilot decisions the paper must disclose
- H1 was limited to valid codes, all candidate mentions were labeled, and near-exact quotes were allowed after pilot results were seen (amendments 8, 10, and 11).
- The quote cutoff was chosen by a preset rule on 100 charts. On 100 fresh charts the loss of correct codes was higher (11.7 points instead of 6.5).
- Two AI review methods failed preset tests: whole-chart judging and excerpt judging (amendments 9, 12, 13, and 14).
- The plan first required each planted class to be confirmed by reviewers. The reviewers failed on human-assigned codes too, so they cannot show that a class is bad. All four classes stay, and the paper reports the confirmation rates (70% to 90%).
- No person reviewed codes for this study beyond MDACE's annotators.
- V3 was tuned on MIMIC-IV only, never on MDACE.

## 8. Running the test
1. The author approves this file. Its SHA-256 hash and the code commit are saved.
2. Test outputs are generated once. Interrupted runs resume and never replace saved answers.
3. Prompts, raw replies, model digests, seeds, and software versions are kept locally. Note text never leaves local machines.
4. Any analysis not listed here is labeled post hoc.
