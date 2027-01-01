"""
Shared pytest fixtures and configuration.
"""

import pytest
import os
import json
import tempfile
from typing import Dict, List
from unittest.mock import Mock, patch, MagicMock


# Sample test data
SAMPLE_CLINICAL_NOTES = [
    {
        "subject_id": "12345",
        "hadm_id": "67890",
        "text": "Patient is a 65-year-old male with Type 2 diabetes mellitus and essential hypertension. No evidence of myocardial infarction.",
        "codes": ["E11.9", "I10"]
    },
    {
        "subject_id": "23456",
        "hadm_id": "78901",
        "text": "45-year-old female with history of asthma presenting with acute exacerbation. Chronic kidney disease stage 3.",
        "codes": ["J45.901", "N18.3"]
    },
    {
        "subject_id": "34567",
        "hadm_id": "89012",
        "text": "Patient admitted with pneumonia. History of congestive heart failure. No active chest pain.",
        "codes": ["J18.9", "I50.9"]
    }
]


SAMPLE_ICD10_CODES = {
    "E11.9": "Type 2 diabetes mellitus without complications",
    "I10": "Essential (primary) hypertension",
    "J45.901": "Unspecified asthma with (acute) exacerbation",
    "N18.3": "Chronic kidney disease, stage 3 (moderate)",
    "J18.9": "Pneumonia, unspecified",
    "I50.9": "Heart failure, unspecified"
}


SAMPLE_GEM_MAPPINGS = {
    "25000": {"E11.9"},
    "25001": {"E11.65", "E11.8", "E11.9"},
    "4019": {"I10"},
    "49390": {"J45.909", "J45.901", "J45.902"},
    "5849": {"N17.9"},
    "5859": {"N18.9"},
    "486": {"J18.9"},
    "4280": {"I50.0", "I50.1", "I50.9", "I50.11", "I50.13"},
    "4281": {"I50.1"}
}


@pytest.fixture
def sample_clinical_notes():
    """
    Fixture providing sample clinical notes for testing.
    
    Returns:
        List of dictionaries containing sample clinical notes
    """
    return SAMPLE_CLINICAL_NOTES.copy()


@pytest.fixture
def sample_icd10_codes():
    """
    Fixture providing sample ICD-10 code descriptions for testing.
    
    Returns:
        Dictionary mapping ICD-10 codes to descriptions
    """
    return SAMPLE_ICD10_CODES.copy()


@pytest.fixture
def sample_gem_mappings():
    """
    Fixture providing sample GEM mappings for testing.
    
    Returns:
        Dictionary mapping ICD-9 codes to ICD-10 codes
    """
    return SAMPLE_GEM_MAPPINGS.copy()


@pytest.fixture
def temp_data_dir(tmp_path):
    """
    Fixture providing a temporary directory for test data.
    
    Args:
        tmp_path: pytest tmp_path fixture
    
    Returns:
        Path to temporary directory
    """
    # Create subdirectories
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "kb").mkdir()
    (tmp_path / "data" / "results").mkdir()
    
    return tmp_path


@pytest.fixture
def mock_kb_expansion_data():
    """
    Fixture providing mock KB expansion data.
    
    Returns:
        Dictionary containing mock KB expansion results
    """
    return {
        "original_kb_size": 1000,
        "expanded_kb_size": 1500,
        "new_codes": ["A00.1", "A01.0", "A02.0"],
        "validation_results": {
            "valid": 1450,
            "invalid": 50,
            "accuracy": 0.967
        }
    }


@pytest.fixture
def mock_llm_response():
    """
    Fixture providing mock LLM responses.
    
    Returns:
        Function that returns mock LLM responses
    """
    def _mock_response(prompt, **kwargs):
        return """Based on the clinical note, the following ICD-10 codes are appropriate:
1. E11.9 - Type 2 diabetes mellitus without complications
2. I10 - Essential (primary) hypertension
"""
    
    return _mock_response


@pytest.fixture
def mock_verification_result():
    """
    Fixture providing mock verification results.
    
    Returns:
        Mock VerificationResult object
    """
    result = MagicMock()
    result.valid = True
    result.confidence = 0.95
    result.violations = []
    result.details = {"negation_detected": False, "temporal_status": "current"}
    return result


@pytest.fixture
def sample_prediction_results():
    """
    Fixture providing sample prediction results for evaluation.
    
    Returns:
        List of prediction results
    """
    return [
        {
            "text": SAMPLE_CLINICAL_NOTES[0]["text"],
            "predicted_codes": ["E11.9", "I10"],
            "ground_truth_codes": SAMPLE_CLINICAL_NOTES[0]["codes"],
            "confidence": 0.92
        },
        {
            "text": SAMPLE_CLINICAL_NOTES[1]["text"],
            "predicted_codes": ["J45.901", "N18.3"],
            "ground_truth_codes": SAMPLE_CLINICAL_NOTES[1]["codes"],
            "confidence": 0.88
        },
        {
            "text": SAMPLE_CLINICAL_NOTES[2]["text"],
            "predicted_codes": ["J18.9", "I50.9"],
            "ground_truth_codes": SAMPLE_CLINICAL_NOTES[2]["codes"],
            "confidence": 0.91
        }
    ]


@pytest.fixture
def config_dict():
    """
    Fixture providing sample configuration dictionary.
    
    Returns:
        Dictionary containing configuration parameters
    """
    return {
        "llm": {
            "model_name": "BioMistral-7B",
            "temperature": 0.7,
            "max_tokens": 512,
            "top_p": 0.9
        },
        "kb_expansion": {
            "target_size": 2000,
            "batch_size": 100,
            "validation_threshold": 0.95
        },
        "verification": {
            "enable_negation": True,
            "enable_temporal": True,
            "enable_exclusion": True
        }
    }


# Skip markers
pytestmark = [
    pytest.mark.unit,
]
