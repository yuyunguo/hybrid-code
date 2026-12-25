# Error Taxonomy for Clinical Coding

This document defines a hierarchical taxonomy for categorizing errors in clinical coding systems. This taxonomy is used for systematic error analysis and comparison of baseline methods.

## Error Taxonomy Structure

### Level 1: Major Error Categories

1. **False Positive (FP) Errors** - Incorrect codes predicted
2. **False Negative (FN) Errors** - Correct codes not predicted
3. **False Negative (FN) Errors** - Incorrect codes not predicted (actually meant: codes predicted that shouldn't be)

### Level 2: Error Subcategories

#### 1. False Positive (FP) Errors

**1.1 Semantically Incorrect**
- Predicted code is medically incorrect for the clinical context
- Example: Predicting diabetes codes for a patient without diabetes

**1.2 Too Specific**
- Predicted code is more specific than warranted by the clinical evidence
- Example: Predicting "Type 2 diabetes with mild renal complications" when only "Type 2 diabetes" is documented

**1.3 Too General**
- Predicted code is too general when more specific codes are warranted
- Example: Predicting "Unspecified heart failure" when "Heart failure with reduced ejection fraction" is documented

**1.4 Unrelated Condition**
- Predicted code for a completely unrelated medical condition
- Example: Predicting fracture codes for a pneumonia case

**1.5 Temporal Mismatch**
- Predicted code for a condition that is not current or not in the appropriate time window
- Example: Predicting current pregnancy codes for a post-menopausal patient

#### 2. False Negative (FN) Errors

**2.1 Missing Major Condition**
- Failed to predict a major, clinically significant condition
- Example: Missing myocardial infarction in a patient with chest pain

**2.2 Missing Comorbidity**
- Failed to predict important comorbidities
- Example: Missing chronic kidney disease in a diabetic patient

**2.3 Missing Specificity**
- Predicted code exists but lacks required specificity
- Example: Predicting "Heart failure" without specifying type when sufficient evidence exists

**2.4 Under-documentation Assumption**
- Error due to insufficient documentation in clinical notes (not a system error per se)
- Example: Condition not documented in notes, so system cannot predict it

**2.5 Contextual Miss**
- Clinical evidence present but not recognized by the system
- Example: "History of atrial fibrillation" not recognized as current diagnosis

#### 3. False Negative (FN) Errors (Alternative Interpretation)

**Note**: The original taxonomy has "False Negative" listed twice. The third category should be:

**3. Code Prediction Errors**

**3.1 Hallucination**
- System generates codes not supported by any clinical evidence
- Example: Predicting codes for conditions never mentioned in clinical history

**3.2 Negation Failure**
- System predicts codes that should be negated
- Example: Predicting "peptic ulcer" when notes say "no peptic ulcer"

**3.3 Past History Confusion**
- System predicts codes for historical conditions as current
- Example: Predicting "appendicitis" for patient with remote appendectomy

### Level 3: Specific Error Types

For each subcategory, we define specific error types:

#### 1.1.1 Semantic Mismatch
- Anatomical mismatch (wrong body system)
- Etiological mismatch (wrong cause)
- Severity mismatch (wrong severity level)

#### 1.1.2 Logical Contradiction
- Codes that contradict other predicted codes
- Codes that contradict documented findings

#### 2.1.1 Critical Condition Miss
- Life-threatening conditions not predicted
- Emergency conditions not predicted

#### 2.1.2 Chronic Condition Miss
- Long-term conditions not predicted
- Ongoing conditions not predicted

#### 2.3.1 Lateral Specificity
- Missing side (left/right) specification
- Missing artery (coronary/cerebral) specification

#### 2.3.2 Temporal Specificity
- Missing acute/chronic specification
- Missing initial/subsequent specification

#### 3.2.1 Explicit Negation
- Explicit negative phrases ("no evidence of", "denies")
- Negative affirmations ("ruled out", "excluded")

#### 3.2.2 Conditional Negation
- Hypothetical conditions
- Differential diagnosis not confirmed

## Error Severity Classification

**Critical Errors**
- Errors affecting patient safety or treatment
- Missing life-threatening conditions
- Incorrect critical procedures

**Major Errors**
- Errors affecting clinical decision-making
- Missing major chronic conditions
- Incorrect comorbidities

**Minor Errors**
- Errors with limited clinical impact
- Missing minor comorbidities
- Incorrect non-critical conditions

## Clinical Domain-Specific Error Categories

### Cardiovascular
- Missing myocardial infarction codes
- Incorrect heart failure classification
- Missing arrhythmia codes

### Respiratory
- Incorrect pneumonia classification
- Missing COPD exacerbations
- Incorrect asthma severity

### Endocrine
- Incorrect diabetes type
- Missing diabetes complications
- Incorrect thyroid disorders

### Infectious Disease
- Incorrect organism specification
- Missing sepsis codes
- Incorrect antibiotic resistance

## Error Attribution

**System Errors**
- Errors due to algorithm limitations
- Errors due to model performance
- Errors due to preprocessing

**Data Errors**
- Errors due to input data quality
- Errors due to missing information
- Errors due to ambiguous documentation

**Ambiguity Errors**
- Errors due to genuine clinical ambiguity
- Errors due to conflicting documentation
- Errors due to evolving clinical picture

## Usage Guidelines

When categorizing errors:
1. Use the most specific category possible
2. If multiple categories apply, categorize under primary cause
3. Document the rationale for classification
4. Use severity classification to prioritize error analysis

## Examples

### Example 1: False Positive - Too Specific
**Clinical Note**: "Patient has Type 2 diabetes"
**Predicted Code**: E11.3X (Type 2 diabetes with mild renal complications)
**Actual Code**: E11.9 (Type 2 diabetes without complications)
**Error Category**: 1.2 - Too Specific
**Severity**: Minor

### Example 2: False Negative - Missing Major Condition
**Clinical Note**: "Patient admitted with acute myocardial infarction"
**Predicted Code**: (None)
**Actual Code**: I21.9 (Acute myocardial infarction, unspecified)
**Error Category**: 2.1.1 - Critical Condition Miss
**Severity**: Critical

### Example 3: False Positive - Negation Failure
**Clinical Note**: "No evidence of pulmonary embolism on CT"
**Predicted Code**: I26.9 (Pulmonary embolism)
**Actual Code**: (None)
**Error Category**: 3.2.1 - Explicit Negation
**Severity**: Major

## References

- World Health Organization. (2018). ICD-10 for Mortality and Morbidity Statistics.
- Centers for Medicare & Medicaid Services. (2023). ICD-10-CM Official Guidelines for Coding and Reporting.
- American Health Information Management Association. (AHIMA) Standards of Ethical Coding.
