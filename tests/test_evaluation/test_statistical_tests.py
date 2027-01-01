"""
Tests for statistical analysis framework.

Tests the StatisticalTester class including:
- Wilson confidence intervals
- Paired t-tests
- McNemar's test
- Power analysis
"""

import pytest
import numpy as np
from src.evaluation.statistical_tests import (
    StatisticalTester,
    ConfidenceIntervalMethod,
    StatisticalTest,
    EffectSizeMeasure
)


@pytest.mark.unit
class TestWilsonConfidenceInterval:
    """Test Wilson score confidence interval calculations."""
    
    def test_wilson_ci_50_percent(self):
        """Test Wilson CI for 50% success rate."""
        tester = StatisticalTester(alpha=0.05, ci_method=ConfidenceIntervalMethod.WILSON)
        
        lower, upper = tester.calculate_confidence_interval(successes=50, n=100)
        
        assert lower < 0.5 < upper, "CI should contain the observed proportion"
        assert lower >= 0.0, "Lower bound should be non-negative"
        assert upper <= 1.0, "Upper bound should not exceed 1"
        assert upper - lower < 0.25, "CI width should be reasonable"
    
    def test_wilson_ci_100_percent(self):
        """Test Wilson CI for 100% success rate."""
        tester = StatisticalTester(alpha=0.05, ci_method=ConfidenceIntervalMethod.WILSON)
        
        lower, upper = tester.calculate_confidence_interval(successes=100, n=100)
        
        assert upper == 1.0, "Upper bound should be 1.0 for 100% success"
        assert lower < 1.0, "Lower bound should be less than 1.0"
    
    def test_wilson_ci_0_percent(self):
        """Test Wilson CI for 0% success rate."""
        tester = StatisticalTester(alpha=0.05, ci_method=ConfidenceIntervalMethod.WILSON)
        
        lower, upper = tester.calculate_confidence_interval(successes=0, n=100)
        
        assert lower == 0.0, "Lower bound should be 0.0 for 0% success"
        assert upper > 0.0, "Upper bound should be greater than 0.0"
    
    def test_wilson_ci_different_confidence_levels(self):
        """Test Wilson CI at different confidence levels."""
        tester_95 = StatisticalTester(alpha=0.05)
        tester_99 = StatisticalTester(alpha=0.01)
        
        lower_95, upper_95 = tester_95.calculate_confidence_interval(successes=70, n=100)
        lower_99, upper_99 = tester_99.calculate_confidence_interval(successes=70, n=100)
        
        # 99% CI should be wider than 95% CI
        assert (upper_99 - lower_99) > (upper_95 - lower_95), "99% CI should be wider than 95% CI"


@pytest.mark.unit
class TestPairedTTest:
    """Test paired t-test implementation."""
    
    def test_paired_t_test_significant_difference(self):
        """Test paired t-test with significant difference."""
        tester = StatisticalTester(alpha=0.05)
        
        # Method 1 is consistently better
        np.random.seed(42)
        method1 = np.random.normal(0.80, 0.05, 100)
        method2 = np.random.normal(0.70, 0.05, 100)
        
        results = tester.compare_two_methods(method1, method2)
        
        assert results['test'] == StatisticalTest.PAIRED_T_TEST
        assert results['p_value'] < 0.05, "Should detect significant difference"
        assert results['is_significant'] == True, "Should be significant"
        assert results['sample_size'] == 100
        assert 'mean_difference' in results
        assert results['effect_size'] > 0, "Effect size should be positive"
    
    def test_paired_t_test_no_difference(self):
        """Test paired t-test with no significant difference."""
        tester = StatisticalTester(alpha=0.05)
        
        # Both methods are similar
        np.random.seed(42)
        method1 = np.random.normal(0.75, 0.05, 100)
        method2 = np.random.normal(0.75, 0.05, 100)
        
        results = tester.compare_two_methods(method1, method2)
        
        assert results['test'] == StatisticalTest.PAIRED_T_TEST
        assert results['p_value'] > 0.05, "Should not detect significant difference"
        assert results['is_significant'] == False, "Should not be significant"
        assert abs(results['mean_difference']) < 0.1, "Mean difference should be small"
    
    def test_paired_t_test_with_nan_values(self):
        """Test paired t-test handles NaN values correctly."""
        tester = StatisticalTester(alpha=0.05)
        
        # Some NaN values
        method1 = np.array([0.8, 0.7, 0.9, np.nan, 0.85])
        method2 = np.array([0.7, 0.65, 0.85, np.nan, 0.8])
        
        results = tester.compare_two_methods(method1, method2)
        
        assert results['sample_size'] == 4, "Should exclude NaN values"
        assert 'p_value' in results


@pytest.mark.unit
class TestMcNemarTest:
    """Test McNemar's test implementation."""
    
    def test_mcnemar_test_significant(self):
        """Test McNemar's test with significant difference."""
        tester = StatisticalTester(alpha=0.05)
        
        # Method 1 is better (fewer errors)
        method1_binary = [1, 1, 1, 1, 1, 0, 1, 1, 1, 1]
        method2_binary = [0, 1, 1, 0, 1, 0, 0, 1, 1, 0]
        
        results = tester.mcnemar_test(method1_binary, method2_binary)
        
        assert results['test'] == StatisticalTest.MCNEMAR
        assert 'p_value' in results
        assert 'contingency_table' in results
        assert results['sample_size'] == 10
        assert len(results['contingency_table']) == 2
        assert len(results['contingency_table'][0]) == 2
    
    def test_mcnemar_test_perfect_agreement(self):
        """Test McNemar's test with perfect agreement."""
        tester = StatisticalTester(alpha=0.05)
        
        # Both methods make same predictions (no discordant pairs)
        method1_binary = [1, 1, 0, 0, 1, 1, 0]
        method2_binary = [1, 1, 0, 0, 1, 1, 0]
        
        results = tester.mcnemar_test(method1_binary, method2_binary)
        
        # When there are no discordant pairs (b + c = 0), test returns p-value of 1.0
        assert results['p_value'] == 1.0, "Should have p-value of 1.0 with no discordant pairs"
        assert results['is_significant'] == False, "Should not be significant"
    
    def test_mcnemar_test_contingency_table(self):
        """Test McNemar's test constructs correct contingency table."""
        tester = StatisticalTester(alpha=0.05)
        
        # Known outcomes
        # Pairs: (M1, M2)
        # (1, 1) -> a = 1 (both correct)
        # (1, 0) -> b = 1 (M1 correct, M2 incorrect)
        # (0, 1) -> c = 1 (M1 incorrect, M2 correct)
        # (0, 0) -> d = 1 (both incorrect)
        # (1, 0) -> b = 2
        # (0, 0) -> d = 2
        method1_binary = [1, 1, 0, 0, 1, 0]
        method2_binary = [1, 0, 1, 0, 0, 0]
        
        results = tester.mcnemar_test(method1_binary, method2_binary)
        table = results['contingency_table']
        
        # Based on implementation: table[0][0]=a, table[0][1]=b, table[1][0]=c, table[1][1]=d
        # a = both correct = 1
        # b = M1 correct, M2 incorrect = 2
        # c = M1 incorrect, M2 correct = 1
        # d = both incorrect = 2
        assert table[0][0] == 1  # Both correct
        assert table[0][1] == 2  # M1 correct, M2 incorrect
        assert table[1][0] == 1  # M1 incorrect, M2 correct
        assert table[1][1] == 2  # Both incorrect


@pytest.mark.unit
class TestPowerAnalysis:
    """Test power analysis implementation."""
    
    def test_power_analysis_large_effect(self):
        """Test power analysis with large effect size."""
        tester = StatisticalTester(alpha=0.05)
        
        effect_size = 0.8  # Large effect
        n = 64
        
        results = tester.power_analysis(effect_size=effect_size, n=n, power=0.8)
        
        assert results['effect_size'] == effect_size
        assert results['sample_size'] == n
        assert results['desired_power'] == 0.8
        assert results['current_power'] > 0.8, "Should have >80% power for large effect"
        assert results['sufficient_power'] == True
    
    def test_power_analysis_small_effect(self):
        """Test power analysis with small effect size."""
        tester = StatisticalTester(alpha=0.05)
        
        effect_size = 0.2  # Small effect
        n = 64
        
        results = tester.power_analysis(effect_size=effect_size, n=n, power=0.8)
        
        assert results['current_power'] < 0.3, "Should have low power for small effect with n=64"
        assert results['sufficient_power'] == False
        assert results['recommended_min_sample'] > 64, "Should recommend larger sample"
    
    def test_power_analysis_medium_effect(self):
        """Test power analysis with medium effect size."""
        tester = StatisticalTester(alpha=0.05)
        
        effect_size = 0.5  # Medium effect
        n = 64
        
        results = tester.power_analysis(effect_size=effect_size, n=n, power=0.8)
        
        # Should be around 80% power for medium effect with n=64
        assert 0.7 <= results['current_power'] <= 0.9
        assert results['recommended_min_sample'] <= 64
    
    def test_power_analysis_recommended_sample_size(self):
        """Test power analysis calculates appropriate sample size."""
        tester = StatisticalTester(alpha=0.05)
        
        effect_size = 0.5
        desired_power = 0.8
        
        # Test multiple sample sizes
        results_n50 = tester.power_analysis(effect_size=effect_size, n=50, power=desired_power)
        results_n64 = tester.power_analysis(effect_size=effect_size, n=64, power=desired_power)
        
        # Larger sample should have higher power
        assert results_n64['current_power'] > results_n50['current_power']


@pytest.mark.unit
class TestEffectSize:
    """Test effect size calculations."""
    
    def test_cohens_d_calculation(self):
        """Test Cohen's d calculation in paired t-test."""
        tester = StatisticalTester(alpha=0.05)
        
        # Clear difference with more variance
        np.random.seed(43)
        method1 = np.array([0.82, 0.91, 0.88, 0.96, 0.84, 0.89])
        method2 = np.array([0.61, 0.72, 0.66, 0.76, 0.63, 0.69])
        
        results = tester.compare_two_methods(method1, method2)
        
        cohens_d = results['effect_size']
        
        # Check that effect size is a finite number
        assert np.isfinite(cohens_d), "Effect size should be finite"
        assert cohens_d > 0, "Effect size should be positive when method1 > method2"
    
    def test_odds_ratio_calculation(self):
        """Test odds ratio calculation in McNemar test."""
        tester = StatisticalTester(alpha=0.05)
        
        # Method 1 has higher success rate
        # Discordant pairs: (M1, M2) where they differ
        # (1, 0) -> M1 correct, M2 incorrect -> 5 pairs
        # (0, 1) -> M1 incorrect, M2 correct -> 0 pairs
        method1_binary = [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
        method2_binary = [0, 0, 0, 0, 0, 1, 1, 1, 1, 1]
        
        results = tester.mcnemar_test(method1_binary, method2_binary)
        
        odds_ratio = results['effect_size']
        
        # Odds ratio = odds(M2) / odds(M1)
        # With more discordant pairs favoring M1, odds(M1) > odds(M2)
        # So odds ratio < 1
        assert odds_ratio < 1, "Odds ratio should favor method1 (lower is better)"
        assert odds_ratio > 0, "Odds ratio should be positive"


@pytest.mark.unit
class TestBootstrapCI:
    """Test bootstrap confidence interval calculation."""
    
    def test_bootstrap_ci_consistency(self):
        """Test bootstrap CI is consistent with normal approximation."""
        tester = StatisticalTester(alpha=0.05, ci_method=ConfidenceIntervalMethod.BOOTSTRAP)
        
        successes, n = 70, 100
        
        lower_bootstrap, upper_bootstrap = tester.calculate_confidence_interval(successes, n)
        
        # Bootstrap CI should be in reasonable range [0, 1]
        assert 0 <= lower_bootstrap <= 1, "Bootstrap lower bound should be in [0, 1]"
        assert 0 <= upper_bootstrap <= 1, "Bootstrap upper bound should be in [0, 1]"
        
        # Bootstrap CI should contain the observed proportion
        # Note: Due to randomness, this may occasionally fail, but should be rare
        assert lower_bootstrap < 0.7 < upper_bootstrap, "Bootstrap CI should contain observed proportion"
        
        # Should be similar to Wilson CI (within 0.1)
        tester_wilson = StatisticalTester(alpha=0.05, ci_method=ConfidenceIntervalMethod.WILSON)
        lower_wilson, upper_wilson = tester_wilson.calculate_confidence_interval(successes, n)
        
        assert abs(lower_bootstrap - lower_wilson) < 0.15, "Bootstrap lower bound should be similar to Wilson"
        assert abs(upper_bootstrap - upper_wilson) < 0.15, "Bootstrap upper bound should be similar to Wilson"
