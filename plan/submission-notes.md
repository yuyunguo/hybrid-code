# Submission notes (private; not part of the manuscript)

The manuscript is an independent research paper. It does not mention earlier versions, by the author's decision (2026-12-28). The facts below belong in the submission forms instead.

## arXiv "Comments" field for 2512.23743 (approved by the author 2026-12-28)
> This version reports a new study and replaces version 2. The results in version 2 (85% coverage, 92% precision, 0% Type I hallucination, and the comparisons with other systems) are withdrawn because no saved experimental output supports them.

## JMIR cover letter, preprint disclosure (approved by the author 2026-12-28)
> A preprint of this manuscript is posted as arXiv 2512.23743. Earlier versions under that identifier described a different study, and their results have been withdrawn.

## Before posting
- arXiv support has been asked whether replacing version 2 with a new study is allowed. If not, post this paper as a new submission and withdraw 2512.23743 with the comment above.
- Code repository: **public since 2027-01-01** at https://github.com/yuyunguo/hybrid-code (default branch `master`, which is the study branch fast-forwarded). Before publication the old tag `v1.0.0`, whose tree held `data/sample_mimic_100cases.json` (100 short synthetic-looking cases that the old README labeled as de-identified MIMIC-III summaries), was deleted from the remote; no release, pull request, fork, wiki, or branch references the old history. GitHub may still serve the old commit by its hash for some time until it garbage-collects unreachable objects; if that matters, ask GitHub Support to purge it. The remote was made private again for the minutes between noticing the tag and deleting it.

## JMIR AI package (2027-01-01), in `submission/jmir/`

Built by `python3 -m study.build_docx` from the LaTeX sources; rerun it after any edit to the manuscript.

| File | Content | JMIR item |
|---|---|---|
| `manuscript.docx` | Title, abstract, keywords, main text with Tables 1 to 3 and Figures 1 and 2 inline, declarations, numbered Vancouver references (23) | Manuscript file (Word, tables inline) |
| `figure1.png`, `figure2.png` | Figures at most 1200 pixels wide | Figure uploads (type: Figure) |
| `multimedia_appendix_1.docx` | Supplement: Tables S1 to S17, the full account of the review, model settings, all prompts | Multimedia Appendix 1 |
| `multimedia_appendix_2.docx` | The CREMLS reporting checklist, each item located | Multimedia Appendix 2 (required since 2024-03-23) |
| `vancouver.csl` | The reference style used to build the bibliography | Not uploaded |

Steps still with the author: post the replacement on arXiv (2512.23743) with the approved "Comments" field above; obtain the institutional ethics determination if it is to be cited (the manuscript states that no separate review was sought); upload on the journal site; paste the cover letter (`plan/cover-letter-draft.md`). A license for the public repository has not been chosen; the manuscript does not name one.
