# Cover letter draft, JMIR AI

Dear Editor,

Please consider our manuscript, "Inserted Errors Versus a Model's Own Disagreements: A Test of Rule-Based Verification for AI-Assisted ICD-10-CM Coding," as an Original Paper in JMIR AI.

Language models that assign diagnosis codes are often paired with a verifier, a safety check that rejects codes that appear wrong. Verifiers are commonly tested with inserted errors, wrong codes that researchers add on purpose, because such errors are cheap and their labels are known. It was not known whether a test built this way predicts how a verifier handles the errors that the models make on their own. We compared the two in the same hospital records, under an analysis plan fixed before the test records were opened.

Among valid ICD-10-CM codes, a rule-based verifier rejected 47.3% of inserted errors and 32.6% of the natural errors of two language models (difference 14.7 percentage points, 95% CI 10.6 to 18.9). In a post hoc analysis, three of the four inserted classes had been placed on a signal that a rule of the verifier also detects, and every verifier we tested rejected these classes more than natural errors (12.5 to 54.7 points); the fourth class, wrong specificity, which no rule of the verifier resolves, was rejected less than natural errors by the rule-based verifier (difference −6.4 points, 95% CI −12.2 to −0.5). An inserted-error test of this kind therefore shows that a verifier implements its own rules, not how it handles the errors a coding model makes. Adding a language model to the rules caught more natural errors but rejected more correct codes than a preset margin allowed, and the rules removed 337 correct and 404 wrong codes from a trained classifier, lowering its F1 from 0.56 to 0.54. A small, exploratory review of 60 codes by three certified inpatient coders judged 19.5% (95% CI 4.8% to 35.6%) of the natural errors acceptable codes, so the labels remain a source of uncertainty, which the paper states with its size and its limits.

The paper's contribution is a lesson for anyone who evaluates AI for clinical coding: inserted errors should be sorted by whether they share a rule with the verifier, and verifiers should be tested on the errors of the systems they will check and on an accurate coder's output, with the correct codes they reject. We think this fits JMIR AI's interest in how language-model systems for health care should be evaluated.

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
