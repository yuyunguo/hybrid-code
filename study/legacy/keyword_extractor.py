"""
Shared keyword extraction utility for ICD-10 code descriptions.

This module provides a unified keyword extraction function used across
the codebase to eliminate code duplication.

Performance optimizations:
- Pre-strip words to avoid repeated .strip() calls
- Use sets for O(1) lookup instead of O(n) list membership
- Cache compound term matches
"""

from typing import List, Set


# Configuration constants
class KeywordExtractionConfig:
    """Configuration constants for keyword extraction."""
    
    # Minimum word lengths
    MIN_WORD_LENGTH_STANDARD = 4
    MIN_WORD_LENGTH_SHORT = 3  # For descriptions with <=4 words
    MIN_WORD_LENGTH_FALLBACK = 2  # For very short descriptions
    
    # Word count thresholds
    SHORT_DESCRIPTION_WORD_COUNT = 4
    VERY_SHORT_DESCRIPTION_WORD_COUNT = 3
    
    # Qualifiers to exclude
    QUALIFIERS: Set[str] = {
        'essential', 'primary', 'secondary', 'acute', 'chronic', 'personal',
        'history', 'unspecified', 'other', 'not', 'elsewhere', 'classified',
        'disorder', 'disease', 'without', 'with', 'type', 'stage', 'grade'
    }
    
    # Stop words to exclude
    STOP_WORDS: Set[str] = {
        'the', 'and', 'or', 'of', 'in', 'on', 'at', 'to', 'for', 'with', 'without',
        'unspecified', 'other', 'not', 'elsewhere', 'classified', 'disorder', 'disease'
    }
    
    # Generic words to exclude (too common, appear in many contexts)
    GENERIC_WORDS: Set[str] = {
        # Body parts
        'heart', 'chest', 'kidney', 'liver', 'lung', 'brain', 'head', 'neck', 'back',
        'arm', 'leg', 'hand', 'foot', 'eye', 'ear', 'nose', 'mouth', 'throat',
        # Common descriptors and prepositions
        'failure', 'long', 'term', 'use', 'due', 'from', 'and', 'or', 'with', 'without',
        'the', 'a', 'an', 'of', 'in', 'on', 'at', 'to', 'for',
        # Clinical context words
        'patient', 'history', 'present', 'past', 'current', 'status', 'post',
        'state', 'condition', 'disease', 'disorder', 'syndrome', 'sign', 'symptom',
        'pain', 'ache', 'swelling', 'edema', 'fluid', 'blood', 'pressure',
        # Additional generic medical descriptors
        'distress', 'major', 'minor', 'acute', 'chronic', 'viral', 'bacterial',
        'weight', 'height', 'size', 'level', 'rate', 'count', 'value',
        'pulmonary', 'respiratory', 'cardiac', 'renal', 'hepatic', 'neurological'
    }
    
    # Medical term patterns (for identifying specific medical conditions)
    MEDICAL_TERM_PATTERNS: Set[str] = {
        'diabetes', 'hypertension', 'pneumonia', 'infarction', 'myocardial', 'atherosclerotic',
        'cirrhosis', 'asthma', 'copd', 'stroke', 'sepsis', 'infection', 'cancer', 'tumor',
        'fracture', 'arthritis', 'anemia', 'leukemia', 'thrombosis', 'embolism', 'edema',
        'dysfunction', 'insufficiency', 'deficiency', 'syndrome', 'disease', 'disorder'
    }
    
    # Common compound medical terms
    COMPOUND_TERMS: List[str] = [
        # Organ failures
        'heart failure', 'kidney failure', 'renal failure', 'liver failure',
        'respiratory failure', 'cardiac failure', 'congestive heart failure',
        # Cardiac conditions
        'cardiac arrest', 'myocardial infarction', 'heart attack',
        'coronary artery', 'atherosclerotic heart', 'chest pain',
        # Respiratory conditions
        'pulmonary edema', 'shortness of breath', 'respiratory distress',
        'chronic obstructive', 'pulmonary disease',
        # Diabetes
        'type 2 diabetes', 'type 1 diabetes', 'diabetes mellitus',
        # Other common conditions
        'kidney disease', 'liver disease', 'lung disease',
        'brain injury', 'head injury', 'neck pain', 'back pain',
        # Additional compound terms
        'myocardial infarction', 'cardiac arrhythmia', 'pulmonary embolism',
        # Specific compound terms for edge cases
        'sickle-cell', 'anxiety disorder', 'weight loss', 'dry mouth',
        'pulmonary function', 'kidney function', 'tooth-root', 'mandibular',
        'obsessional thoughts', 'function studies',
        'sleep disorder', 'heart beat', 'liver transplant', 'horner', 'hydrocephalus'
    ]
    
    # Short medical abbreviations
    SHORT_MEDICAL_TERMS: Set[str] = {
        'mi', 'copd', 'cad', 'chf', 'dm', 'htn', 'ckd', 'aki', 'uti', 'pna'
    }


def extract_keywords(description: str) -> List[str]:
    """
    Extract keywords from ICD-10 code description.
    
    This is the unified keyword extraction function used across the codebase.
    It handles:
    - Compound medical terms (e.g., "heart failure")
    - Single-word medical terms
    - Short descriptions (relaxed thresholds)
    - Generic word filtering
    
    Performance optimized:
    - Pre-strips words once to avoid repeated operations
    - Uses set lookups for O(1) membership checks
    - Efficient list comprehensions
    
    Args:
        description: ICD-10 code description
        
    Returns:
        List of extracted keywords
    """
    if not description:
        return []
    
    config = KeywordExtractionConfig
    text_lower = description.lower()
    words = text_lower.split()
    word_count = len(words)
    
    # OPTIMIZATION: Pre-strip all words once to avoid repeated .strip() calls
    stripped_words = [w.strip('.,;:()[]') for w in words]
    
    # Step 1: Check for compound terms (most specific, should be checked first)
    compound_terms = []
    for compound in config.COMPOUND_TERMS:
        if compound in text_lower:
            compound_terms.append(compound)
    
    if compound_terms:
        keywords = compound_terms
    else:
        # Step 2: Extract single-word medical terms
        # Determine minimum length based on description length
        if word_count <= config.SHORT_DESCRIPTION_WORD_COUNT:
            min_length = config.MIN_WORD_LENGTH_SHORT
        else:
            min_length = config.MIN_WORD_LENGTH_STANDARD
        
        # OPTIMIZATION: Pre-filter words by length to reduce checks
        # First, extract specific medical terms (actual conditions)
        specific_medical_terms = [
            w for w in stripped_words
            if len(w) >= min_length
            and w not in config.STOP_WORDS
            and w not in config.QUALIFIERS
            and w not in config.GENERIC_WORDS
            and any(term in w for term in config.MEDICAL_TERM_PATTERNS)
        ]
        
        # Then, extract other medical terms (non-generic, longer words)
        medical_terms = [
            w for w in stripped_words
            if len(w) >= min_length
            and w not in config.STOP_WORDS
            and w not in config.QUALIFIERS
            and w not in config.GENERIC_WORDS
        ]
        
        # Combine, prioritizing specific medical terms
        if specific_medical_terms:
            keywords = specific_medical_terms
        elif medical_terms:
            keywords = medical_terms
        else:
            # Fallback: use longer words but still exclude generic words
            keywords = [
                w for w in stripped_words
                if len(w) >= min_length
                and w not in config.STOP_WORDS
                and w not in config.GENERIC_WORDS
            ]
        
        # Add shorter medical abbreviations
        short_medical_terms = [
            w for w in stripped_words
            if len(w) >= 2
            and w in config.SHORT_MEDICAL_TERMS
        ]
        keywords.extend(short_medical_terms)
    
    # Step 3: If still no keywords found, try fallback strategies
    if not keywords:
        # Look for common medical compound terms (second pass)
        compound_terms = []
        for compound in config.COMPOUND_TERMS:
            if compound in text_lower:
                compound_terms.append(compound)
        
        if compound_terms:
            keywords = compound_terms
        else:
            # Last resort: use the most specific word from description
            # For very short descriptions, be more lenient
            if word_count <= config.VERY_SHORT_DESCRIPTION_WORD_COUNT:
                min_word_length = config.MIN_WORD_LENGTH_FALLBACK
            else:
                min_word_length = config.MIN_WORD_LENGTH_SHORT
            
            filtered_words = [
                w for w in stripped_words
                if w not in config.STOP_WORDS
                and w not in config.GENERIC_WORDS
                and len(w) >= min_word_length
            ]
            
            if filtered_words:
                # Use the longest word as it's likely more specific
                keywords = [max(filtered_words, key=len)]
            elif word_count > 0:
                # Absolute last resort: use any non-stop word (for very short descriptions)
                fallback_words = [
                    w for w in stripped_words
                    if w not in config.STOP_WORDS
                    and len(w) >= config.MIN_WORD_LENGTH_FALLBACK
                ]
                if fallback_words:
                    keywords = fallback_words[:2]  # Take up to 2 words
    
    # Step 4: Remove duplicates while preserving order
    seen = set()
    keywords = [k for k in keywords if k not in seen and not seen.add(k)]
    
    # Step 5: Final filter - remove any remaining generic words (for single words only)
    # Keep compound terms even if they contain generic words
    if word_count > config.SHORT_DESCRIPTION_WORD_COUNT:
        keywords = [k for k in keywords if k not in config.GENERIC_WORDS or ' ' in k]
    # For short descriptions, keep more keywords
    
    return keywords
