# Essential Codebase for Previous Paper (arXiv - v1.0)

**Paper:** "Hybrid-Code: A Privacy-Preserving, Redundant Multi-Agent Framework for Reliable Local Clinical Coding"  
**Version:** 1.0 (Baseline)  
**Purpose:** Identify essential files needed to reproduce arXiv paper results

---

## 🎯 Core Essential Files (Must Preserve)

These files are **absolutely essential** to reproduce the arXiv paper results:

### 1. **Core Agent Components**

#### `agent_coder.py` ⭐⭐⭐ **CRITICAL**
- **Purpose:** Proposes candidate ICD-10 codes using BioMistral-7B
- **Key Features:**
  - BioMistral-7B language model integration
  - JSON output generation
  - Heuristic fallback mechanism
  - Confidence scoring
- **Dependencies:** `transformers`, `torch`
- **Status:** Must preserve unchanged for reproducibility

#### `agent_auditor.py` ⭐⭐⭐ **CRITICAL**
- **Purpose:** Verifies proposed codes against knowledge base
- **Key Features:**
  - Knowledge base validation (257 codes)
  - Format normalization (auto-corrects dots)
  - Simple keyword-based evidence checking
- **Dependencies:** `json`, `os`
- **Data Dependency:** `icd10_rules.json` (257 codes)
- **Status:** Must preserve unchanged for reproducibility

### 2. **Orchestration & Pipeline**

#### `orchestrator.py` ⭐⭐⭐ **CRITICAL**
- **Purpose:** Main pipeline orchestrator
- **Key Features:**
  - Coordinates Coder and Auditor
  - Handles ablation study mode (`--ablation` flag)
  - Evaluation metrics calculation
  - Results output
- **Dependencies:** 
  - `agent_coder.py`
  - `agent_auditor.py`
  - `database_connector.py`
  - `evaluation.py`
  - `utils_icd9.py`
- **Status:** Must preserve unchanged for reproducibility

### 3. **Data & Database**

#### `database_connector.py` ⭐⭐⭐ **CRITICAL**
- **Purpose:** Connects to MIMIC-III database
- **Key Features:**
  - Fetches discharge summaries
  - Database connection management
  - Query execution
- **Dependencies:** `psycopg2-binary`, `sqlalchemy`, `pandas`
- **Status:** Must preserve unchanged for reproducibility

#### `icd10_rules.json` ⭐⭐⭐ **CRITICAL**
- **Purpose:** Knowledge base with 257 ICD-10 codes
- **Key Features:**
  - Code descriptions
  - Inclusion/exclusion rules (not fully enforced in v1.0)
  - Format: JSON array of code objects
- **Status:** Must preserve unchanged (this is the baseline KB)

### 4. **Evaluation & Utilities**

#### `evaluation.py` ⭐⭐ **IMPORTANT**
- **Purpose:** Evaluation metrics calculation
- **Key Features:**
  - Hallucination detection
  - Precision/recall/F1 calculation
  - Code-level and case-level metrics
  - Ablation study comparison
- **Dependencies:** `json`
- **Status:** Should preserve for comparison, but can enhance in v2.0

#### `utils_icd9.py` ⭐⭐ **IMPORTANT**
- **Purpose:** ICD-9 utility functions
- **Key Features:**
  - Load ICD-9 descriptions
  - ICD-9 code lookup
  - Legacy code handling
- **Status:** Should preserve (used for ground truth reference)

---

## 📋 Supporting Files (Important but Not Core)

These files support the paper but are not strictly required for core functionality:

### Analysis & Reporting

#### `analyze_results.py` ⭐ **SUPPORTING**
- **Purpose:** Post-hoc analysis of results
- **Status:** Useful but not essential for reproduction
- **Can be:** Enhanced or replaced in v2.0

#### `run_ablation_study.py` ⭐ **SUPPORTING**
- **Purpose:** Automated ablation study runner
- **Key Features:**
  - Runs Coder-only vs Coder+Auditor
  - Generates comparison reports
- **Status:** Important for paper results, but can be recreated
- **Note:** Results are already generated and in `results/` directory

### Optional/Experimental Files

#### `app.py` ⭐ **OPTIONAL**
- **Purpose:** Streamlit web interface
- **Status:** Not used in paper, can be ignored

#### `fhir_export.py` ⭐ **OPTIONAL**
- **Purpose:** FHIR export functionality
- **Status:** Not used in paper, can be ignored

#### `slm_enhancer.py` ⭐ **OPTIONAL**
- **Purpose:** Alternative pipeline (legacy)
- **Status:** Not used in paper, can be ignored

#### `medical_note_sample.txt` ⭐ **OPTIONAL**
- **Purpose:** Sample medical note for testing
- **Status:** Useful for testing, but not essential

---

## 📁 File Dependency Graph

```
orchestrator.py (Main Entry Point)
    │
    ├──> agent_coder.py
    │       └──> transformers, torch (external)
    │
    ├──> agent_auditor.py
    │       └──> icd10_rules.json (257 codes)
    │
    ├──> database_connector.py
    │       └──> psycopg2, sqlalchemy, pandas (external)
    │
    ├──> evaluation.py
    │       └──> icd10_rules.json
    │
    └──> utils_icd9.py
```

---

## ✅ Essential Files Checklist

### Must Preserve (Core):

- [x] `agent_coder.py` - Core Coder agent
- [x] `agent_auditor.py` - Core Auditor agent
- [x] `orchestrator.py` - Main pipeline
- [x] `database_connector.py` - Database access
- [x] `icd10_rules.json` - Knowledge base (257 codes)
- [x] `evaluation.py` - Evaluation metrics
- [x] `utils_icd9.py` - ICD-9 utilities
- [x] `requirements.txt` - Dependencies

### Should Preserve (Supporting):

- [ ] `analyze_results.py` - Results analysis
- [ ] `run_ablation_study.py` - Ablation study automation
- [ ] `README.md` - Documentation

### Can Ignore (Optional):

- [ ] `app.py` - Streamlit app (not used in paper)
- [ ] `fhir_export.py` - FHIR export (not used in paper)
- [ ] `slm_enhancer.py` - Legacy code (not used in paper)
- [ ] `medical_note_sample.txt` - Sample data (optional)

---

## 📊 Minimal Reproduction Set

To reproduce the arXiv paper results, you need **at minimum**:

### Files (7 files):
1. `agent_coder.py`
2. `agent_auditor.py`
3. `orchestrator.py`
4. `database_connector.py`
5. `evaluation.py`
6. `utils_icd9.py`
7. `icd10_rules.json`

### Dependencies (`requirements.txt`):
```
transformers>=4.30.0
torch>=2.0.0
psycopg2-binary>=2.9.0
sqlalchemy>=2.0.0
pandas>=2.0.0
```

### External Requirements:
- MIMIC-III database access (PostgreSQL)
- BioMistral-7B model (downloaded via transformers)

### Command to Run:
```bash
python src/orchestrator.py --limit 1000 --evaluate --output results/baseline.json
```

---

## 🔄 Files to Copy for v2.0

### Can Copy As-Is (Unchanged):
- ✅ `agent_coder.py` - No changes needed
- ✅ `database_connector.py` - No changes needed
- ✅ `utils_icd9.py` - No changes needed

### Should Copy but May Enhance:
- ⚠️ `evaluation.py` - Copy as-is, may enhance later

### Must Create New Version:
- ❌ `agent_auditor.py` - Create `enhanced_auditor.py` (new)
- ❌ `orchestrator.py` - Create new version for v2.0
- ❌ `icd10_rules.json` - Create expanded version (1,000+ codes)

---

## 📝 File Descriptions

### `agent_coder.py`
**Lines:** ~263 lines  
**Key Classes:** `AgentCoder`  
**Key Methods:**
- `__init__()` - Initialize BioMistral-7B model
- `predict_code()` - Generate candidate codes
- `_repair_json()` - Fix JSON parsing errors
- `_extract_json_from_text()` - Extract JSON from model output
- `_heuristic_fallback()` - Keyword-based fallback

**Dependencies:**
- `transformers` - For BioMistral-7B
- `torch` - For model inference
- `json`, `re` - For parsing

---

### `agent_auditor.py`
**Lines:** ~80 lines  
**Key Classes:** `AgentAuditor`  
**Key Methods:**
- `__init__()` - Load knowledge base
- `verify_rule()` - Verify candidate code

**Dependencies:**
- `json` - For knowledge base loading
- `os` - For file path handling

**Data:**
- `icd10_rules.json` - 257 codes knowledge base

---

### `orchestrator.py`
**Lines:** ~277 lines  
**Key Functions:** `run_pipeline()`  
**Key Features:**
- Argument parsing (`--limit`, `--ablation`, `--evaluate`)
- Agent initialization
- Case processing loop
- Statistics tracking
- Results output

**Dependencies:**
- All agent modules
- `database_connector`
- `evaluation`
- `utils_icd9`

---

### `database_connector.py`
**Purpose:** MIMIC-III database access  
**Key Functions:**
- `get_db_connection()` - Establish database connection
- `fetch_discharge_summaries()` - Query discharge summaries

**Dependencies:**
- `psycopg2-binary` - PostgreSQL driver
- `sqlalchemy` - Database ORM
- `pandas` - Data manipulation

**Configuration:**
- Database host: a private address of the study's LAN (redacted before publication; it was hardcoded)
- Database: MIMIC-III
- Table: `NOTEEVENTS` (discharge summaries)

---

### `evaluation.py`
**Purpose:** Evaluation metrics  
**Key Functions:**
- `load_valid_icd10_codes()` - Load valid codes from KB
- `detect_hallucinations()` - Find invalid codes
- `calculate_code_level_metrics()` - Code-level precision/recall
- `calculate_case_level_metrics()` - Case-level metrics
- `compare_ablation()` - Compare ablation study results

**Dependencies:**
- `json` - For loading knowledge base
- `typing` - Type hints

---

### `utils_icd9.py`
**Purpose:** ICD-9 utility functions  
**Key Functions:**
- `load_icd9_descriptions()` - Load ICD-9 code descriptions
- `get_icd9_desc()` - Get description for a code

**Purpose:** Used for ground truth reference (MIMIC-III uses ICD-9)

---

### `icd10_rules.json`
**Format:** JSON array  
**Structure:**
```json
[
  {
    "code": "E11.9",
    "description": "Type 2 diabetes mellitus without complications",
    "rules": ["Exclude if Type 1 (E10)"]
  },
  ...
]
```
**Size:** 257 codes (baseline)  
**Source:** CMS ICD-10-CM official files (manually curated subset)

---

## 🎯 Summary

### Essential for arXiv Paper (7 files):
1. `agent_coder.py` ⭐⭐⭐
2. `agent_auditor.py` ⭐⭐⭐
3. `orchestrator.py` ⭐⭐⭐
4. `database_connector.py` ⭐⭐⭐
5. `evaluation.py` ⭐⭐
6. `utils_icd9.py` ⭐⭐
7. `icd10_rules.json` ⭐⭐⭐

### Supporting (2 files):
8. `analyze_results.py` ⭐
9. `run_ablation_study.py` ⭐

### Optional (4 files):
10. `app.py` - Not used
11. `fhir_export.py` - Not used
12. `slm_enhancer.py` - Legacy
13. `medical_note_sample.txt` - Sample data

---

## ✅ Action Items for v2.0

### Copy to `src/`:
- [ ] `agent_coder.py` (unchanged)
- [ ] `database_connector.py` (unchanged)
- [ ] `utils_icd9.py` (unchanged)
- [ ] `evaluation.py` (copy, may enhance later)

### Create New in `src/`:
- [ ] `enhanced_auditor.py` (new implementation)
- [ ] `agent_auditor.py` (wrapper for compatibility)
- [ ] `negation_detector.py` (new)
- [ ] `temporal_extractor.py` (new)
- [ ] `exclusion_checker.py` (new)
- [ ] `orchestrator.py` (modified for enhanced auditor)
- [ ] `icd10_rules.json` (expanded to 1,000+ codes)

### Preserve in `src/`:
- [ ] All original files (unchanged)
- [ ] `icd10_rules.json` (257 codes - baseline)

---

**This ensures the arXiv paper codebase remains completely reproducible while enabling the extension paper development!** 🚀

