# Production Run Guide for Research Paper

**Date**: December 31, 2025  
**Purpose**: Run production evaluation for research paper  
**Status**: Ready

---

## Overview

This guide provides step-by-step instructions for running production evaluations for your research paper. The system supports running both v1.0 (baseline) and v2.0 (enhanced) versions for comparison.

---

## Quick Start

### Option 1: Automated Comparison (Recommended)

Run both v1.0 and v2.0 automatically and generate comparison:

```bash
cd /home/ygyu/workspace/slm_research_2
python3 src/run_evaluation_comparison.py --limit 100
```

This will:
- Run v1.0 baseline
- Run v2.0 enhanced
- Generate comparison JSON
- Save results to `results/` folder

---

### Option 2: Manual Run (Individual Versions)

#### Run v2.0 Enhanced (Recommended for Production)

```bash
cd /home/ygyu/workspace/slm_research_2
python3 src/orchestrator.py --limit 100 --use-enhanced
```

#### Run v1.0 Baseline (For Comparison)

```bash
cd /home/ygyu/workspace/slm_research_2
python3 src/orchestrator.py --limit 100 --no-enhanced
```

---

## Detailed Instructions

### Step 1: Choose Evaluation Size

**Recommended Sizes**:
- **Small (50 cases)**: Quick validation, ~30-60 minutes
- **Medium (100 cases)**: Standard evaluation, ~1-2 hours
- **Large (500 cases)**: Comprehensive evaluation, ~5-10 hours
- **Full (1000+ cases)**: Production run, ~10-20+ hours

**For Research Paper**: Recommend **500-1000 cases** for statistical significance.

---

### Step 2: Run Comparison Evaluation

**Recommended Command** (for research paper):

```bash
cd /home/ygyu/workspace/slm_research_2
python3 src/run_evaluation_comparison.py --limit 500
```

**Options**:
- `--limit N`: Number of cases to evaluate (default: 50)
- `--output-dir DIR`: Output directory (default: `results/`)
- `--skip-v1`: Skip v1.0 baseline (only run v2.0)
- `--skip-v2`: Skip v2.0 enhanced (only run v1.0)

**Example** (1000 cases for production):

```bash
python3 src/run_evaluation_comparison.py --limit 1000
```

---

### Step 3: Monitor Progress

The script will show progress:
- Case-by-case processing
- Statistics after each case
- Estimated time remaining
- Final summary

**Expected Output**:
```
================================================================================
Enhanced Hybrid-Code Pipeline (v2.0)
================================================================================
Mode: full
Enhanced Auditor: True
Processing 500 cases...

[INIT] Initializing components...
[INIT] Using Enhanced Auditor (v2.0) with NLP enabled
[DATA] Fetching 500 discharge summaries from MIMIC-III...
[DATA] Fetched 500 cases

[CASE 1/500] Processing...
  [CODER] Proposed 6 codes
  [AUDITOR] Verified 6 codes, Rejected 0 codes
  [RESULT] Final: 6 codes

...

[SUMMARY] Total: 500 cases
  Codes Proposed: 3120
  Codes Verified: 3040
  Codes Rejected: 80
  Verification Rate: 97.44%
```

---

### Step 4: Analyze Results

After the run completes, analyze the results:

```bash
# Analyze comparison results
python3 src/analyze_evaluation_results.py \
  --v1 results/v1.0_baseline_TIMESTAMP.json \
  --v2 results/v2.0_enhanced_TIMESTAMP.json

# Or analyze single file
python3 src/analyze_evaluation_results.py \
  --analyze results/v2.0_enhanced_TIMESTAMP.json
```

**Output**: Detailed analysis with metrics, rejection breakdown, and recommendations.

---

## Production Run Best Practices

### 1. Run in Batches

For large evaluations (1000+ cases), consider running in batches:

```bash
# Batch 1: Cases 1-500
python3 src/run_evaluation_comparison.py --limit 500

# Batch 2: Cases 501-1000
python3 src/run_evaluation_comparison.py --limit 500 --offset 500
```

**Benefits**:
- Easier to monitor progress
- Can stop/resume if needed
- Easier to debug issues

---

### 2. Save Intermediate Results

The system automatically saves results, but you can also:

```bash
# Run with custom output directory
python3 src/run_evaluation_comparison.py \
  --limit 500 \
  --output-dir results/production_run_20251231
```

---

### 3. Monitor System Resources

**Check Before Running**:
- Available disk space (results can be large)
- Memory usage (KB loading uses ~500MB)
- CPU availability

**Monitor During Run**:
```bash
# In another terminal
watch -n 5 'ps aux | grep python | grep orchestrator'
```

---

### 4. Run in Background (Optional)

For long runs, run in background:

```bash
# Run in background with logging
nohup python3 src/run_evaluation_comparison.py --limit 1000 > production_run.log 2>&1 &

# Check progress
tail -f production_run.log

# Check if still running
ps aux | grep run_evaluation_comparison
```

---

## Expected Results

### File Structure

After running, you'll have:

```
results/
├── comparison_TIMESTAMP.json          # Comparison summary
├── v1.0_baseline_TIMESTAMP.json       # v1.0 detailed results
├── v2.0_enhanced_TIMESTAMP.json       # v2.0 detailed results
└── analysis_TIMESTAMP.md              # Analysis report (if generated)
```

### Key Metrics to Report

**For Research Paper**:
1. **Verification Rate**: % of codes verified
2. **Precision**: Accuracy of verified codes
3. **Recall**: Coverage of ground truth codes
4. **F1 Score**: Harmonic mean of precision and recall
5. **Hallucination Rate**: % of invalid codes filtered
6. **Rejection Breakdown**: Reasons for rejections

---

## Troubleshooting

### Issue: Out of Memory

**Solution**:
- Reduce batch size (e.g., 100 cases at a time)
- Clear KB cache between runs
- Use smaller KB (if available)

### Issue: Slow Performance

**Solution**:
- Check if binary cache exists (`src/icd10_rules.pkl`)
- Verify KB is loaded correctly
- Check system resources

### Issue: Results Not Saving

**Solution**:
- Check disk space
- Verify `results/` directory exists and is writable
- Check file permissions

---

## Example Production Run

### Full Production Run (1000 cases)

```bash
# Step 1: Navigate to project directory
cd /home/ygyu/workspace/slm_research_2

# Step 2: Run comparison evaluation
python3 src/run_evaluation_comparison.py --limit 1000

# Step 3: Wait for completion (10-20 hours)
# Monitor progress in terminal

# Step 4: Analyze results
python3 src/analyze_evaluation_results.py \
  --v1 results/v1.0_baseline_*.json \
  --v2 results/v2.0_enhanced_*.json

# Step 5: Review analysis
cat results/analysis_*.md
```

---

## Research Paper Reporting

### Metrics to Include

1. **Performance Comparison**:
   - Verification Rate (v1.0 vs v2.0)
   - Precision/Recall/F1 (v1.0 vs v2.0)
   - Hallucination Rate (v1.0 vs v2.0)

2. **System Effectiveness**:
   - Rejection breakdown
   - Negation detection accuracy
   - KB coverage

3. **Statistical Significance**:
   - Sample size (number of cases)
   - Confidence intervals (if calculated)
   - P-values (if performing statistical tests)

### Example Table Format

```
| Metric | v1.0 Baseline | v2.0 Enhanced | Improvement |
|--------|---------------|---------------|-------------|
| Verification Rate | 93.61% | 88.62% | -4.99% |
| Precision | 50.00% | 60.00% | +10.00% |
| Recall | 3.05% | 3.34% | +0.30% |
| F1 Score | 5.74% | 6.33% | +0.59% |
| Hallucination Rate | 14.38% | 17.93% | +3.55% |
```

---

## Next Steps After Production Run

1. **Analyze Results**: Use analysis scripts to generate reports
2. **Compare Metrics**: Compare v1.0 vs v2.0 performance
3. **Generate Figures**: Create visualizations (if needed)
4. **Document Findings**: Update paper with results
5. **Archive Results**: Save results for reproducibility

---

## Support

If you encounter issues:

1. Check logs in `results/` directory
2. Review error messages in terminal
3. Verify system requirements are met
4. Check `docs/production_readiness_assessment.md` for system status

---

**Ready to Run**: The system is production-ready. Follow the steps above to run your production evaluation.

**Estimated Time**: 
- 50 cases: ~30-60 minutes
- 100 cases: ~1-2 hours
- 500 cases: ~5-10 hours
- 1000 cases: ~10-20 hours

**Good Luck with Your Research Paper!** 🎓

