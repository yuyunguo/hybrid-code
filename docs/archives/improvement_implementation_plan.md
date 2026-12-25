# Performance Improvement Implementation Plan

**Date**: December 30, 2025  
**Current**: 89.58% verification rate, 32 rejections  
**Target**: >92% verification rate, <25 rejections

---

## 🎯 Priority Improvements

### 1. Fix Empty Keywords (Critical - Highest Impact) 🔴

**Problem**: Many codes have empty keywords `[]`, causing evidence mismatch rejections.

**Root Cause Analysis**:
- Codes not in KB: Keyword extraction from official description is too simple (line 217)
- Codes in KB: Some may have empty keywords in KB
- Extraction logic: May fail for certain code types

**Solution**:

#### A. Improve Keyword Extraction for Codes Not in KB

**Current Code** (line 217):
```python
keywords = [w.lower() for w in kb_description.split() if len(w) > 3]
```

**Improved Code**:
```python
# Use the same improved extraction logic as for KB codes
keywords = self._extract_keywords_from_description(kb_description)
```

#### B. Ensure All KB Codes Have Keywords

**Action**: Add validation/regeneration of keywords for codes with empty keywords.

#### C. Relax Evidence Matching for Codes with No Keywords

**Current**: Codes with no keywords are accepted by default (line 481), but may still be rejected.

**Improvement**: Make this more explicit and handle edge cases better.

**Expected Impact**: 
- Reduce evidence mismatch: 18 → 10-12 rejections (-6 to -8)
- Improve verification rate: +1.5-2%

---

### 2. Improve Negation Detection (Medium Impact) 🟡

**Problem**: False positive negations (14 rejections).

**Current Confidence Threshold**: 0.8 (line ~380 in enhanced_auditor.py)

**Solutions**:

#### A. Increase Confidence Threshold

**Change**: 0.8 → 0.85 or 0.9

**Location**: `src/enhanced_auditor.py` (negation check)

**Code Change**:
```python
# Current
if neg_result.is_negated and neg_result.confidence >= 0.8:

# Improved
if neg_result.is_negated and neg_result.confidence >= 0.85:
```

#### B. Add Exception Rules for Common False Positives

**Add to common codes or create exception list**:
- A41.9 (sepsis) - often false positive
- J18.9 (pneumonia) - often false positive
- I10 (hypertension) - often false positive
- K74.60 (cirrhosis) - often false positive

**Code Change**: Add exception check before negation rejection.

**Expected Impact**:
- Reduce negation rejections: 14 → 8-10 (-4 to -6)
- Improve verification rate: +1-1.5%

---

### 3. Add Missing Codes to KB (Medium Impact) 🟡

**Problem**: 24 codes not in KB are being rejected.

**Top Codes to Add**:
1. I45.10 (2 rejections) - Unspecified right bundle-branch block
2. R00.1, R00.2, R01.1 - Cardiac symptoms
3. G80.0 - Cerebral palsy
4. Z37.2 - Twins, both liveborn
5. D68.9 - Coagulation defect
6. I65.9, I65.1 - Cerebrovascular occlusion
7. N76.4 - Other specified inflammation of vagina and vulva

**Action**: Use `add_top_ground_truth_codes.py` or manual addition.

**Expected Impact**:
- Reduce evidence mismatch: -3-5 rejections
- Improve verification rate: +0.5-1%

---

### 4. Expand Common Codes List (Low Impact) 🟢

**Current**: 28 common codes with relaxed thresholds.

**Add Frequently Proposed Codes**:
- I45.10, R00.1, R00.2, R01.1 (if added to KB)
- Other frequently proposed codes from evaluation

**Expected Impact**: +0.3-0.5% verification rate

---

## 🚀 Implementation Steps

### Step 1: Fix Empty Keywords (30 minutes)

1. **Improve keyword extraction for codes not in KB**
   - Create `_extract_keywords_from_description()` method
   - Use same logic as KB codes
   - Update line 217

2. **Add fallback for codes with empty keywords**
   - Ensure extraction always produces keywords
   - Add validation

3. **Test**: Run on sample cases

### Step 2: Improve Negation Detection (20 minutes)

1. **Increase confidence threshold**
   - Change 0.8 → 0.85
   - Test impact

2. **Add exception rules** (optional)
   - Create exception list
   - Check before negation rejection

3. **Test**: Run on sample cases

### Step 3: Add Missing Codes (20 minutes)

1. **Identify top codes to add**
   - Use analysis results
   - Prioritize by frequency

2. **Add to KB**
   - Use expansion script or manual
   - Ensure proper keywords

3. **Test**: Verify codes are in KB

### Step 4: Test and Validate (20 minutes)

1. **Run evaluation**
   - Test on 50 cases
   - Compare results

2. **Analyze improvements**
   - Check verification rate
   - Check rejection breakdown

**Total Time**: ~1.5 hours  
**Expected Improvement**: +2-3% verification rate, -8-12 rejections

---

## 📊 Success Criteria

After improvements:

- ✅ **Verification Rate**: >92% (target: 92-93%)
- ✅ **Total Rejections**: <25 (target: 20-24)
- ✅ **Evidence Mismatch**: <12 (target: 10-12)
- ✅ **Negation**: <10 (target: 8-10)

---

## 🎯 Recommendation

**Start with Step 1 (Fix Empty Keywords)** - Highest impact, relatively easy to implement.

Then proceed with Steps 2-3 if needed.

Would you like me to implement these improvements?

