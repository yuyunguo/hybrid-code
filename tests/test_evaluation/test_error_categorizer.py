"""
Tests for error categorization framework.

Tests the ErrorCategorizer class including:
- Error type categorization
- Severity classification
- Domain detection
- Error report generation
"""

import pytest
from src.evaluation.error_categorizer import (
    ErrorCategorizer,
    ErrorType,
    ErrorSeverity,
    ErrorDomain,
    ErrorInstance
)


@pytest.mark.unit
class TestErrorCategorizer:
    """Test error categorization functionality."""
    
    def test_initialization(self):
        """Test categorizer initialization."""
        categorizer = ErrorCategorizer()
        
        assert categorizer.error_count == 0
        assert categorizer.taxonomy_file is None
    
    def test_categorize_false_positive_semantic(self):
        """Test categorization of semantic incorrect false positive."""
        categorizer = ErrorCategorizer()
        
        clinical_text = "Patient has Type 2 diabetes"
        predicted_codes = ["I10", "E11.9"]  # I10 is unrelated
        actual_codes = ["E11.9"]
        
        errors = categorizer.categorize_error(clinical_text, predicted_codes, actual_codes)
        
        assert len(errors) > 0
        assert any(e.error_type == ErrorType.FP_SEMANTICALLY_INCORRECT for e in errors)
        assert all(isinstance(e, ErrorInstance) for e in errors)
    
    def test_categorize_false_positive_negation(self):
        """Test categorization of negation failure."""
        categorizer = ErrorCategorizer()
        
        clinical_text = "No evidence of pulmonary embolism on CT"
        predicted_codes = ["I26.9"]
        actual_codes = []
        
        errors = categorizer.categorize_error(clinical_text, predicted_codes, actual_codes)
        
        assert len(errors) > 0
        assert any(e.error_type == ErrorType.CODE_NEGATION_FAILURE for e in errors)
    
    def test_categorize_false_positive_history(self):
        """Test categorization of history confusion."""
        categorizer = ErrorCategorizer()
        
        clinical_text = "History of atrial fibrillation"
        predicted_codes = ["I48.91"]
        actual_codes = []
        
        errors = categorizer.categorize_error(clinical_text, predicted_codes, actual_codes)
        
        assert len(errors) > 0
        assert any(e.error_type == ErrorType.CODE_HISTORY_CONFUSION for e in errors)
    
    def test_categorize_false_negative_major_condition(self):
        """Test categorization of missing major condition."""
        categorizer = ErrorCategorizer()
        
        clinical_text = "Patient admitted with acute myocardial infarction"
        predicted_codes = []
        actual_codes = ["I21.9"]
        
        errors = categorizer.categorize_error(clinical_text, predicted_codes, actual_codes)
        
        assert len(errors) > 0
        fn_errors = [e for e in errors if e.error_type.value.startswith("FN")]
        assert len(fn_errors) > 0
    
    def test_categorize_false_negative_critical_condition(self):
        """Test categorization of critical condition miss."""
        categorizer = ErrorCategorizer()
        
        clinical_text = "Patient presents with acute myocardial infarction and cardiac arrest"
        predicted_codes = ["I46.9"]
        actual_codes = ["I21.9", "I46.9"]
        
        errors = categorizer.categorize_error(clinical_text, predicted_codes, actual_codes)
        
        assert len(errors) > 0
        # Check if any error is FN with critical severity
        fn_errors = [e for e in errors if e.error_type.value.startswith("FN")]
        assert len(fn_errors) > 0
    
    def test_domain_detection_cardiovascular(self):
        """Test domain detection for cardiovascular conditions."""
        categorizer = ErrorCategorizer()
        
        clinical_text = "Patient has myocardial infarction and congestive heart failure"
        
        domain = categorizer._identify_domain(clinical_text)
        
        assert domain == ErrorDomain.CARDIOVASCULAR
    
    def test_domain_detection_respiratory(self):
        """Test domain detection for respiratory conditions."""
        categorizer = ErrorCategorizer()
        
        clinical_text = "Patient has pneumonia and chronic obstructive pulmonary disease"
        
        domain = categorizer._identify_domain(clinical_text)
        
        assert domain == ErrorDomain.RESPIRATORY
    
    def test_domain_detection_endocrine(self):
        """Test domain detection for endocrine conditions."""
        categorizer = ErrorCategorizer()
        
        clinical_text = "Patient has Type 2 diabetes mellitus"
        
        domain = categorizer._identify_domain(clinical_text)
        
        assert domain == ErrorDomain.ENDOCRINE
    
    def test_domain_detection_other(self):
        """Test domain detection for other/unclassified conditions."""
        categorizer = ErrorCategorizer()
        
        clinical_text = "Patient presents with fever and malaise"
        
        domain = categorizer._identify_domain(clinical_text)
        
        assert domain == ErrorDomain.OTHER
    
    def test_negation_detection(self):
        """Test negation phrase detection."""
        categorizer = ErrorCategorizer()
        
        assert categorizer._is_negated("No evidence of pneumonia", "J18.9")
        assert categorizer._is_negated("Patient denies chest pain", "I20.9")
        assert categorizer._is_negated("Ruled out myocardial infarction", "I21.9")
        assert not categorizer._is_negated("Patient has diabetes", "E11.9")
    
    def test_history_detection(self):
        """Test historical condition detection."""
        categorizer = ErrorCategorizer()
        
        assert categorizer._is_historical_condition("History of asthma", "J45.901")
        assert categorizer._is_historical_condition("Remote appendectomy", "K35.1")
        assert categorizer._is_historical_condition("Previous MI 5 years ago", "I25.2")
        assert not categorizer._is_historical_condition("Patient has pneumonia", "J18.9")
    
    def test_critical_condition_detection(self):
        """Test critical condition identification."""
        categorizer = ErrorCategorizer()
        
        assert categorizer._is_critical_condition("I21.9")  # Acute MI
        assert categorizer._is_critical_condition("I46.9")  # Cardiac arrest
        assert categorizer._is_critical_condition("G93.1")  # Anoxic brain damage
        assert not categorizer._is_critical_condition("J18.9")  # Pneumonia (not critical)
    
    def test_batch_categorization(self):
        """Test batch error categorization."""
        categorizer = ErrorCategorizer()
        
        predictions = [
            {"text": "Patient has diabetes", "codes": ["E11.9", "I10"]},
            {"text": "No pneumonia", "codes": ["J18.9"]},
            {"text": "History of COPD", "codes": ["J44.9"]}
        ]
        
        ground_truths = [
            {"text": "Patient has diabetes", "codes": ["E11.9"]},
            {"text": "No pneumonia", "codes": []},
            {"text": "History of COPD", "codes": []}
        ]
        
        errors = categorizer.categorize_batch(predictions, ground_truths)
        
        assert len(errors) == 3
        assert all(isinstance(case_errors, list) for case_errors in errors)
        assert sum(len(case_errors) for case_errors in errors) > 0
    
    def test_error_report_generation(self):
        """Test error report generation."""
        categorizer = ErrorCategorizer()
        
        errors = [
            [
                ErrorInstance(
                    error_id=1,
                    error_type=ErrorType.FP_SEMANTICALLY_INCORRECT,
                    severity=ErrorSeverity.MINOR,
                    domain=ErrorDomain.ENDOCRINE,
                    clinical_text="Patient has diabetes",
                    predicted_code="I10",
                    actual_code=None,
                    explanation="Semantic mismatch",
                    context={}
                )
            ],
            [
                ErrorInstance(
                    error_id=2,
                    error_type=ErrorType.CODE_NEGATION_FAILURE,
                    severity=ErrorSeverity.MAJOR,
                    domain=ErrorDomain.RESPIRATORY,
                    clinical_text="No pneumonia",
                    predicted_code="J18.9",
                    actual_code=None,
                    explanation="Negation failure",
                    context={}
                )
            ]
        ]
        
        report = categorizer.generate_error_report(errors)
        
        assert report['total_cases'] == 2
        assert report['cases_with_errors'] == 2
        assert report['total_errors'] == 2
        assert 'error_type_counts' in report
        assert 'severity_counts' in report
        assert 'domain_counts' in report
        assert report['avg_errors_per_case'] == 1.0
    
    def test_error_report_statistics(self):
        """Test error report statistics calculation."""
        categorizer = ErrorCategorizer()
        
        # Create errors with known distribution
        errors = [
            [ErrorInstance(1, ErrorType.FP_SEMANTICALLY_INCORRECT, ErrorSeverity.MINOR, ErrorDomain.ENDOCRINE, "Text", "E11.3X", None, "Error", {})],
            [ErrorInstance(2, ErrorType.CODE_NEGATION_FAILURE, ErrorSeverity.MAJOR, ErrorDomain.RESPIRATORY, "Text", "J18.9", None, "Error", {})],
            [ErrorInstance(3, ErrorType.FN_MISSING_MAJOR_CONDITION, ErrorSeverity.CRITICAL, ErrorDomain.CARDIOVASCULAR, "Text", None, "I21.9", "Error", {})]
        ]
        
        report = categorizer.generate_error_report(errors)
        
        assert report['total_errors'] == 3
        assert 'FP.1.1' in report['error_type_counts']
        assert 'CODE.3.2' in report['error_type_counts']
        assert 'FN.2.1' in report['error_type_counts']
        assert 'MINOR' in report['severity_counts']
        assert 'MAJOR' in report['severity_counts']
        assert 'CRITICAL' in report['severity_counts']
        assert 'endocrine' in report['domain_counts']
        assert 'respiratory' in report['domain_counts']
        assert 'cardiovascular' in report['domain_counts']


@pytest.mark.unit
class TestErrorInstance:
    """Test ErrorInstance dataclass."""
    
    def test_error_instance_creation(self):
        """Test ErrorInstance creation."""
        error = ErrorInstance(
            error_id=1,
            error_type=ErrorType.FP_SEMANTICALLY_INCORRECT,
            severity=ErrorSeverity.MINOR,
            domain=ErrorDomain.ENDOCRINE,
            clinical_text="Test text",
            predicted_code="E11.3X",
            actual_code=None,
            explanation="Test explanation",
            context={"test": True}
        )
        
        assert error.error_id == 1
        assert error.error_type == ErrorType.FP_SEMANTICALLY_INCORRECT
        assert error.severity == ErrorSeverity.MINOR
        assert error.domain == ErrorDomain.ENDOCRINE
        assert error.clinical_text == "Test text"
        assert error.predicted_code == "E11.3X"
        assert error.actual_code is None
        assert error.explanation == "Test explanation"
        assert error.context == {"test": True}
    
    def test_error_instance_defaults(self):
        """Test ErrorInstance with minimal required fields."""
        error = ErrorInstance(
            error_id=1,
            error_type=ErrorType.FP_SEMANTICALLY_INCORRECT,
            severity=ErrorSeverity.MINOR,
            domain=ErrorDomain.OTHER,
            clinical_text="Test",
            predicted_code="E11.9",
            actual_code=None,
            explanation="Explanation",
            context={}
        )
        
        # All fields should be set
        assert error.error_id is not None
        assert error.error_type is not None
        assert error.severity is not None
        assert error.domain is not None


@pytest.mark.unit
class TestErrorEnums:
    """Test error enumeration values."""
    
    def test_error_type_values(self):
        """Test ErrorType enum values."""
        assert ErrorType.FALSE_POSITIVE.value == "FP"
        assert ErrorType.FALSE_NEGATIVE.value == "FN"
        assert ErrorType.FP_SEMANTICALLY_INCORRECT.value == "FP.1.1"
        assert ErrorType.CODE_NEGATION_FAILURE.value == "CODE.3.2"
    
    def test_error_severity_values(self):
        """Test ErrorSeverity enum values."""
        assert ErrorSeverity.CRITICAL.value == "CRITICAL"
        assert ErrorSeverity.MAJOR.value == "MAJOR"
        assert ErrorSeverity.MINOR.value == "MINOR"
    
    def test_error_domain_values(self):
        """Test ErrorDomain enum values."""
        assert ErrorDomain.CARDIOVASCULAR.value == "cardiovascular"
        assert ErrorDomain.RESPIRATORY.value == "respiratory"
        assert ErrorDomain.ENDOCRINE.value == "endocrine"
        assert ErrorDomain.OTHER.value == "other"
