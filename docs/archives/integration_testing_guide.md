# Integration Testing Guide: Enhanced Auditor with MIMIC-III

**Date:** December 2025  
**Purpose:** Guide for testing enhanced auditor on real MIMIC-III clinical notes  
**Status:** Ready for Testing

---

## 🎯 Overview

The enhanced auditor is now ready for integration testing with real MIMIC-III discharge summaries. This guide provides instructions for testing and evaluation.

---

## ✅ Components Ready for Testing

1. **Enhanced Auditor** - Multi-layer verification implemented
2. **Orchestrator** - Updated to use enhanced auditor
3. **Database Connector** - MIMIC-III access confirmed
4. **Integration Test Script** - Created for single-case testing

---

## 🚀 Quick Start: Test Single Case

### Option 1: Using Integration Test Script

```bash
cd src
python test_integration.py
```

This will:
- Fetch 1 case from MIMIC-III
- Run coder to propose codes
- Run enhanced auditor to verify codes
- Show detailed verification results

### Option 2: Using Orchestrator

```bash
cd src
python orchestrator.py --limit 10 --enhanced
```

This will:
- Process 10 cases from MIMIC-III
- Use enhanced auditor (v2.0)
- Save results to JSON file
- Run evaluation metrics

---

## 📊 Testing Scenarios

### 1. Basic Functionality Test

**Command:**
```bash
python test_integration.py
```

**Expected:**
- Successfully fetch case from MIMIC-III
- Coder proposes codes
- Enhanced auditor verifies/rejects codes
- Detailed verification breakdown shown

### 2. Comparison Test (v1.0 vs v2.0)

**Command:**
```bash
# Run with basic auditor (v1.0)
python orchestrator.py --limit 10 --basic --output results/v1.0_baseline.json

# Run with enhanced auditor (v2.0)
python orchestrator.py --limit 10 --enhanced --output results/v2.0_enhanced.json
```

**Compare:**
- Verification rates
- Rejection reasons
- Coverage improvements
- Precision improvements

### 3. Ablation Study

**Commands:**
```bash
# Full system
python orchestrator.py --limit 10 --enhanced --ablation full

# Without negation detection
python orchestrator.py --limit 10 --enhanced --ablation no-negation

# Without temporal extraction
python orchestrator.py --limit 10 --enhanced --ablation no-temporal

# Without exclusion checking
python orchestrator.py --limit 10 --enhanced --ablation no-exclusion

# Coder only (no auditor)
python orchestrator.py --limit 10 --enhanced --ablation coder-only
```

**Purpose:** Measure contribution of each component

---

## 📈 Evaluation Metrics

### Key Metrics to Track:

1. **Verification Rate:**
   - Percentage of proposed codes that are verified
   - Expected: Similar or improved vs v1.0

2. **Rejection Reasons:**
   - Negation detection rejections
   - Temporal logic notes
   - Exclusion rule violations
   - Evidence mismatch

3. **Coverage:**
   - Percentage of cases with at least one verified code
   - Expected: Maintained or improved vs v1.0

4. **Precision:**
   - Accuracy of verified codes (if ground truth available)
   - Expected: Improved vs v1.0 (fewer false positives)

5. **Hallucination Rate:**
   - Invalid codes proposed by coder
   - Expected: 0% (maintained from v1.0)

---

## 🔍 What to Look For

### Success Indicators:

✅ **Negation Detection Working:**
- Codes rejected when keywords are negated
- Examples: "no sign of diabetes" → E11.9 rejected

✅ **Temporal Logic Working:**
- History conditions detected
- Z-code suggestions provided
- Examples: "History of diabetes" → temporal note + Z-code suggestion

✅ **Exclusion Rules Working:**
- Conflicting codes rejected
- Examples: Type 2 diabetes rejected when Type 1 present

✅ **Overall Improvement:**
- Higher precision (fewer false positives)
- Maintained or improved coverage
- Zero hallucination rate maintained

### Potential Issues:

⚠️ **False Negatives:**
- Valid codes incorrectly rejected
- Check rejection reasons
- May need to refine patterns

⚠️ **False Positives:**
- Invalid codes incorrectly verified
- Check verification logic
- May need stricter rules

⚠️ **Performance:**
- Processing time per case
- Should be <1 second per case
- Optimize if needed

---

## 📋 Testing Checklist

### Before Running Tests:

- [ ] MIMIC-III database accessible
- [ ] Enhanced auditor initialized successfully
- [ ] All components imported correctly
- [ ] Test script runs without errors

### During Testing:

- [ ] Single case test passes
- [ ] Multiple cases process successfully
- [ ] Verification results make sense
- [ ] No critical errors occur

### After Testing:

- [ ] Results saved to JSON
- [ ] Evaluation metrics calculated
- [ ] Comparison with v1.0 completed
- [ ] Issues documented

---

## 🐛 Troubleshooting

### Issue: Database Connection Failed

**Solution:**
- Check database credentials in `database_connector.py`
- Verify MIMIC-III database is running
- Check network connectivity

### Issue: Import Errors

**Solution:**
- Ensure all files are in correct directories
- Check Python path includes `src/` and `src/`
- Verify all dependencies installed

### Issue: No Codes Generated

**Solution:**
- Check coder initialization
- Verify model is loaded
- Check clinical note format

### Issue: All Codes Rejected

**Solution:**
- Check knowledge base loaded correctly
- Verify code format normalization
- Review rejection reasons

---

## 📊 Expected Results

### Baseline (v1.0):
- Verification rate: ~24.47%
- Coverage: ~34.11%
- Hallucination rate: 0%

### Enhanced (v2.0):
- Verification rate: Similar or improved
- Coverage: Maintained or improved
- Precision: Improved (fewer false positives)
- Hallucination rate: 0% (maintained)

---

## 🚀 Next Steps After Testing

1. **Analyze Results:**
   - Compare v1.0 vs v2.0 metrics
   - Identify improvement areas
   - Document findings

2. **Refine Components:**
   - Adjust patterns if needed
   - Improve edge case handling
   - Optimize performance

3. **Scale Up:**
   - Run on larger dataset (100-1,000 cases)
   - Generate comprehensive evaluation
   - Prepare for paper results

---

**Document Status:** Complete  
**Last Updated:** December 2025  
**Next Review:** After initial integration testing

