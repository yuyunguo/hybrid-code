# Cover letter draft, JMIR AI

Dear Editor,

Please consider our manuscript, "Inserted Errors Versus Disagreements With Human Coders in Testing Safety Checks for AI-Assisted Medical Coding: Comparative Evaluation Study," as an Original Paper in JMIR AI.

Language models that assign diagnosis codes are often paired with a verifier, a safety check that rejects codes that appear wrong. Verifiers are commonly tested with inserted errors, wrong codes that researchers add on purpose, because such errors are cheap and their labels are known. It was not known whether a test built this way predicts how a verifier handles the errors that the models make on their own. We compared the two in the same hospital records, under an analysis plan fixed before the test records were opened.

Among valid ICD-10-CM codes, a rule-based verifier rejected 47.3% of inserted errors and 32.6% of the natural errors of two language models (difference 14.7 percentage points, 95% CI 10.6 to 18.9). The difference came from two classes of inserted errors that the insertion procedure had built the way the verifier's own rules work; without them, there was no clear difference (−3.5 points, 95% CI −8.9 to 2.1). Adding a language model to the rules caught more natural errors but rejected more correct codes than a preset margin allowed. A small, exploratory review of 60 codes by three certified inpatient coders judged 19.5% (95% CI 4.8% to 35.6%) of the natural errors acceptable codes, so the labels remain a source of uncertainty, which the paper states with its size and its limits.

The paper's contribution is a lesson for anyone who evaluates AI for clinical coding: a verifier should be tested on the errors of the systems it will check, with results shown by error class and with the share of correct codes rejected. We think this fits JMIR AI's interest in how language-model systems for health care should be evaluated.

The analysis plans, with three dated amendments, were sealed by hash before the analyses they governed, and the deviations are reported in the paper. The code, tests, and plans are public at https://github.com/yuyunguo/hybrid-code, where the sealed plan files match the hashes printed in the manuscript. The CREMLS reporting checklist is provided as Multimedia Appendix 2 and the supplementary material as Multimedia Appendix 1.

A preprint of this manuscript is posted as arXiv 2512.23743. Earlier versions under that identifier described a different study, and their results have been withdrawn.

The manuscript is not under review elsewhere. The study used deidentified MIMIC data under signed data use agreements. The research received no external funding, and the author declares no conflicts of interest. The use of AI tools in the study and in preparing the manuscript is disclosed in the manuscript.

Sincerely,
Yunguo Yu, MD

---
Before sending:
- The preprint paragraph is true only after the new version is posted on arXiv.
- Confirm degrees, affiliation, and corresponding address.
- If an institutional ethics determination is obtained before submission, add one sentence naming it.
