"""
Tests for error analysis framework.

Tests the ErrorAnalyzer class including:
- Error frequency analysis
- Qualitative error examples
- Error recovery analysis
- Comparison profiles
"""

import pytest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'experiments'))
from analyze_errors import ErrorAnalyzer
from src.evaluation.error_categorizer import (
    ErrorType,
    ErrorSeverity,
    ErrorDomain,
    ErrorInstance
)


@pytest.mark.unit
class TestErrorAnalyzer:
    """Test error analysis functionality."""
    
    def test_initialization(self):
        """Test analyzer initialization."""
        analyzer = ErrorAnalyzer()
        
        assert analyzer.analysis_results == {}
    
    def test_analyze_error_frequency_by_type(self):
        """Test error frequency analysis by error type."""
        analyzer = ErrorAnalyzer()
        
        errors = [
            [
                ErrorInstance(1, ErrorType.FP_SEMANTICALLY_INCORRECT, ErrorSeverity.MINOR, ErrorDomain.ENDOCRINE, "Text", "E11.3X", None, "Error", {})
            ],
            [
                ErrorInstance(2, ErrorType.CODE_NEGATION_FAILURE, ErrorSeverity.MAJOR, ErrorDomain.RESPIRATORY, "Text", "J18.9", None, "Error", {})
            ],
            [
                ErrorInstance(3, ErrorType.FN_MISSING_MAJOR_CONDITION, ErrorSeverity.CRITICAL, ErrorDomain.CARDIOVASCULAR, "Text", None, "I21.9", "Error", {})
            ]
        ]
        
        report = analyzer.analyze_error_frequency(errors, "error_type")
        
        assert report['total_errors'] == 3
        assert report['num_categories'] == 3
        assert 'distribution' in report
        assert 'FP.1.1' in report['distribution']
        assert 'CODE.3.2' in report['distribution']
        assert 'FN.2.1' in report['distribution']
    
    def test_analyze_error_frequency_by_severity(self):
        """Test error frequency analysis by severity."""
        analyzer = ErrorAnalyzer()
        
        errors = [
            [
                ErrorInstance(1, ErrorType.FP_SEMANTICALLY_INCORRECT, ErrorSeverity.MINOR, ErrorDomain.ENDOCRINE, "Text", "E11.3X", None, "Error", {})
            ],
            [
                ErrorInstance(2, ErrorType.CODE_NEGATION_FAILURE, ErrorSeverity.MAJOR, ErrorDomain.RESPIRATORY, "Text", "J18.9", None, "Error", {})
            ],
            [
                ErrorInstance(3, ErrorType.FN_MISSING_MAJOR_CONDITION, ErrorSeverity.CRITICAL, ErrorDomain.CARDIOVASCULAR, "Text", None, "I21.9", "Error", {})
            ]
        ]
        
        report = analyzer.analyze_error_frequency(errors, "severity")
        
        assert report['total_errors'] == 3
        assert report['distribution']['MINOR']['count'] == 1
        assert report['distribution']['MAJOR']['count'] == 1
        assert report['distribution']['CRITICAL']['count'] == 1
    
    def test_analyze_error_frequency_by_domain(self):
        """Test error frequency analysis by domain."""
        analyzer = ErrorAnalyzer()
        
        errors = [
            [
                ErrorInstance(1, ErrorType.FP_SEMANTICALLY_INCORRECT, ErrorSeverity.MINOR, ErrorDomain.ENDOCRINE, "Text", "E11.3X", None, "Error", {})
            ],
            [
                ErrorInstance(2, ErrorType.CODE_NEGATION_FAILURE, ErrorSeverity.MAJOR, ErrorDomain.RESPIRATORY, "Text", "J18.9", None, "Error", {})
            ],
            [
                ErrorInstance(3, ErrorType.FN_MISSING_MAJOR_CONDITION, ErrorSeverity.CRITICAL, ErrorDomain.CARDIOVASCULAR, "Text", None, "I21.9", "Error", {})
            ]
        ]
        
        report = analyzer.analyze_error_frequency(errors, "domain")
        
        assert report['total_errors'] == 3
        assert report['distribution']['endocrine']['count'] == 1
        assert report['distribution']['respiratory']['count'] == 1
        assert report['distribution']['cardiovascular']['count'] == 1
    
    def test_generate_error_examples(self):
        """Test qualitative error examples generation."""
        analyzer = ErrorAnalyzer()
        
        errors = [
            [
                ErrorInstance(1, ErrorType.FP_SEMANTICALLY_INCORRECT, ErrorSeverity.MINOR, ErrorDomain.ENDOCRINE, "Patient has diabetes", "I10", None, "Semantic error", {})
            ],
            [
                ErrorInstance(2, ErrorType.CODE_NEGATION_FAILURE, ErrorSeverity.MAJOR, ErrorDomain.RESPIRATORY, "No pneumonia", "J18.9", None, "Negation error", {})
            ]
        ]
        
        examples = analyzer.generate_error_examples(errors, n=2)
        
        assert examples['num_examples'] == 2
        assert len(examples['examples']) == 2
        assert 'example_id' in examples['examples'][0]
        assert 'error_type' in examples['examples'][0]
        assert 'severity' in examples['examples'][0]
        assert 'domain' in examples['examples'][0]
        assert 'clinical_text' in examples['examples'][0]
    
    def test_generate_error_examples_with_filter(self):
        """Test error examples generation with filters."""
        analyzer = ErrorAnalyzer()
        
        errors = [
            [
                ErrorInstance(1, ErrorType.FP_SEMANTICALLY_INCORRECT, ErrorSeverity.MINOR, ErrorDomain.ENDOCRINE, "Text", "E11.3X", None, "Error", {})
            ],
            [
                ErrorInstance(2, ErrorType.CODE_NEGATION_FAILURE, ErrorSeverity.MAJOR, ErrorDomain.RESPIRATORY, "Text", "J18.9", None, "Error", {})
            ],
            [
                ErrorInstance(3, ErrorType.FN_MISSING_MAJOR_CONDITION, ErrorSeverity.CRITICAL, ErrorDomain.CARDIOVASCULAR, "Text", None, "I21.9", "Error", {})
            ]
        ]
        
        # Filter by severity
        examples = analyzer.generate_error_examples(errors, n=10, severity="CRITICAL")
        
        assert examples['num_examples'] == 1
        assert examples['examples'][0]['severity'] == "CRITICAL"
    
    def test_analyze_error_recovery(self):
        """Test error recovery analysis."""
        analyzer = ErrorAnalyzer()
        
        errors = [
            [
                ErrorInstance(1, ErrorType.FP_SEMANTICALLY_INCORRECT, ErrorSeverity.MINOR, ErrorDomain.ENDOCRINE, "Text", "I10", None, "Error", {})
            ],
            [],
            [
                ErrorInstance(2, ErrorType.FN_MISSING_MAJOR_CONDITION, ErrorSeverity.MAJOR, ErrorDomain.CARDIOVASCULAR, "Text", None, "I21.9", "Error", {})
            ]
        ]
        
        predictions = [["I10"], [], []]
        ground_truths = [["E11.9"], [], ["I21.9"]]
        
        report = analyzer.analyze_error_recovery(errors, predictions, ground_truths)
        
        assert report['case_level_metrics']['total_cases'] == 3
        assert report['case_level_metrics']['cases_with_errors'] == 2
        assert report['case_level_metrics']['cases_without_errors'] == 1
        assert 'mean_errors_per_case' in report['case_level_metrics']
        assert 'precision' in report['overall_metrics']
        assert 'recall' in report['overall_metrics']
        assert 'f1_score' in report['overall_metrics']
    
    def test_analyze_error_recovery_empty_errors(self):
        """Test error recovery analysis with empty errors."""
        analyzer = ErrorAnalyzer()
        
        errors = [[], [], []]
        predictions = [["E11.9"], ["J18.9"], ["I21.9"]]
        ground_truths = [["E11.9"], ["J18.9"], ["I21.9"]]
        
        report = analyzer.analyze_error_recovery(errors, predictions, ground_truths)
        
        assert report['case_level_metrics']['total_cases'] == 3
        assert report['case_level_metrics']['cases_with_errors'] == 0
        assert report['case_level_metrics']['cases_without_errors'] == 3
        assert report['overall_metrics']['precision'] == 1.0
        assert report['overall_metrics']['recall'] == 1.0
        assert report['overall_metrics']['f1_score'] == 1.0
    
    def test_compare_error_profiles(self):
        """Test error profile comparison between two methods."""
        analyzer = ErrorAnalyzer()
        
        method1_errors = [
            [
                ErrorInstance(1, ErrorType.FP_SEMANTICALLY_INCORRECT, ErrorSeverity.MINOR, ErrorDomain.ENDOCRINE, "Text", "E11.3X", None, "Error", {})
            ]
        ]
        
        method2_errors = [
            [
                ErrorInstance(1, ErrorType.FP_SEMANTICALLY_INCORRECT, ErrorSeverity.MINOR, ErrorDomain.ENDOCRINE, "Text", "I10", None, "Error", {}),
            ],
            [
                ErrorInstance(2, ErrorType.CODE_NEGATION_FAILURE, ErrorSeverity.MAJOR, ErrorDomain.RESPIRATORY, "Text", "J18.9", None, "Error", {})
            ]
        ]
        
        comparison = analyzer.compare_error_profiles(method1_errors, method2_errors)
        
        assert 'method1' in comparison
        assert 'method2' in comparison
        assert 'comparison' in comparison
        assert comparison['method1']['total_errors'] == 1
        assert comparison['method2']['total_errors'] == 2
        assert 'error_reduction_percent' in comparison['comparison']
    
    def test_generate_summary_report(self):
        """Test comprehensive summary report generation."""
        analyzer = ErrorAnalyzer()
        
        errors = [
            [
                ErrorInstance(1, ErrorType.FP_SEMANTICALLY_INCORRECT, ErrorSeverity.MINOR, ErrorDomain.ENDOCRINE, "Text", "I10", None, "Error", {})
            ],
            [
                ErrorInstance(2, ErrorType.CODE_NEGATION_FAILURE, ErrorSeverity.MAJOR, ErrorDomain.RESPIRATORY, "Text", "J18.9", None, "Error", {})
            ]
        ]
        
        predictions = [["I10"], ["J18.9"]]
        ground_truths = [["E11.9"], []]
        
        report = analyzer.generate_summary_report(errors, predictions, ground_truths)
        
        assert 'error_frequency' in report
        assert 'error_recovery' in report
        assert 'error_examples' in report
        assert 'summary' in report
        assert report['summary']['total_cases'] == 2
        assert report['summary']['total_errors'] == 2
    
    def test_print_summary(self, capsys):
        """Test summary printing."""
        analyzer = ErrorAnalyzer()
        
        errors = [
            [
                ErrorInstance(1, ErrorType.FP_SEMANTICALLY_INCORRECT, ErrorSeverity.MINOR, ErrorDomain.ENDOCRINE, "Text", "E11.3X", None, "Error", {})
            ]
        ]
        
        predictions = [["E11.3X"]]
        ground_truths = [["E11.9"]]
        
        report = analyzer.generate_summary_report(errors, predictions, ground_truths)
        
        # Print summary and capture output
        analyzer.print_summary(report)
        
        captured = capsys.readouterr().out + capsys.readouterr().err
        
        # Check that output contains expected sections
        assert "ERROR ANALYSIS SUMMARY" in captured
        assert "Overall Metrics" in captured
        assert "Most Common Error Types" in captured
    
    def test_analyze_error_frequency_empty(self):
        """Test error frequency analysis with empty errors."""
        analyzer = ErrorAnalyzer()
        
        errors = []
        
        report = analyzer.analyze_error_frequency(errors, "error_type")
        
        assert report['total_errors'] == 0
        assert 'group_by' in report
        assert 'message' in report
    
    def test_generate_error_examples_empty(self):
        """Test error examples generation with empty errors."""
        analyzer = ErrorAnalyzer()
        
        errors = []
        
        examples = analyzer.generate_error_examples(errors, n=10)
        
        assert examples['num_examples'] == 0
        assert len(examples['examples']) == 0
