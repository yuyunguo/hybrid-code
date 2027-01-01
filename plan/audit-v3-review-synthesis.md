# L7 review synthesis, full-depth audit of 2025-12-31

**Packet:** `study_data/audit/body.txt` (hash `26fcdc4f3f368fc2...` at freeze; 11,033 words) and `supp.txt` (`7d639b92e9488278...`), Figures 1 and 2. **Reviewers:** three mutually blind reviewers (domain: clinical coding and health information management; methods and measurement; statistics and reproducibility) and one forensic consistency auditor, in isolated contexts, none seeing the plans, the audit record, or one another's reports. Figure 1's PNG was absent from the packet folder at launch (only the PDF existed); the forensic auditor rendered the PDF and checked it, the three reviewers judged Figure 1 from its caption and Table S1. Figure 1's PNG has since been placed in the folder.

**Recommendations:** C (revise and re-review) from all three reviewers. The forensic auditor found 2 S2 and 10 S3 inconsistencies and confirmed the arithmetic of about 385 intervals, 120 percentages, 50 differences, and 60 count sums.

## Consensus concerns (raised by two or more reviewers)

| # | Concern | Raised by | Severity | Resolution |
|---|---|---|---|---|
| 1 | Natural errors were never classified by type, so inserted versus natural confounds the origin of an error with its class mix | all three reviewers | S2 | **Open (author decision).** The coders' reasons for the natural errors they called wrong are now reported (wrong detail 3, a different condition 2, only in the past 2, another coding rule 1, denied 0, differing 5). A classification of natural errors into the inserted classes needs coder time. The abstract already carries the leave-two-classes-out estimate |
| 2 | The review's accuracy is untested: 3 of 7 human-assigned codes judged correct; the planned 80% check was dropped | all three; forensic | S2 | **Partly fixed.** The interval of 3 of 7 (95% CI 15.8% to 75.0%), the direction of a possible coder bias, the achieved precision (±15.4 points against the 6 to 8 planned), and the exploratory status are stated. Enlarging the review: **open (author)** |
| 3 | The insertion method shares signals with the verifier; the unsupported class is a straw man that drives the result | methods, domain; first blind review | S2 | Disclosed in Methods, Results, and limitations; the abstract gives the result without the unsupported and negated classes. Rebuilding the insertion: **open (author; new data)** |
| 4 | The review's passages came partly from a keyword search sharing vocabulary with the verifier, in a sample stratified by that verifier's verdict | methods, domain, statistics | S2 | Limitation stated; Table S13 now gives the answers by verdict stratum: 4 of the 5 natural errors judged acceptable were in the accepted stratum. Re-judging without passages: **open (author; new data)** |
| 5 | The review's weighting was undescribed for a verdict-stratified sample | statistics; forensic | S2 | **Fixed.** The estimator is stated in Methods; Table S13 gives population, drawn, reviewed, and answered counts per generator and verdict; the 60 are a simple random sample of the 337 |
| 6 | The interval around the difference at a given share was labelled a 95% CI but varied only the share | statistics; forensic | S2 | **Fixed.** A joint bootstrap resamples the patients for the rates and for the share: three coders 7.7 points (95% CI −2.2 to 14.8), two coders 12.4 (5.9 to 17.6); the share-only range is kept beside it in Table 5 |
| 7 | The review and its estimates are post hoc and the two-of-three rule was added after the first two coders had answered; the abstract did not say so | methods, statistics, domain | S2 | **Fixed.** "Post hoc review" in the abstract; "exploratory" in Results and the first limitation; the sequence of amendments stated in Methods |
| 8 | The doubtful-code sensitivity removes codes on a verifier-correlated criterion, yet the Discussion inferred an understatement | statistics; domain | S2 | **Fixed, pending author approval (Flag F3).** Doubtful codes were rejected less often than retained ones in every class (historical 23.4% against 39.6%; negated 48.3% against 65.7%; unsupported 53.8% against 72.9%); the sentence "probably led us to understate it" is replaced by a bounded statement |
| 9 | Several "similar" or "no difference" statements lacked precision; per-generator gains, the unreadable-reply analysis, and the corrected verifiers had no intervals | statistics; forensic | S2 | **Fixed.** Each statement now gives estimates with intervals; the corrected verifiers' paired changes are 1.1 points (95% CI 0.7 to 1.6) and −1.8 (−4.4 to 0.6); H2 on valid codes is reported (gain 20.2, 18.9 to 21.5); the subgroup comparisons are counted (96, not "about 30") |
| 10 | Reproducibility gaps: seeds, digests of the reviewer models, software version, prompts of the corrected verifier and the reviewer models, amendment 3's hash | statistics; forensic; methods; domain | S2 | **Fixed.** Seeds 42 and 1 to 10; digests of all five models; Ollama 0.40.8 and the processor; all six prompts in the supplement; the hashes of amendment 3 and its note. Graphics processor: **open (author)** |
| 11 | Repository not public; AI-written study code not independently reviewed | all | S1 (the URL returns 404) | **Open (author).** Flag F1 |
| 12 | Ethics: an institutional determination should be cited | methods; first blind review | S2 | **Open (author).** Recorded earlier (`plan/irb-request-draft.md`) |
| 13 | The negated class mixes frank denial with "ruled out," which the inpatient guidelines make reportable | domain | S2 | Limitation added with the labeler's definition of denied. Splitting the class: **open (author; new analysis)** |
| 14 | The reference codes are treated as a standard; MDACE's annotation protocol is not described; "correct code" is used for reference-matching codes | domain; methods | S2 | "Correct" defined as matching the reference; the MDACE protocol is being checked against its paper for one sentence (Pending P1) |
| 15 | Figure 2's caption and curves; Figure 1's caption omitted the structural classes; the third coder's mark is hidden under the line | methods; statistics; forensic | S3 | **Fixed** |
| 16 | "Generators" should read "generator–judge pairs" in H2's post hoc analysis | methods; statistics | S3 | **Fixed** |
| 17 | Audit yield depends on the generators' precision; codes were judged as an unordered set (no principal diagnosis or sequencing) | domain; first blind review | S3 | **Fixed** (two sentences) |
| 18 | Abstract omitted the 3-of-7 result and the interval of the unclear share | domain; statistics | S3 | **Fixed** |

## Single-reviewer concerns

| Concern | Reviewer | Severity | Resolution |
|---|---|---|---|
| The verifier was tuned "against what?" — the target is not stated | domain | S3 | **Open (author, Flag F5):** the repository does not record what V3 was tuned against |
| The verifier as a pre-bill edit; position against encoder edit sets and computer-assisted coding | domain | S3 | **Open (optional, Flag F6)** |
| Report what share of negated and historical rejections rest on rule-out phrasing; did the correction change the negation rule? | domain | S2 | The corrected verifier changed 70 of 8,713 rule verdicts (resolved cue and Excludes1 only; the negation rule was not changed). Quantifying rule-out phrasing: **open (author; new analysis)** |
| For Excludes1 conflicts, report how often the verifier rejected the correct code instead of the inserted one | domain; methods | S3 | The text says this happened "sometimes"; counts are in Table S5 by rule, not by which code. **Open (S3, author)** |
| Collateral false rejections when only the inserted code is scored | methods | S3 | Disclosed for Excludes1; **open (S3)** |
| MIMIC-III documentation predates ICD-10-CM; part of the specificity disagreement may be documentation-limited | domain | S3 | **Open (optional)** |
| The power statement ignored Holm and sidedness | statistics | S3 | **Fixed** |
| κ is lower for error against not because most codes are errors | statistics | S3 | **Fixed** (sentence) |
| Codes are pooled within class and generator (records with many errors weigh more) | statistics | S3 | **Fixed** (stated); a record-weighted sensitivity analysis: **open (optional)** |
| The pilot-record counts (300 + 100 + 100) did not sum to 400 | forensic | S3 | **Fixed** (overlap stated) |
| The availability statement contradicted its own note | forensic | S1 | Same as concern 11 |
| "Unclear" exceeded "disagreed" by one code | forensic | S3 | **Fixed** |
| The "did no better" F1 sentence was off by 0.3 | forensic | S3 | **Fixed** |
| The range for "other groups" excluded the record-length group | forensic | S3 | **Fixed** |
| Table 9's caption promised differences the table lacked | forensic | S2 | **Fixed** (difference rows added) |
| The 70,670-character cutoff was unexplained; the fragile share's method was undescribed | statistics | S3 | **Fixed** |
| The two "18" unreadable counts looked like a transcription error | statistics | S3 | Verified: both are 18 in `results.json` |
| Equal-weight captions differed between tables | statistics | S3 | **Fixed** |

## Verdict

Consensus S1: one (repository). Consensus S2: thirteen; nine fixed in this round, one fixed pending the author's approval (F3), three open and each needing new data or an author decision (classifying natural errors; enlarging or repeating the review; rebuilding the insertion). The submission criterion (no open S1; every S2 resolved or answered in writing) is met once the repository is public and the author answers F2, F3, and F4 in the audit report.
