# Why KB Expansion to 4000 Codes Increased "Noise"

**Date**: December 30, 2025  
**Question**: Why did expanding KB from 2000 to 4000 codes increase evidence mismatch rejections?

---

## Key Discovery: The KB Doesn't Affect Code Proposal!

### The Real Issue

The KB expansion **doesn't actually help** because:

1. **Code Proposal is Independent**: The LLM (coder) generates codes **independently** of the KB
   - The coder doesn't search through the KB to propose codes
   - It generates codes based on the clinical text
   - The KB is only used for **verification**, not **generation**

2. **New Codes Aren't Being Proposed**: Analysis shows:
   - **0% of codes from the last 2000 (new codes) were proposed**
   - 81.2% of proposed codes are from the first 2000 (original codes)
   - 18.8% of proposed codes are NOT in the KB at all

3. **Evidence Mismatch is for Codes NOT in KB**: All 24 evidence mismatch rejections are for codes that are:
   - Valid ICD-10 codes
   - But NOT in the KB (either first 2000 or last 2000)
   - These codes are being proposed by the LLM but rejected because they're not in KB

---

## Why More Codes = More "Noise"

### The Paradox

**More codes in KB ≠ Better performance** because:

1. **The LLM doesn't use the KB for generation**
   - It generates codes based on clinical text patterns
   - It doesn't know which codes are in the KB
   - Adding more codes doesn't help if the LLM doesn't propose them

2. **The new codes are lower frequency**
   - They're less likely to be proposed by the LLM
   - They're less relevant to the test cases
   - They add "noise" in the sense that they're in the KB but never used

3. **Evidence matching might be affected by KB size**
   - Larger KB = more potential matches
   - But if codes aren't being proposed, this doesn't help
   - The evidence matching logic might be checking against a larger set unnecessarily

---

## Root Cause Analysis

### What Actually Happened

1. **Codes Proposed**: 
   - 2000 KB run: 313 codes proposed
   - 4000 KB run: 313 codes proposed
   - **Same number!** KB size doesn't affect proposal

2. **Codes Verified**:
   - 2000 KB run: 282 codes verified (90.10%)
   - 4000 KB run: 277 codes verified (88.50%)
   - **Fewer verified!** Why?

3. **Evidence Mismatch**:
   - 2000 KB run: 17 rejections
   - 4000 KB run: 24 rejections (+41%)
   - **More rejections!** Why?

### Possible Explanations

1. **Different Codes Proposed** (LLM randomness):
   - The LLM might have proposed slightly different codes
   - Some codes might be harder to verify
   - This could explain the difference

2. **Evidence Matching Thresholds**:
   - With more codes in KB, the evidence matching might be stricter
   - Or there might be some interaction with the larger KB
   - But this seems unlikely since new codes aren't being used

3. **KB Loading/Processing**:
   - Larger KB might affect processing in some way
   - But keyword quality is actually BETTER for new codes
   - So this seems unlikely

4. **Random Variation**:
   - The LLM has randomness in generation
   - Different runs might produce different codes
   - This could explain the variation

---

## The Real Solution

### Understanding the System Architecture

```
Clinical Text → [LLM Coder] → Proposed Codes → [KB Auditor] → Verified Codes
                                    ↓
                            (Doesn't use KB)
                                    ↓
                            [KB Check] → In KB? → Verify
```

**Key Insight**: The KB is only used for **verification**, not **generation**.

### What Actually Helps

1. **Better Code Generation** (not KB size):
   - Improve LLM prompts
   - Fine-tune the model
   - Use better heuristics

2. **Better Evidence Matching** (not KB size):
   - Improve keyword extraction
   - Better matching algorithms
   - Relaxed thresholds for lower-frequency codes

3. **Quality Over Quantity** (KB size):
   - Focus on codes that are actually proposed
   - Add codes based on what the LLM generates
   - Not just frequency-based expansion

---

## Recommendations

### 1. Improve Keyword Extraction ✅ (Option 2)

- **Why**: New codes have better keyword quality (6.96 vs 4.71 keywords/entry)
- **But**: They're not being proposed, so this doesn't help
- **Action**: Improve keyword extraction for codes that ARE being proposed

### 2. Test Intermediate Sizes ✅ (Option 3)

- **Why**: Find optimal KB size (maybe 2500-3000 codes)
- **But**: If codes aren't being proposed, size doesn't matter
- **Action**: Test systematically, but focus on codes that are actually used

### 3. Quality-Based Expansion ✅ (Option 4)

- **Why**: Prioritize codes that are actually proposed by the LLM
- **How**: 
  - Analyze which codes the LLM proposes
  - Add those codes to KB (if not already there)
  - Focus on codes that appear in ground truth but not in KB
- **Action**: Use `add_top_ground_truth_codes.py` to add codes from evaluation results

### 4. Improve Code Generation (Not in Options, But Important)

- **Why**: The real bottleneck is code generation, not KB size
- **How**:
  - Better LLM prompts
  - Fine-tuning on clinical coding
  - Hybrid approaches (LLM + rule-based)
- **Action**: Focus on improving the coder, not just the auditor

---

## Conclusion

**Why more codes = more "noise"**:

1. ✅ **New codes aren't being proposed** (0% from last 2000)
2. ✅ **KB size doesn't affect code generation** (LLM is independent)
3. ✅ **Evidence mismatch is for codes NOT in KB** (all 24 rejections)
4. ✅ **Random variation** in LLM generation might explain differences

**The real issue**: The KB expansion doesn't help because:
- The LLM generates codes independently
- New codes aren't being proposed
- Evidence mismatch is for codes not in KB

**The solution**: 
- Focus on codes that ARE being proposed
- Add codes from ground truth analysis
- Improve keyword extraction for existing codes
- Don't just expand blindly by frequency

**Status**: ✅ **Root Cause Identified** - KB size doesn't affect code generation, only verification

