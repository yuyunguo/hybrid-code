# Quick Setup Guide: Creating src/ for Extension Paper

**Date:** December 2025  
**Purpose:** Step-by-step guide to set up the enhanced codebase (v2.0)  
**Based on:** Codebase Strategy - Option 1 (Separate Directory)

---

## 🎯 Overview

This guide will help you set up the `src/` directory structure and copy shared components from `src/` to begin implementing the enhanced Hybrid-Code system.

---

## 📋 Prerequisites

- [x] Original `src/` codebase is complete and working
- [x] You have reviewed the codebase strategy document
- [x] You understand which files to copy vs. create new

---

## 🚀 Step-by-Step Setup

### Step 1: Create Directory Structure

```bash
# Navigate to project root
cd /Users/yyu/workspace/SLM_Research

# Create main src directory
mkdir -p src

# Create subdirectories
mkdir -p src/kb_expansion
mkdir -p src/tests
```

### Step 2: Copy Shared Components

```bash
# Copy unchanged components from src/
cp src/agent_coder.py src/
cp src/database_connector.py src/
cp src/utils_icd9.py src/
cp src/evaluation.py src/

# Copy requirements.txt as base (will add NLP libraries later)
cp src/requirements.txt src/requirements.txt
```

### Step 3: Create Initial File Structure

```bash
# Create __init__.py files
touch src/__init__.py
touch src/kb_expansion/__init__.py
touch src/tests/__init__.py

# Create placeholder files for new components
touch src/enhanced_auditor.py
touch src/agent_auditor.py
touch src/negation_detector.py
touch src/temporal_extractor.py
touch src/exclusion_checker.py
touch src/orchestrator.py
touch src/compare_versions.py
```

### Step 4: Copy Knowledge Base (for reference)

```bash
# Copy original KB for reference
cp src/icd10_rules.json src/icd10_rules_v1.json

# Create placeholder for expanded KB (will be generated later)
touch src/icd10_rules.json
```

### Step 5: Update Requirements

Edit `src/requirements.txt` to add NLP libraries:

```bash
# Add to src/requirements.txt
# Existing dependencies (from src/requirements.txt)
streamlit
transformers
torch
psycopg2-binary
sqlalchemy
pandas

# New dependencies for enhanced system
medspacy>=1.0.0
scispacy>=0.5.0
spacy>=3.4.0
```

### Step 6: Create README

Create `src/README.md` with basic documentation:

```markdown
# Hybrid-Code v2.0 - Enhanced System

This directory contains the enhanced Hybrid-Code system for the extension paper.

## Key Enhancements

1. Enhanced Evidence Verification (negation, temporal, exclusion rules)
2. Expanded Knowledge Base (1,000+ codes)
3. Automated KB extraction pipeline

## Setup

See `docs/setup_guide.md` for detailed setup instructions.

## Usage

```bash
cd src
python orchestrator.py --limit 1000 --evaluate
```
```

---

## ✅ Verification Checklist

After setup, verify:

- [ ] `src/` directory exists
- [ ] Shared components copied (`agent_coder.py`, `database_connector.py`, etc.)
- [ ] New component files created (placeholders)
- [ ] `kb_expansion/` directory exists
- [ ] `tests/` directory exists
- [ ] `requirements.txt` updated with NLP libraries
- [ ] `icd10_rules_v1.json` copied for reference

---

## 🔧 Next Steps

1. **Install NLP Dependencies:**
   ```bash
   pip install -r src/requirements.txt
   python -m pip install https://s3-us-west-2.amazonaws.com/ai2-s2-scispacy/releases/v0.5.0/en_core_sci_sm-0.5.0.tar.gz
   ```

2. **Begin Implementation:**
   - Start with `negation_detector.py` (Week 3-4)
   - Then `temporal_extractor.py` (Week 5-6)
   - Then `exclusion_checker.py` (Week 7-8)

3. **Test Components:**
   - Write unit tests as you implement
   - Test each component independently

---

## 📝 Notes

- All shared components are identical copies (documented in code comments)
- Original `src/` remains completely untouched
- `src/` is independent and can be developed separately

---

**Ready to begin implementation!** 🚀

