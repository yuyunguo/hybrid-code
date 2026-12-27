# Literature search before the analysis plan

**Date:** 2026-12-26. **Question:** Has any study compared how often verifiers of automated ICD codes catch planted errors versus naturally occurring ones?

**Searched:** PubMed (2 queries, 64 and 23 records; only 24 records were opened, chosen by search rank and recency, so 63 were not screened), Consensus (1 query, top 3 only), and web search (4 queries, mainly arXiv, medRxiv, and publisher pages). Earlier searches on 2026-12-25 are listed in the design document. Google Scholar, Scopus, and Embase were not searched. This is a targeted search, not a systematic review. Before submission, repeat it and screen every PubMed record.

## Closest work

| Study | What it does | What it leaves open |
|---|---|---|
| Mind the Gap (Sa et al., arXiv 2612.23415, ML4H 2026 Findings) | An LLM verifier with evidence quotes for ICD codes on MIMIC-III and MIMIC-IV; identifies the verifier as the bottleneck | No planted errors; no coder reviewed its false positives |
| Evidence-Grounded LLM Validation of MIMIC-IV ICD Labels (Abu Dayeh et al., 2026, doi 10.3233/SHTI260328) | An LLM checks charted codes against notes, and models are retrained on the cleaned labels | The abstract reports no accuracy for the checker and no planted errors |
| LLM-assisted clinical coding audit (Int J Med Inform 2026, doi 10.1016/j.ijmedinf.2026.106605) | Audits benchmark labels with an LLM pipeline | Shows label errors matter; planted versus natural errors not mentioned in the abstract |
| Fact-Controlled Diagnosis of Hallucinations (BN et al., arXiv 2506.00448) | **Compares** planted and natural hallucinations in medical summaries; results on planted errors did not reliably predict results on natural ones | Not ICD coding; scores summaries by correlation, not by accept-or-reject decisions |
| Synthetic Error Injection Fails to Elicit Self-Correction (Wu et al., arXiv 2512.02389) | Injected versus model-made reasoning errors | Not clinical |
| Empirical Analysis of Factual Errors (Iwamoto et al., arXiv 2606.27959) | Synthetic versus real newspaper corrections | Not clinical |
| Toward Better Assessment of LLMs in Clinical Error Detection (Zhang and Beheshti, PMLR 340, 2026; PMID 43128328) | Shows injected-error benchmarks can hide weak discrimination | No natural errors; not ICD coding |

Not read: PeerJ cs-4079 (evidence-guided verification for ICD-10-CM; the site refused access). **Read it before any novelty statement is final.** Only the hallucination study (BN et al.) was read in full, and Mind the Gap in large part. The others were read as abstracts.

## What we can claim
- **Supported so far:** "To the best of our knowledge, this is the first study to compare verifier sensitivity to planted and natural errors in ICD-10-CM coding within the same charts."
- **Not supported:** that a gap between planted and natural errors is itself a new idea. It is known in other tasks and must be cited.
