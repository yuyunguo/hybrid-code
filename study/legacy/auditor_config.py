"""
Configuration constants for the enhanced auditor.

This module centralizes all configuration values (thresholds, constants)
to eliminate magic numbers and make the system more maintainable.
"""

from typing import Set


class AuditorConfig:
    """Configuration constants for the enhanced auditor."""
    
    # Negation detection thresholds
    NEGATION_CONFIDENCE_THRESHOLD = 0.85  # Increased from 0.8 to reduce false positives
    NEGATION_CONFIDENCE_THRESHOLD_OLD = 0.8  # Previous threshold (for reference)
    MULTIPLE_NEGATION_COUNT = 2  # Number of negated keywords required to reject
    
    # Evidence matching thresholds
    EVIDENCE_MATCH_RATIO_THRESHOLD = 0.1  # At least 10% of keywords must match
    EVIDENCE_MIN_MATCHES = 1  # Minimum number of keyword matches required
    
    # Keyword limits
    PRIMARY_KEYWORDS_FOR_NEGATION = 3  # Check first 3 keywords for negation
    PRIMARY_KEYWORDS_FOR_TEMPORAL = 3  # Check first 3 keywords for temporal
    MAX_KEYWORDS_TO_CHECK = 5  # Maximum keywords to check in fallback
    
    # Common codes with relaxed evidence requirements
    COMMON_CODES: Set[str] = {
        "I10", "E11.9", "I25.10", "I50.9", "E78.5", "N17.9", "J18.9",
        "J44.9", "I21.9", "A41.9", "D64.9", "E03.9", "K21.9", "N40.0",
        "B20", "F32.9", "K74.60", "B18.2", "Z79.4", "Z87.891", "R64",
        "I50.1", "I50.2", "I11.9", "I12.9", "I13.9", "I25.9", "J45.909",
        # Added frequently rejected codes that are now in KB
        "I45.10", "R00.1", "R00.2", "R01.1", "G80.0", "Z37.2", "D68.9",
        "I65.9", "I65.1", "N76.4"
    }
    
    # Exception rules for common false positive negations
    # These codes are often incorrectly flagged as negated
    NEGATION_EXCEPTIONS: Set[str] = {
        "A41.9",  # Sepsis - often false positive
        "J18.9",  # Pneumonia - often false positive
        "I10",    # Hypertension - often false positive
        "K74.60", # Cirrhosis - often false positive
    }
    
    # Temporal extraction thresholds
    TEMPORAL_CONFIDENCE_THRESHOLD = 0.7  # Minimum confidence for temporal extraction
    
    # Evidence matching - keyword matching
    KEYWORD_PARTIAL_MATCH_MIN_LENGTH = 4  # Minimum length for partial keyword matching
    
    # Multiple negation threshold
    MULTIPLE_NEGATION_COUNT = 2  # Reject if 2+ keywords are negated

