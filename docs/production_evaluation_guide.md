# Production Evaluation Guide: 1000 Cases + Ablation Study

**Date**: December 31, 2025  
**Status**: Ready for Execution  
**Goal**: Scholarly rigor with comprehensive evaluation

---

## Quick Start

### 1. Full Production Run (1000 Cases)

```bash
# Run full enhanced system on 1000 cases
python3 src/orchestrator.py --limit 1000 --enhanced

# Results will be saved to: results/pipeline_run_TIMESTAMP_enhanced.json
```

### 2. Ablation Study

The orchestrator already supports several ablation modes:

```bash
# Full system (baseline for ablation)
python3 src/orchestrator.py --limit 1000 --enhanced --ablation full

# No negation detection
python3 src/orchestrator.py --limit 1000 --enhanced --ablation no-negation

# No temporal extraction
python3 src/orchestrator.py --limit 1000 --enhanced --ablation no-temporal

# No exclusion rules
python3 src/orchestrator.py --limit 1000 --enhanced --ablation no-exclusion

# Coder only (no auditor)
python3 src/orchestrator.py --limit 1000 --enhanced --ablation coder-only

# v1.0 Baseline
python3 src/orchestrator.py --limit 1000 --basic
```

---

## Ablation Configurations

| Configuration | Command | Description |
|---------------|---------|-------------|
| **Full System** | `--enhanced --ablation full` | Complete v2.0 with all components |
| **No Negation** | `--enhanced --ablation no-negation` | Negation detection disabled |
| **No Temporal** | `--enhanced --ablation no-temporal` | Temporal extraction disabled |
| **No Exclusion** | `--enhanced --ablation no-exclusion` | Exclusion rules disabled |
| **Coder Only** | `--enhanced --ablation coder-only` | No auditor (baseline) |
| **v1.0 Baseline** | `--basic` | Original baseline system |

---

## Automated Ablation Study

Use the ablation study script to run all configurations:

```bash
# Run all ablation configurations
python3 scripts/run_ablation_study.py --limit 1000

# Run specific configurations
python3 scripts/run_ablation_study.py --limit 1000 --config full no_negation

# List available configurations
python3 scripts/run_ablation_study.py --list-configs
```

---

## Expected Results

### Full Production Run

**Target Metrics**:
- Verification Rate: >90%
- Coverage: >50%
- Hallucination Rate: <5%
- Partial Match Rate: >25%

**Expected Duration**: 2-4 hours

### Ablation Study

**Configurations**: 6 configurations (excluding coder-only for now)
**Expected Duration**: 12-24 hours (6 × 2-4 hours each)

---

## Results Analysis

After running evaluations, analyze results:

```bash
# Analyze a specific result file
python3 -c "
import sys
sys.path.insert(0, 'src')
from evaluation import evaluate_pipeline_results, load_valid_icd10_codes

results_file = 'results/pipeline_run_TIMESTAMP_enhanced.json'
valid_codes = load_valid_icd10_codes()
evaluation = evaluate_pipeline_results(results_file, valid_codes)

print('Verification Rate:', evaluation['summary']['verification_rate'])
print('Coverage:', evaluation['summary']['coverage_rate'])
print('Hallucination Rate:', evaluation['summary']['hallucination_rate'])
"
```

---

## Comparison Analysis

To compare all ablation results:

1. Collect all result files from ablation study
2. Run evaluation on each
3. Compare metrics side-by-side
4. Generate comparison table

---

## For Manuscript

### Results Section

Report:
- Full system metrics (1000 cases)
- Ablation study results (component contributions)
- Comparison with v1.0 baseline

### Tables Needed

1. **Full System Performance** (1000 cases)
2. **Ablation Study Results** (component contributions)
3. **Comparison: v1.0 vs v2.0** (baseline comparison)

---

## Timeline

### Recommended Schedule

**Day 1**:
- Morning: Full production run (1000 cases) - 2-4 hours
- Afternoon: Start ablation study (run 2-3 configurations)

**Day 2**:
- Continue ablation study (remaining configurations)

**Day 3**:
- Complete ablation study
- Analysis and comparison
- Report generation

**Day 4**:
- Manuscript updates
- Final review

---

## Notes

- All results are automatically saved with timestamps
- Evaluation runs automatically after each pipeline run
- Results include comprehensive metrics
- Ablation modes are built into orchestrator

---

**Status**: Ready to Execute  
**Next Step**: Run full production evaluation

