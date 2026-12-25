# KB Size Optimization Guide

**Date**: December 30, 2025  
**Purpose**: Systematically test different KB sizes to find optimal size

---

## Overview

This guide explains how to test different KB sizes (2000, 2500, 3000, 3500, 4000) to find the optimal size for verification rate and overall performance.

---

## Step 1: Create KBs of Different Sizes

The KBs have already been created in `results/kb_backups/`:
- `icd10_rules_2000.json` - 2000 codes
- `icd10_rules_2500.json` - 2500 codes
- `icd10_rules_3000.json` - 3000 codes
- `icd10_rules_3500.json` - 3500 codes
- `icd10_rules_4000.json` - 4000 codes

---

## Step 2: Test Each KB Size

### Option A: Automated Testing (Recommended)

Run the automated test script:

```bash
bash src/kb_expansion/run_kb_size_tests.sh
```

This script will:
1. Test each KB size automatically
2. Run evaluation for each size
3. Save results in `results/kb_size_tests/`
4. Restore original KB after testing

**Estimated time**: ~25 minutes (5 minutes per size × 5 sizes)

### Option B: Manual Testing

For each KB size:

1. **Copy the KB**:
   ```bash
   cp results/kb_backups/icd10_rules_<SIZE>.json src/icd10_rules.json
   ```

2. **Run evaluation**:
   ```bash
   python src/run_evaluation_comparison.py --limit 50
   ```

3. **Note the results** (timestamp in output files)

4. **Repeat for next size**

---

## Step 3: Analyze Results

After running all tests, analyze the results:

```bash
python src/kb_expansion/analyze_kb_size_results.py --results-dir results/kb_size_tests
```

This will:
- Compare verification rates across sizes
- Identify optimal KB size
- Provide recommendation

---

## Expected Results

Based on previous analysis:
- **2000 codes**: 90.10% verification rate (best so far)
- **4000 codes**: 88.50% verification rate (regression)

**Hypothesis**: Optimal size is likely between 2000-3000 codes.

---

## What to Look For

### Key Metrics

1. **Verification Rate** (primary)
   - Higher is better
   - Target: >90%

2. **Coverage**
   - Higher is better
   - Target: >95%

3. **Evidence Mismatch Rejections**
   - Lower is better
   - Should decrease with better KB size

4. **Negation Rejections**
   - Lower is better
   - Should be stable across sizes

### Trade-offs

- **Larger KB**: More codes available, but may have lower quality keywords
- **Smaller KB**: Higher quality, but may miss some codes
- **Optimal**: Balance between coverage and quality

---

## Interpreting Results

### If Verification Rate Increases with Size
- ✅ Larger KB is better
- Consider testing even larger sizes (5000, 6000)

### If Verification Rate Decreases with Size
- ⚠️ Smaller KB is better
- Optimal size is likely smaller
- Focus on quality over quantity

### If Verification Rate is Stable
- ✅ Size doesn't matter much
- Choose smallest size for efficiency
- Or focus on other improvements

---

## After Finding Optimal Size

1. **Use the optimal KB**:
   ```bash
   cp results/kb_backups/icd10_rules_<OPTIMAL_SIZE>.json src/icd10_rules.json
   ```

2. **Run final evaluation**:
   ```bash
   python src/run_evaluation_comparison.py --limit 50
   ```

3. **Document the choice**:
   - Update README with optimal KB size
   - Document reasoning in analysis

---

## Troubleshooting

### Issue: KB files not found
**Solution**: Run the KB creation script first:
```bash
python src/kb_expansion/test_optimal_kb_size.py --sizes 2000 2500 3000 3500 4000
```

### Issue: Evaluation fails
**Solution**: Check:
- KB file is valid JSON
- KB file has correct number of codes
- All dependencies are installed

### Issue: Results don't show clear pattern
**Solution**: 
- Run multiple times (LLM has randomness)
- Average results across runs
- Focus on consistent patterns

---

## Next Steps

After finding optimal KB size:

1. ✅ Use optimal size for production
2. ✅ Document the choice
3. ✅ Consider Option 4 (quality-based expansion) for further improvement
4. ✅ Focus on other improvements (keyword extraction, evidence matching)

---

## Files Created

- `src/kb_expansion/test_optimal_kb_size.py` - Create KBs of different sizes
- `src/kb_expansion/run_kb_size_tests.sh` - Automated testing script
- `src/kb_expansion/analyze_kb_size_results.py` - Results analysis
- `results/kb_backups/` - KB backups for each size
- `results/kb_size_tests/` - Evaluation results for each size

---

## Status

✅ **Setup Complete** - Ready to run tests

