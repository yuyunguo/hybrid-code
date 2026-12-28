# Citation audit, manuscript v3

**Date:** 2026-12-28. **File:** `manuscript_v3/references.bib`. **Cited entries:** 20. **Method:** title, first author, number of authors, year, volume, and first page compared with Crossref, OpenAlex, DataCite, arXiv, and PubMed.

**Result: 20 VALID, 0 WARNING, 0 ERROR.** One uncited entry (`cremls`, 10.2196/52508) is also valid and is kept for the reporting checklist.

| Key | Label | Sources that match |
|---|---|---|
| mimic3, mimic4, mdace, edin, plmicd, negex, soroush, qiu, abudayeh, khadka | VALID | Crossref, OpenAlex |
| gemma3, gptoss, phi4, mindgap, bn, wu | VALID | DataCite, arXiv, OpenAlex |
| yuan, hart | VALID | Crossref, OpenAlex |
| wang | VALID | Crossref, PubMed (PMID 41670956), OpenAlex |
| zhang | VALID | PubMed (PMID 43128328), OpenAlex |

`gptoss`: DataCite lists 127 creators and the entry has 126, because DataCite counts the colon in "OpenAI:" as a person.

## Do the sources support what the paper says?

| Key | Statement in the paper | Read | Verdict |
|---|---|---|---|
| soroush | Language models often return wrong or nonexistent codes | Abstract | Supported (ICD-10-CM exact match at most 33.9%; "fabricated information") |
| bn | Results on planted hallucinations did not reliably predict results on natural ones | Full text | Supported |
| wu | Error correction degraded from synthetic to the models' own errors | Abstract | Supported |
| zhang | Benchmarks are typically built by injecting errors; most models could not tell the pair apart | Abstract | Supported (13 of 15 models) |
| mindgap | The verifier is the main bottleneck | Full text, most | Supported |
| qiu | Accuracy reported after verification; 82% of reviewed removals correct (81.95%); residual errors 22% adjacent or over-specific (22.11%), 16% history vs active (16.08%) | Full text, main sections | Supported. "Must cite evidence" did not fit its verifier and was reworded |
| abudayeh, khadka | Language models audit codes already assigned in research datasets | Abstracts | Supported |
| yuan | Two settings; accuracy in the first, overall coding accuracy in the second | Full text, in part | Supported |
| hart | 93.8% to 99.0% accuracy on synthetic cases; recall 61.8% to 87.7% on real reports | Abstract | Supported (different measures, and the paper says so) |
| wang | 84.6% of assigned codes judged valid | Abstract | Supported |
| mimic3, mimic4 | Review boards approved the work and waived consent | Full-text sentences (Europe PMC) | Supported |

Dropped: Iwamoto et al. (2606.27959), because its abstract does not report a gap between synthetic and real errors.

**Self-citation:** none.
