# Guide: Writing About Limitations in Your Extension Paper

## 📏 Recommended Length

### For a Conference/Journal Paper (6-10 pages):
- **Limitations Section:** 0.5 - 1 page (approximately 200-400 words)
- **Individual limitation:** 2-4 sentences each
- **Total limitations:** 3-5 items

### For Your Extension Paper (Enhanced Evidence Verification + KB Expansion):

**Recommended Structure:**
- **1 paragraph** (3-4 sentences) introducing the limitations section
- **3-4 limitations** (2-3 sentences each) = ~150-200 words
- **1 paragraph** (2-3 sentences) connecting to future work

**Total: ~250-350 words (approximately 0.5-0.75 pages)**

---

## 📝 What to Include

### 1. **Limitations You're Addressing** (Briefly acknowledge, then show improvement)
- **Evidence verification limitations** (negation, temporal logic, exclusion rules)
  - 2-3 sentences: What was missing, why it matters, how you addressed it
  - Example: "The original Hybrid-Code system used simple keyword matching for evidence verification, which could not detect negated findings (e.g., 'no sign of diabetes') or temporal relationships (e.g., 'history of' vs 'current'). This limitation could lead to false positive code assignments. In this work, we address this through enhanced evidence verification incorporating negation detection and temporal logic extraction."

### 2. **Remaining Limitations** (Be transparent)
- **Knowledge base coverage** (even after expansion)
  - 2 sentences: Current state, what's still missing
  - Example: "While we expanded the knowledge base from 257 to 1,000+ codes, this still represents only ~1.4% of the full ICD-10-CM codebook (70,000+ codes). Conditions outside the knowledge base cannot be coded, directly impacting recall."

- **Ground truth evaluation** (if not addressed)
  - 1-2 sentences: What's missing, why it matters
  - Example: "Proper evaluation against ground truth requires ICD-9 to ICD-10 mapping, which remains future work. Current metrics are based on knowledge base coverage rather than true precision/recall against human-coded labels."

- **Single institution data** (if not addressed)
  - 1-2 sentences: Current scope, generalizability concerns
  - Example: "Our evaluation is limited to MIMIC-III data from a single institution (2001-2012). Generalizability to modern practice, outpatient settings, and diverse institutions requires multi-institutional validation."

### 3. **Methodological Limitations** (If applicable)
- **Evidence verification approach** (even after enhancement)
  - 2 sentences: What the enhanced system does, what it still can't do
  - Example: "While enhanced evidence verification addresses negation and temporal logic, it does not yet capture severity gradations (mild vs severe) or contextual dependencies between codes (e.g., complications requiring primary diagnosis). These remain areas for future improvement."

---

## 🎯 Writing Strategy

### DO:
✅ **Be concise** - 2-3 sentences per limitation  
✅ **Be specific** - Use numbers and examples  
✅ **Show progress** - "While we addressed X, Y remains..."  
✅ **Connect to future work** - Link limitations to next steps  
✅ **Frame positively** - "This limitation ensures zero hallucination rate" (when true)

### DON'T:
❌ **Over-apologize** - Limitations are normal, not failures  
❌ **Be vague** - "Some limitations exist" is not helpful  
❌ **List everything** - Focus on major limitations only  
❌ **Undermine your work** - Frame limitations as trade-offs or future work

---

## 📄 Example Limitations Section (For Your Extension Paper)

### Template:

```latex
\subsection{Limitations}

Several important limitations should be acknowledged:

\begin{enumerate}
\item \textbf{Enhanced Evidence Verification Scope:} While we addressed negation detection, temporal logic, and exclusion rule enforcement, the enhanced evidence verification system does not yet capture severity gradations (mild vs severe) or contextual dependencies between codes (e.g., complications requiring primary diagnosis). Additionally, negation detection uses a simple window-based approach ($\pm 5$ words), which may miss complex negation patterns in clinical narratives. Future work will incorporate more sophisticated clinical NLP techniques (e.g., medspaCy's negation detection) and severity classification models.

\item \textbf{Knowledge Base Coverage:} Despite expanding from 257 to 1,000+ codes through automated extraction, this still represents only approximately 1.4\% of the full ICD-10-CM codebook (70,000+ codes). Conditions outside the knowledge base cannot be coded, directly impacting recall. However, this constraint ensures zero hallucination rate for covered conditions, demonstrating the precision-recall trade-off inherent in knowledge-constrained systems. The automated extraction pipeline provides a scalable path toward further expansion.

\item \textbf{Ground Truth Evaluation:} Proper evaluation against MIMIC-III ICD-9 ground truth requires ICD-9 to ICD-10 mapping, which was not implemented in this study. Current metrics (coverage, verification rate) are based on knowledge base constraints rather than true precision/recall against human-coded labels. This remains future work and will enable proper comparison with baseline methods.

\item \textbf{Single-Institution Data:} Our evaluation is limited to MIMIC-III data from a single institution's ICU population (2001--2012). Generalizability to modern ICD-10 coding, outpatient settings, and contemporary practice requires validation on diverse datasets from multiple institutions. This is addressed in our future work on multi-institutional validation.
\end{enumerate}
```

**Word count:** ~280 words  
**Page length:** ~0.5-0.6 pages (single-column)

---

## 📊 Comparison: Current vs. Extension Paper

### Current Manuscript (arXiv):
- **5 limitations** listed
- **~200 words** total
- **~0.4 pages**
- Focus: What's missing, why it matters

### Extension Paper (Recommended):
- **3-4 limitations** listed
- **~250-350 words** total
- **~0.5-0.75 pages**
- Focus: What you addressed, what remains, future work

---

## 💡 Key Principles

1. **Balance:** Not too short (looks defensive), not too long (undermines work)
2. **Specificity:** Use numbers, examples, concrete details
3. **Progress:** Show what you improved, acknowledge what remains
4. **Future work:** Connect limitations to next steps
5. **Positive framing:** When appropriate, frame limitations as design choices or trade-offs

---

## ✅ Checklist

Before submitting, ensure your limitations section:
- [ ] Is 0.5-1 page (200-400 words)
- [ ] Lists 3-5 major limitations
- [ ] Each limitation is 2-4 sentences
- [ ] Uses specific numbers/examples
- [ ] Shows progress on addressed limitations
- [ ] Acknowledges remaining limitations transparently
- [ ] Connects to future work
- [ ] Doesn't undermine your contributions
- [ ] Is honest but not apologetic

---

**Remember:** Limitations are not weaknesses—they're opportunities for future work and demonstrate scientific rigor and transparency.

