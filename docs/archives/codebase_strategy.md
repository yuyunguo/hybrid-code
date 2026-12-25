# Codebase Strategy: Extension Paper Implementation

**Date:** December 2025  
**Decision:** Codebase Organization for Extension Paper  
**Status:** Planning

---

## 🎯 Recommendation: **Hybrid Approach (Recommended)**

**Create a new enhanced codebase while preserving the original for reproducibility.**

### Why This Approach?

1. **Reproducibility:** The original codebase must remain unchanged for the arXiv paper
2. **Comparison:** Need to run both baseline and enhanced versions side-by-side
3. **Clean Separation:** Clear distinction between the two papers
4. **Maintainability:** Easier to maintain and extend independently
5. **Publication Requirements:** Journals and conferences may require the original code to be available

---

## 📁 Recommended Structure

### Option 1: Separate Directory (Recommended) ⭐

```
SLM_Research/
├── src/                          # Original codebase (v1.0 - arXiv paper)
│   ├── agent_auditor.py         # Baseline (257 codes, simple verification)
│   ├── agent_coder.py           # Unchanged
│   ├── orchestrator.py           # Baseline orchestrator
│   ├── icd10_rules.json         # 257 codes
│   └── ...                      # Other original files
│
├── src/                      # Enhanced codebase (v2.0 - Extension paper)
│   ├── agent_auditor.py         # Enhanced (1,000+ codes, advanced verification)
│   ├── agent_coder.py           # Same as v1 (or symlink)
│   ├── orchestrator.py          # Enhanced orchestrator
│   ├── enhanced_auditor.py      # NEW: Enhanced evidence verification
│   ├── negation_detector.py    # NEW
│   ├── temporal_extractor.py   # NEW
│   ├── exclusion_checker.py    # NEW
│   ├── kb_expansion/            # NEW: KB expansion tools
│   │   ├── cms_extractor.py
│   │   ├── code_prioritizer.py
│   │   └── kb_validator.py
│   ├── icd10_rules.json         # Expanded (1,000+ codes)
│   └── ...                      # Other enhanced files
│
├── docs/                   # Extension paper materials
│   ├── roadmap.md
│   ├── architecture_design.md
│   └── ...
│
└── results/                     # Shared results directory
    ├── baseline/                # Results from v1.0
    └── enhanced/                # Results from v2.0
```

**Pros:**
- ✅ Complete separation
- ✅ Easy to compare versions
- ✅ Original codebase untouched
- ✅ Clear versioning

**Cons:**
- ⚠️ Some code duplication (e.g., `agent_coder.py`)
- ⚠️ Need to maintain two codebases

---

### Option 2: Versioned Modules (Alternative)

```
SLM_Research/
├── src/
│   ├── v1/                      # Original implementation
│   │   ├── agent_auditor.py
│   │   └── ...
│   │
│   ├── v2/                      # Enhanced implementation
│   │   ├── agent_auditor.py
│   │   ├── enhanced_auditor.py
│   │   └── ...
│   │
│   ├── shared/                  # Shared components
│   │   ├── agent_coder.py      # Used by both versions
│   │   ├── database_connector.py
│   │   └── ...
│   │
│   └── orchestrator.py          # Version selector
│
└── ...
```

**Pros:**
- ✅ Shared code in one place
- ✅ Less duplication
- ✅ Clear versioning

**Cons:**
- ⚠️ More complex structure
- ⚠️ Harder to separate for publication purposes

---

## 🎯 Recommended Approach: **Option 1 (Separate Directory)**

### Implementation Plan

#### Phase 1: Setup (Week 1)

1. **Create `src/` directory:**
   ```bash
   mkdir -p src
   ```

2. **Copy shared components:**
   ```bash
   cp src/agent_coder.py src/
   cp src/database_connector.py src/
   cp src/utils_icd9.py src/
   cp src/evaluation.py src/
   ```

3. **Create new enhanced components:**
   - `src/enhanced_auditor.py` (new)
   - `src/negation_detector.py` (new)
   - `src/temporal_extractor.py` (new)
   - `src/exclusion_checker.py` (new)
   - `src/kb_expansion/` (new directory)

4. **Create enhanced orchestrator:**
   - `src/orchestrator.py` (modified to use the enhanced auditor)

#### Phase 2: Implementation (Weeks 2-8)

1. Implement enhanced components
2. Create KB expansion tools
3. Integrate components
4. Test both versions

#### Phase 3: Comparison Tools (Week 9)

1. Create comparison script:
   ```python
   # compare_versions.py
   # Runs both v1 and v2 on same dataset
   # Generates comparison report
   ```

---

## 📝 Detailed File Organization

### `src/` Structure

```
src/
├── __init__.py
│
├── agent_coder.py              # Copied from src/ (unchanged)
├── database_connector.py        # Copied from src/ (unchanged)
├── utils_icd9.py               # Copied from src/ (unchanged)
├── evaluation.py               # Copied from src/ (may enhance)
│
├── enhanced_auditor.py          # NEW: Main enhanced auditor class
├── agent_auditor.py             # NEW: Wrapper for backward compatibility
│
├── negation_detector.py         # NEW: Negation detection component
├── temporal_extractor.py        # NEW: Temporal logic component
├── exclusion_checker.py         # NEW: Exclusion rule checker
│
├── kb_expansion/                # NEW: Knowledge base expansion
│   ├── __init__.py
│   ├── cms_extractor.py        # Extract from CMS files
│   ├── code_prioritizer.py     # Prioritize codes from MIMIC-III
│   └── kb_validator.py         # Validate expanded KB
│
├── orchestrator.py              # NEW: Enhanced orchestrator
├── compare_versions.py          # NEW: Compare v1 vs v2
│
├── icd10_rules.json             # Expanded KB (1,000+ codes)
├── icd10_rules_v1.json          # Original KB (257 codes) for reference
│
├── requirements.txt             # Enhanced dependencies
├── README.md                    # Documentation for v2
│
└── tests/                       # Tests for v2
    ├── test_enhanced_auditor.py
    ├── test_negation_detector.py
    ├── test_temporal_extractor.py
    └── test_integration.py
```

---

## 🔄 Code Reuse Strategy

### Components to Reuse (Copy):

1. **`agent_coder.py`** - Unchanged, copy as-is
2. **`database_connector.py`** - Unchanged, copy as-is
3. **`utils_icd9.py`** - Unchanged, copy as-is
4. **`evaluation.py`** - May enhance later, but start with copy

### Components to Enhance:

1. **`agent_auditor.py`** - Create a new enhanced version
2. **`orchestrator.py`** - Modify to use the enhanced auditor

### New Components:

1. All enhanced verification components
2. KB expansion tools
3. Comparison tools

---

## 🔧 Implementation Details

### Enhanced Auditor Wrapper

```python
# src/agent_auditor.py
"""
Wrapper for backward compatibility.
Can switch between baseline and enhanced modes.
"""

from enhanced_auditor import EnhancedAgentAuditor
from negation_detector import NegationDetector
from temporal_extractor import TemporalExtractor
from exclusion_checker import ExclusionRuleChecker

class AgentAuditor:
    """
    Enhanced Agent Auditor (v2.0)
    Maintains same interface as v1.0 for compatibility.
    """
    def __init__(self, rules_path="src/icd10_rules.json", 
                 enhanced=True, nlp_model=None):
        if enhanced:
            self.auditor = EnhancedAgentAuditor(rules_path, nlp_model)
        else:
            # Fallback to simple mode (for comparison)
            import sys
            import os
            sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
            from agent_auditor import AgentAuditor as BaselineAuditor
            self.auditor = BaselineAuditor(rules_path)
    
    def verify_rule(self, candidate, clinical_text):
        """Same interface as v1.0 for backward compatibility."""
        return self.auditor.verify_rule(candidate, clinical_text)
```

### Version Comparison Script

```python
# src/compare_versions.py
"""
Compare baseline (v1.0) vs enhanced (v2.0) system.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.insert(0, os.path.dirname(__file__))

from src.agent_auditor import AgentAuditor as BaselineAuditor
from src.agent_auditor import AgentAuditor as EnhancedAuditor
from database_connector import fetch_discharge_summaries

def compare_versions(limit=100):
    """Run both versions and compare results."""
    # Fetch test cases
    df = fetch_discharge_summaries(limit=limit)
    
    # Initialize both versions
    baseline = BaselineAuditor()
    enhanced = EnhancedAuditor(enhanced=True)
    
    # Run comparison
    results = {
        "baseline": [],
        "enhanced": [],
        "comparison": {}
    }
    
    for _, row in df.iterrows():
        note_text = row['clinical_note']
        # Run both versions and compare results
        # ... implementation details
    
    return results
```

---

## 📊 Comparison Workflow

### Running Baseline (v1.0):

```bash
cd src
python orchestrator.py --limit 1000 --evaluate --output ../results/baseline_v1.json
```

### Running Enhanced (v2.0):

```bash
cd src
python orchestrator.py --limit 1000 --evaluate --output ../results/enhanced_v2.json
```

### Comparing Versions:

```bash
cd src
python compare_versions.py --limit 1000 --output ../results/comparison.json
```

---

## ✅ Advantages of This Approach

### 1. **Reproducibility**
- ✅ Original codebase remains untouched
- ✅ Can reproduce arXiv paper results exactly
- ✅ Clear version separation

### 2. **Comparison**
- ✅ Easy to run both versions on the same dataset
- ✅ Side-by-side comparison
- ✅ Automated comparison tools

### 3. **Publication**
- ✅ Each paper has its own codebase
- ✅ Clear attribution and versioning
- ✅ Meets journal and conference requirements

### 4. **Maintenance**
- ✅ Clear separation of concerns
- ✅ Easy to update one version without affecting the other
- ✅ Version-specific documentation

### 5. **Development**
- ✅ Can develop v2 without breaking v1
- ✅ Easy to test enhancements independently
- ✅ Clear migration path

---

## ⚠️ Considerations

### Code Duplication

**Mitigation:**
- Copy shared components (`agent_coder.py`, `database_connector.py`)
- Document that they are identical
- Use symlinks if on Unix systems (optional)

### Maintenance

**Strategy:**
- Keep shared components in sync manually
- Document any changes made to shared components
- Consider a shared module if duplication becomes problematic

### Git Strategy

**Recommendation:**
- Keep both in the same repository
- Use tags for versions:
  - `v1.0` - arXiv paper baseline
  - `v2.0` - Extension paper enhanced version
- Use branches for development:
  - `main` - Stable versions
  - `v2-dev` - Development branch for v2.0

---

## 📋 Implementation Checklist

### Setup Phase:
- [ ] Create `src/` directory
- [ ] Copy shared components from `src/`
- [ ] Create enhanced component skeletons
- [ ] Set up `src/requirements.txt`
- [ ] Create `src/README.md`

### Development Phase:
- [ ] Implement enhanced auditor
- [ ] Implement negation detector
- [ ] Implement temporal extractor
- [ ] Implement exclusion checker
- [ ] Implement KB expansion tools
- [ ] Create enhanced orchestrator
- [ ] Write unit and integration tests

### Comparison Phase:
- [ ] Create comparison script (`compare_versions.py`)
- [ ] Run baseline (v1.0) on test set
- [ ] Run enhanced (v2.0) on the same test set
- [ ] Generate comparison report
- [ ] Document differences and improvements

---

## 🎯 Final Recommendation

**Use Option 1: Separate Directory (`src/`)**

**Rationale:**
1. **Maximum clarity** - Clear separation between the two papers
2. **Reproducibility** - Original codebase remains untouched
3. **Comparison** - Easy to compare versions side-by-side
4. **Publication** - Meets journal and conference requirements
5. **Maintenance** - Easier to maintain separately

**Next Steps:**
1. Create `src/` directory structure
2. Copy shared components from `src/`
3. Begin implementing enhanced components
4. Set up comparison tools

---

## 📚 Additional Notes

### Git Tags Strategy:

```bash
# Tag original codebase
git tag v1.0-arxiv -m "Baseline for arXiv paper"

# Tag enhanced codebase
git tag v2.0-extension -m "Enhanced version for extension paper"
```

### Documentation:

- `src/README.md` - Original system documentation (v1.0)
- `src/README.md` - Enhanced system documentation (v2.0)
- `docs/README.md` - Extension paper documentation

### Requirements Files:

- `src/requirements.txt` - Original dependencies (v1.0)
- `src/requirements.txt` - Enhanced dependencies (v2.0, includes NLP libraries)

---

**This strategy ensures reproducibility, enables comparison, and maintains clean separation between the two papers!** 🚀

