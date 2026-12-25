# Evaluation Methods Comparison: Option 1 vs Option 2

**Date**: December 31, 2025  
**Status**: Analysis Complete - Decision Pending  
**Production Run**: 500 cases

---

## Executive Summary

Two evaluation methods have been tested for calculating precision, recall, and F1 score when comparing ICD-9 ground truth codes to ICD-10 predictions. Both methods have been implemented and analyzed. A decision on which method to use in the research paper is pending.

---

## Methods Tested

### Option 1: Condition-Level Matching

**Approach**: Count a match if ANY mapped ICD-10 code is predicted for each ICD-9 code.

**How It Works**:
- Each ICD-9 code can map to multiple ICD-10 codes
- If the system predicts ANY of the mapped codes, it counts as a match
- More clinically meaningful (identifies condition correctly)

**Example**:
- Ground Truth: ICD-9 "250.00" (Diabetes)
- Maps to: [E11.9, E11.65, E11.649, E11.8, E11.21]
- System predicts: E11.9
- **Result**: 1 TP, 0 FN ✅ (Condition correctly identified)

### Option 2: Simple One-to-One Mapping

**Approach**: Each ICD-9 code maps to ONE primary ICD-10 code. Direct code-to-code comparison.

**How It Works**:
- Each ICD-9 code maps to ONE primary ICD-10 code
- Only exact matches with the primary code count
- Simple and straightforward

**Example**:
- Ground Truth: ICD-9 "250.00" (Diabetes)
- Maps to: ICD-10 "E11.9" (primary mapping)
- System predicts: E11.9
- **Result**: 1 TP ✅ (Direct match)

**If system predicts different code**:
- System predicts: E11.65
- **Result**: 1 FP, 1 FN (No match with primary code)

---

## Metrics Comparison

| Metric | Option 1 (Condition-Level) | Option 2 (Simple One-to-One) | Difference |
|--------|---------------------------|------------------------------|------------|
| **Precision** | 50.26% | 3.02% | -47.24% |
| **Recall** | 9.92% | 0.65% | -9.27% |
| **F1 Score** | 16.57% | 1.06% | -15.51% |
| **True Positives** | 96 | 6 | -90 |
| **False Positives** | 95 | 193 | +98 |
| **False Negatives** | 872 | 923 | +51 |

---

## Detailed Metrics

### Option 1: Condition-Level Matching

```
Precision: 50.26%
Recall: 9.92%
F1 Score: 16.57%

Breakdown:
  True Positives: 96 (conditions matched)
  False Positives: 95
  False Negatives: 872 (conditions not matched)
```

**Additional Metrics**:
- Verification Rate: 90.57%
- Partial Match Rate: 26.20%
- Total Cases: 500

### Option 2: Simple One-to-One Mapping

```
Precision: 3.02%
Recall: 0.65%
F1 Score: 1.06%

Breakdown:
  True Positives: 6
  False Positives: 193
  False Negatives: 923
```

**Additional Metrics**:
- Verification Rate: 90.57% (same)
- Partial Match Rate: 26.20% (same)
- Total Cases: 500 (same)

---

## Why Option 2 Has Lower Metrics

**The Issue**: The system often predicts valid ICD-10 codes that are correct for the condition, but they're not the "primary" code in the simple mapping.

**Example**:
- Ground Truth: ICD-9 "250.00" → Primary: "E11.9"
- System predicts: "E11.65" (also valid for diabetes)
- **Option 1**: ✅ Match (condition identified)
- **Option 2**: ❌ No match (not the primary code)

**Result**: Option 2 penalizes the system for predicting valid codes that aren't the primary mapping, leading to much lower metrics.

---

## Trade-offs

### Option 1: Condition-Level Matching

**Advantages**:
- ✅ Higher metrics (50.26% precision, 9.92% recall)
- ✅ More clinically meaningful
- ✅ Better reflects actual system performance
- ✅ Fair evaluation (doesn't penalize for code variants)
- ✅ Standard in clinical coding literature

**Disadvantages**:
- ⚠️ More complex to explain
- ⚠️ Requires understanding of one-to-many mapping
- ⚠️ May confuse readers
- ⚠️ Needs clear explanation in paper

### Option 2: Simple One-to-One Mapping

**Advantages**:
- ✅ Simpler to explain
- ✅ Direct code-to-code comparison
- ✅ Easier for readers to understand
- ✅ Clear and straightforward
- ✅ Standard approach in evaluation literature

**Disadvantages**:
- ⚠️ Much lower metrics (3.02% precision, 0.65% recall)
- ⚠️ May underestimate performance
- ⚠️ Strict matching (only primary codes)
- ⚠️ Penalizes valid predictions

---

## Recommendations

### For Clarity: Option 2

If your priority is **clarity and ease of explanation**:
- ✅ Use **Option 2** (Simple One-to-One Mapping)
- ✅ Easier for readers to understand
- ✅ Simple explanation: "Each ICD-9 code maps to one primary ICD-10 code"
- ⚠️ But acknowledge that metrics are lower because the system predicts valid codes that aren't the primary mapping

**Suggested Text for Paper**:
> "We use simple one-to-one mapping, where each ICD-9 code maps to one primary ICD-10 code. The system often predicts valid ICD-10 codes that are correct for the condition but not the primary mapping code. Using condition-level matching (where any valid mapped code counts as a match) yields higher metrics (50.26% precision, 9.92% recall), but we report strict code-level matching for clarity."

### For Accuracy: Option 1

If your priority is **accurate performance representation**:
- ✅ Use **Option 1** (Condition-Level Matching)
- ✅ Better reflects actual system performance
- ✅ More clinically meaningful
- ⚠️ But requires explaining the one-to-many mapping logic

**Suggested Text for Paper**:
> "We use condition-level matching, where a match is counted if the system predicts any valid ICD-10 code that maps to the ground truth ICD-9 code. This is more clinically meaningful because identifying the condition is what matters, not predicting the exact primary mapping code. Each ICD-9 code can map to multiple ICD-10 codes (average 6.54 codes per ICD-9), and we count a match if any of these mapped codes is predicted."

---

## Implementation Status

### ✅ Completed

1. **Option 1 Implementation**: Condition-level matching implemented in `src/evaluation.py`
2. **Option 2 Implementation**: Simple one-to-one mapping implemented in `src/evaluation.py`
3. **Both Methods Tested**: Full analysis on 500-case production run
4. **Metrics Calculated**: All metrics calculated for both methods
5. **Comparison Document**: Comprehensive comparison created

### ⏳ Pending Decision

1. **Which Method to Use**: Decision needed on Option 1 vs Option 2
2. **Paper Text**: Need to write explanation text for chosen method
3. **Final Metrics**: Need to finalize which metrics to report

---

## Code Implementation

### Current Implementation

The evaluation code in `src/evaluation.py` currently uses **Option 2** (simple one-to-one mapping) by default:

```python
# Code-level metrics (using simple one-to-one mapping for clarity)
code_metrics = calculate_code_level_metrics(
    all_final_codes, 
    flattened_gt,
    code_mapping=None,  # Don't use one-to-many mapping
    simple_mapping=simple_mapping  # Use simple one-to-one mapping
)
```

### To Switch to Option 1

Change the evaluation call to:

```python
# Code-level metrics (using condition-level matching)
code_metrics = calculate_code_level_metrics(
    all_final_codes, 
    flattened_gt,
    code_mapping=icd9_to_icd10_mapping,  # Use one-to-many mapping
    simple_mapping=None  # Don't use simple mapping
)
```

---

## Files and References

### Analysis Files

- `results/comparison_option1_vs_option2.md`: Detailed comparison
- `results/analysis_final_production_run.md`: Option 1 analysis
- `results/analysis_option2_final.md`: Option 2 analysis
- `results/final_metrics_condition_level.md`: Option 1 metrics

### Code Files

- `src/evaluation.py`: Evaluation implementation (currently Option 2)
- `src/utils_icd_mapping.py`: Mapping utilities

---

## Next Steps

1. **Review Comparison**: Review the detailed comparison document
2. **Make Decision**: Choose Option 1 or Option 2 based on priorities
3. **Update Code**: If needed, switch evaluation method in `src/evaluation.py`
4. **Write Paper Text**: Draft explanation text for chosen method
5. **Finalize Metrics**: Update paper with final metrics

---

## Summary

**Status**: Both methods have been tested and documented. A decision on which method to use in the research paper is pending.

**Key Finding**: Option 2 (simple one-to-one mapping) produces much lower metrics (3.02% precision, 0.65% recall) compared to Option 1 (50.26% precision, 9.92% recall) because it only counts exact primary code matches, while Option 1 counts any valid mapped code as a match.

**Recommendation**: 
- For **clarity**: Use Option 2 with explanation
- For **accuracy**: Use Option 1 with clear explanation

**Action Required**: Decision needed on which method to use in the research paper.

---

**Document Created**: December 31, 2025  
**Status**: ✅ **DOCUMENTED - READY FOR DECISION**

