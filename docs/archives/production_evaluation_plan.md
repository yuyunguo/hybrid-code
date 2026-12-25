# Production Evaluation Plan: 1000 Cases + Ablation Study

**Date**: December 31, 2025  
**Status**: Planning  
**Goal**: Scholarly rigor with comprehensive evaluation

---

## Overview

This document outlines the plan for a comprehensive production evaluation of the enhanced Hybrid-Code v2.0 system, including:
1. **Full Production Run**: 1000 cases with complete system
2. **Ablation Study**: Systematic component analysis
3. **Comparison**: v1.0 baseline vs v2.0 enhanced

---

## Experimental Design

### 1. Full Production Run (1000 Cases)

**Configuration**: Full v2.0 Enhanced System
- Multi-layer evidence verification (all components enabled)
- Full knowledge base (all ICD-10 codes)
- NLP-enabled (spaCy en_core_web_lg)
- Relaxed evidence matching thresholds

**Purpose**: 
- Demonstrate production-ready performance
- Match scale of previous research papers
- Provide comprehensive baseline metrics

**Expected Duration**: ~2-4 hours (depending on system)

---

### 2. Ablation Study

Systematic removal of components to measure individual contributions:

#### Ablation Configurations

| Configuration | Negation | Temporal | Exclusion | NLP | KB Size | Description |
|---------------|----------|----------|-----------|-----|---------|-------------|
| **Full System** | ✅ | ✅ | ✅ | ✅ | Full | Complete v2.0 enhanced |
| **No Negation** | ❌ | ✅ | ✅ | ✅ | Full | Negation detection disabled |
| **No Temporal** | ✅ | ❌ | ✅ | ✅ | Full | Temporal extraction disabled |
| **No Exclusion** | ✅ | ✅ | ❌ | ✅ | Full | Exclusion rules disabled |
| **No NLP** | ✅ | ✅ | ✅ | ❌ | Full | Pattern-based only |
| **Small KB** | ✅ | ✅ | ✅ | ✅ | 2000 | Limited KB (2000 codes) |
| **v1.0 Baseline** | ❌ | ❌ | ❌ | ❌ | 257 | Original baseline system |

**Purpose**:
- Measure contribution of each component
- Identify critical vs optional features
- Understand system behavior

**Expected Duration**: ~14-28 hours (7 configurations × 2-4 hours each)

---

## Evaluation Metrics

### Primary Metrics

1. **Verification Rate**: % of proposed codes verified
2. **Coverage**: % of cases with at least one verified code
3. **Hallucination Rate**: % of invalid codes proposed
4. **Partial Match Rate**: % of cases with at least one correct code

### Secondary Metrics

1. **Code Generation Statistics**:
   - Total codes proposed
   - Total codes verified
   - Total codes rejected
   - Average codes per case

2. **Rejection Analysis**:
   - Evidence mismatch rejections
   - Negation rejections
   - Exclusion rule rejections
   - Temporal rejections

3. **Component Contribution**:
   - Impact of each component on metrics
   - Trade-offs between components

---

## Implementation Plan

### Phase 1: Setup and Preparation

1. **Verify System Configuration**:
   - Ensure all components are working
   - Verify KB is complete
   - Test NLP model loading

2. **Create Ablation Scripts**:
   - Script to run each configuration
   - Results collection and comparison
   - Automated analysis

3. **Prepare Dataset**:
   - Select 1000 cases from MIMIC-III
   - Ensure diversity of conditions
   - Prepare ground truth labels

### Phase 2: Full Production Run

1. **Run Full System**:
   ```bash
   python3 src/orchestrator.py --limit 1000 --enhanced
   ```

2. **Collect Results**:
   - Save results to timestamped file
   - Run evaluation analysis
   - Generate summary report

### Phase 3: Ablation Study

1. **Run Each Configuration**:
   - Full System (baseline for ablation)
   - No Negation
   - No Temporal
   - No Exclusion
   - No NLP
   - Small KB
   - v1.0 Baseline

2. **Collect and Compare**:
   - Run evaluation for each
   - Compare metrics
   - Generate ablation report

### Phase 4: Analysis and Reporting

1. **Comparative Analysis**:
   - Full system vs baseline
   - Component contributions
   - Trade-offs

2. **Statistical Analysis**:
   - Confidence intervals
   - Significance testing (if applicable)
   - Effect sizes

3. **Report Generation**:
   - Comprehensive results table
   - Ablation study results
   - Discussion of findings

---

## Scripts Needed

### 1. Production Run Script
- `scripts/run_production_evaluation.py`
- Runs full system on 1000 cases
- Collects comprehensive metrics

### 2. Ablation Study Script
- `scripts/run_ablation_study.py`
- Runs all ablation configurations
- Collects and compares results

### 3. Results Analysis Script
- `scripts/analyze_production_results.py`
- Comprehensive analysis of all runs
- Generates comparison tables
- Creates visualizations (if needed)

### 4. Comparison Script
- `scripts/compare_all_results.py`
- Side-by-side comparison
- Statistical analysis
- Report generation

---

## Expected Outcomes

### Full Production Run

**Target Metrics**:
- Verification Rate: >90%
- Coverage: >50%
- Hallucination Rate: <5%
- Partial Match Rate: >25%

### Ablation Study

**Expected Findings**:
- Negation detection: Significant impact on precision
- Temporal extraction: Moderate impact
- Exclusion rules: Moderate impact
- NLP: Moderate improvement over pattern-based
- KB size: Significant impact on coverage

---

## Timeline

### Estimated Duration

- **Full Production Run**: 2-4 hours
- **Ablation Study**: 14-28 hours (7 configurations)
- **Analysis and Reporting**: 2-4 hours
- **Total**: ~18-36 hours

### Recommended Schedule

1. **Day 1**: Full production run + initial analysis
2. **Day 2-3**: Ablation study (can run in parallel if resources allow)
3. **Day 4**: Analysis and report generation

---

## Resources Required

### Computational

- **Memory**: Sufficient for NLP models (~4-8GB)
- **Storage**: Results files (~100-500MB per run)
- **Time**: 18-36 hours total

### Data

- **MIMIC-III Access**: Required for 1000 cases
- **Ground Truth**: ICD-9 codes from MIMIC-III
- **Mapping**: ICD-9 to ICD-10 mapping (GEMs)

---

## Quality Assurance

### Before Running

- [ ] Verify all components are working
- [ ] Test on small subset (10-50 cases)
- [ ] Verify result collection
- [ ] Check disk space

### During Running

- [ ] Monitor progress
- [ ] Check for errors
- [ ] Verify intermediate results

### After Running

- [ ] Validate all results files
- [ ] Check metrics consistency
- [ ] Verify statistical validity
- [ ] Review for anomalies

---

## Deliverables

1. **Production Run Results**:
   - Results JSON file
   - Evaluation metrics
   - Analysis report

2. **Ablation Study Results**:
   - Results for each configuration
   - Comparative analysis
   - Component contribution analysis

3. **Comprehensive Report**:
   - Full metrics table
   - Ablation study table
   - Statistical analysis
   - Discussion of findings

4. **Manuscript Updates**:
   - Updated results section
   - Ablation study section
   - Discussion of findings

---

## Next Steps

1. **Create Scripts**: Implement automation scripts
2. **Test on Small Scale**: Run on 50-100 cases first
3. **Full Production Run**: Execute 1000-case evaluation
4. **Ablation Study**: Run all configurations
5. **Analysis**: Comprehensive analysis and reporting

---

**Status**: Ready for Implementation  
**Priority**: High  
**Estimated Completion**: 2-4 days

