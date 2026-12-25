# Data Inventory: Available Resources for v2.0

**Date:** December 2025  
**Purpose:** Document available data resources for KB expansion and evaluation  
**Status:** Verified

---

## ✅ Available Data Resources

### 1. ICD-10-CM Data (KB Expansion Source)

**Location:** `/Users/yyu/workspace/SLM_Research/icd/icd-10-cm/`

**Files Available:**
- `2020 Code Descriptions/icd10cm_codes_2020.txt` - **Primary source for KB expansion**
- `2020 Code Descriptions/icd10cm_codes_addenda_2020.txt` - Addenda/updates
- `2020 Code Descriptions/icd10cm_order_2020.txt` - Code ordering information
- `ICD-10-CM_Guidelines-FY2020_final.pdf` - Official coding guidelines (for exclusion rules)

**Format:** Text file with ICD-10-CM codes and descriptions

**Status:** ✅ **READY** - Can be used immediately for KB expansion

**Usage:**
- Extract codes and descriptions for KB expansion
- Parse exclusion rules from guidelines PDF
- Use for validation of extracted codes

---

### 2. ICD-9-CM Data (Ground Truth Mapping)

**Location:** `/Users/yyu/workspace/SLM_Research/icd/icd-9-cm-v32/`

**Files Available:**
- `ICD-9-CM-v32-master-descriptions/CMS32_DESC_LONG_DX.txt` - Long descriptions
- `ICD-9-CM-v32-master-descriptions/CMS32_DESC_SHORT_DX.txt` - Short descriptions
- `ICD-9-CM-v32-master-descriptions/CMS32_DESC_LONG_SHORT_DX.xlsx` - Combined format

**Format:** Text/Excel files with ICD-9-CM codes and descriptions

**Status:** ✅ **READY** - Can be used for ground truth mapping

**Usage:**
- Map ICD-9 codes (from MIMIC-III) to ICD-10 codes
- Ground truth evaluation
- Validation of coding accuracy

---

### 3. ICD-9 to ICD-10 Conversion Table

**Location:** `/Users/yyu/workspace/SLM_Research/icd/icd-10-cm/`

**Files Available:**
- `Section 508 compliant version of ICD-10-CM-Conversion-Table-FY20.zip` - **GEMs mapping**

**Format:** ZIP file containing conversion tables

**Status:** ✅ **READY** - Can be used for ground truth evaluation

**Usage:**
- Map MIMIC-III ICD-9 codes to ICD-10 codes
- Ground truth evaluation
- Calculate precision/recall metrics

**Note:** This is the **General Equivalence Mappings (GEMs)** - official CMS conversion tool

---

### 4. Current Knowledge Base (v1.0)

**Location:** `/Users/yyu/workspace/SLM_Research/src/icd10_rules.json`

**Status:** ✅ **READY** - Baseline KB with 257 codes

**Format:** JSON file with code structure:
```json
{
  "code": "E11.9",
  "description": "Type 2 diabetes mellitus without complications",
  "keywords": ["diabetes", "type 2", "DM2"],
  "rules": ["Exclude if Type 1 (E10)"]
}
```

**Usage:**
- Baseline for comparison
- Starting point for expansion
- Validation reference

---

### 5. MIMIC-III Data (Evaluation Dataset)

**Location:** Database (via `database_connector.py`)

**Status:** ⚠️ **NEEDS VERIFICATION** - Confirm database access

**Usage:**
- Evaluation dataset (1,000+ cases)
- Frequency analysis for KB expansion prioritization
- Ground truth codes (ICD-9 format)

**Action Required:**
- [ ] Verify MIMIC-III database access
- [ ] Test query capabilities
- [ ] Confirm data export permissions

---

## 🎯 Data Usage Plan

### For KB Expansion (Week 3-4):

1. **Extract Codes from ICD-10-CM File:**
   - Parse `icd10cm_codes_2020.txt`
   - Extract code, description, and hierarchy
   - Target: 1,000+ codes

2. **Extract Exclusion Rules:**
   - Parse `ICD-10-CM_Guidelines-FY2020_final.pdf`
   - Extract exclusion rules (e.g., "Exclude if Type 1")
   - Add to KB structure

3. **Data-Driven Prioritization (Optional):**
   - Query MIMIC-III for code frequency
   - Prioritize high-frequency codes
   - Expand in priority order

### For Evaluation (Week 4):

1. **Ground Truth Mapping:**
   - Use GEMs conversion table
   - Map MIMIC-III ICD-9 codes to ICD-10
   - Create ground truth dataset

2. **Evaluation Metrics:**
   - Compare predicted ICD-10 codes with ground truth
   - Calculate precision, recall, F1
   - Measure coverage improvement

---

## 📋 Data Access Checklist

### ✅ Completed:
- [x] ICD-10-CM codes file available
- [x] ICD-9-CM codes file available
- [x] ICD-9 to ICD-10 conversion table (GEMs) available
- [x] Current KB (v1.0) available

### ⚠️ Needs Verification:
- [ ] MIMIC-III database access
- [ ] Clinical NLP libraries (medspaCy, scispaCy) installed
- [ ] Test case collection (negation, temporal, exclusion)

---

## 🚀 Next Steps

1. **Verify MIMIC-III Access** (This Week)
   - Test database connection
   - Run sample queries
   - Verify data export

2. **Examine ICD-10-CM File Format** (This Week)
   - Parse sample lines
   - Understand structure
   - Design extraction pipeline

3. **Design KB Expansion Pipeline** (Week 1-2)
   - Code extraction from `icd10cm_codes_2020.txt`
   - Exclusion rule extraction from guidelines PDF
   - Validation framework

4. **Test Extraction** (Week 2-3)
   - Extract 50-100 codes as proof of concept
   - Validate extracted codes
   - Refine extraction pipeline

---

## 📊 Data Statistics

### ICD-10-CM Codes:
- **Total codes in file:** ~70,000+ (full ICD-10-CM codebook)
- **Target expansion:** 1,000+ codes (from current 257)
- **Expansion ratio:** ~4x increase

### ICD-9-CM Codes:
- **Total codes:** ~14,000+ (full ICD-9-CM codebook)
- **Usage:** Ground truth mapping for evaluation

### Current KB (v1.0):
- **Codes:** 257 codes
- **Coverage:** 34.11% (on 1,000 cases)
- **Target coverage:** 50%+ (with 1,000+ codes)

---

## 💡 Key Insights

1. **✅ Data Access is NOT a blocker** - All ICD data is available locally
2. **✅ GEMs mapping available** - Can do proper ground truth evaluation
3. **⚠️ MIMIC-III access needs verification** - But not critical for KB expansion
4. **✅ KB expansion can start immediately** - No need to download CMS files

---

**Document Status:** Complete  
**Last Updated:** December 2025  
**Next Review:** After MIMIC-III access verification

