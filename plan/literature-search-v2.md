# Literature search before submission

**Date:** 2026-12-28. **Question:** Has any study compared how often verifiers of automated ICD codes catch inserted errors versus naturally occurring ones? **Type:** targeted search, not a systematic review.

| Source | Query topic | Hits | Titles screened |
|---|---|---|---|
| PubMed P1 | ICD or medical coding AND language models AND verification, validation, audit, or hallucination | 90 | all |
| PubMed P2 | synthetic, injected, inserted, or seeded errors AND clinical text or error detection | 9 | all |
| PubMed P3 | ICD coding AND inserted-error terms | 0 | - |
| arXiv A1 to A5 | ICD verification; synthetic versus natural errors; synthetic or natural hallucinations; clinical error detection; ICD hallucination | 17, 13, 24, 34, 26 | all |
| OpenAlex O1 to O3 | plain-language versions of the question | 2282, 449, 17589 | top 50 each |
| Consensus | 2 questions | - | top 3 each |
| Web | 2 extended searches | - | first page |

339 unique titles were screened by one AI reviewer. Abstracts were read when a title was close. Embase, Scopus, and Google Scholar were not searched.

## Result
**No study found compares a verifier's sensitivity to inserted and natural errors in ICD-10-CM coding.** The "first study" sentence stays, with "to the best of our knowledge".

## New close work, now cited
| Study | Why it matters | Read |
|---|---|---|
| Yuan et al, EMNLP Industry 2025 (10.18653/v1/2025.emnlp-industry.12) | **Closest.** Tests ICD-10-CM verification on sets of related codes and on model output, but does not compare error detection between them | Full text, in part |
| Wang et al, JAMIA 2026 (10.1093/jamia/ocag008) | A language model judged 84.6% of assigned MIMIC-IV codes valid, so our reference codes are imperfect | Abstract |
| Hart and Bergamaschi, JAMIA Open 2026 (10.1093/jamiaopen/ooag016) | Accuracy fell from synthetic to real pathology reports | Abstract |

Seen, not cited: Guo et al, arXiv 2612.40022 (language models accept look-alike nonexistent codes); radiology and pathology report studies that use synthetic errors only.

**Qiu et al, PeerJ cs-4079:** read in full on 2026-12-28 from the author's copy. It has no inserted-error test. It reports F1 with and without the verifier and a manual review of removed codes (81.95% true rejections, table S1 of that paper). The "first study" claim stands.
