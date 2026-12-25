"""
Temporal Extractor: Enhanced Evidence Verification Component

Extracts temporal information from clinical text to distinguish between
"history of" conditions and "current" conditions. Applies appropriate
coding rules (e.g., Z codes for history).
"""

import re
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass
from enum import Enum

try:
    from .auditor_config import AuditorConfig
except ImportError:
    # Fallback for direct execution
    try:
        from auditor_config import AuditorConfig
    except ImportError:
        # Fallback if config not available
        class AuditorConfig:
            TEMPORAL_CONFIDENCE_THRESHOLD = 0.7


class TemporalType(Enum):
    """Temporal classification of a condition."""
    CURRENT = "current"  # Current/active condition
    HISTORY = "history"  # Past history of condition
    UNKNOWN = "unknown"  # Cannot determine


@dataclass
class TemporalResult:
    """Result of temporal extraction."""
    temporal_type: TemporalType
    confidence: float
    method: str  # "pattern" or "nlp"
    matched_pattern: Optional[str] = None
    context: Optional[str] = None
    suggested_z_code: Optional[str] = None


class TemporalExtractor:
    """
    Extracts temporal information from clinical text.
    
    Distinguishes between:
    - Current conditions (e.g., "Patient has diabetes")
    - History of conditions (e.g., "History of diabetes")
    
    Applies appropriate coding rules:
    - Current conditions: Use primary diagnosis code
    - History of conditions: Use Z code (e.g., Z86.4 for history of diabetes)
    """
    
    def __init__(self, use_nlp: bool = True, window_size: int = 10):
        """
        Initialize temporal extractor.
        
        Args:
            use_nlp: Whether to use NLP libraries if available
            window_size: Number of words to check around keyword for temporal markers
        """
        self.use_nlp = use_nlp
        self.window_size = window_size
        
        # Pattern-based temporal markers for history
        self.history_patterns = [
            r'\bhistory\s+of\b',
            r'\bpast\s+history\s+of\b',
            r'\bprior\s+history\s+of\b',
            r'\bprevious\s+history\s+of\b',
            r'\bhad\s+(?:a\s+)?history\s+of\b',
            r'\bwith\s+history\s+of\b',
            r'\bh/o\b',  # Abbreviation for "history of"
            r'\bhx\s+of\b',  # Abbreviation for "history of"
            r'\bprior\s+(?:diagnosis|dx)\s+of\b',
            r'\bprevious\s+(?:diagnosis|dx)\s+of\b',
            r'\bwas\s+diagnosed\s+with\b',  # Past tense
            r'\bdiagnosed\s+in\s+\d{4}\b',  # Past year
            r'\byears?\s+ago\b',  # Temporal distance
        ]
        
        # Pattern-based temporal markers for current
        self.current_patterns = [
            r'\bcurrent\s+(?:diagnosis|condition|dx)\s+of\b',
            r'\bactive\s+(?:diagnosis|condition)\s+of\b',
            r'\bnow\s+(?:has|presents?|with)\b',
            r'\bcurrently\s+(?:has|presents?|with)\b',
            r'\bdiagnosed\s+(?:with|as)\b',  # Present tense context
            r'\bpresents?\s+with\b',
            r'\badmission\s+for\b',
        ]
        
        # Compile patterns for efficiency
        self.history_compiled = [re.compile(p, re.IGNORECASE) for p in self.history_patterns]
        self.current_compiled = [re.compile(p, re.IGNORECASE) for p in self.current_patterns]
        
        # Z-code mappings for common history conditions
        self.z_code_mappings = {
            "diabetes": "Z86.4",  # Personal history of diabetes mellitus
            "hypertension": "Z86.7",  # Personal history of diseases of the circulatory system
            "heart failure": "Z95.1",  # Presence of aortocoronary bypass graft
            "asthma": "Z87.0",  # Personal history of diseases of the respiratory system
            "pneumonia": "Z87.0",  # Personal history of diseases of the respiratory system
            "stroke": "Z86.7",  # Personal history of diseases of the circulatory system
            "mi": "Z95.1",  # Personal history of myocardial infarction
            "myocardial infarction": "Z95.1",
            "copd": "Z87.0",  # Personal history of diseases of the respiratory system
        }
        
        # NLP model (lazy loading)
        self.nlp_model = None
        self._load_nlp_model()
    
    def _load_nlp_model(self):
        """Load NLP model if available and requested."""
        if not self.use_nlp:
            return
        
        try:
            import spacy
            
            # Try to load large model first (better accuracy: better NER, dependency parsing, POS tagging)
            # Exclude medspacy components to avoid compatibility issues
            # Catch all exceptions during loading - medspacy can cause TypeError during deserialization
            try:
                self.nlp_model = spacy.load("en_core_web_lg", exclude=["medspacy_pyrush", "medspacy_sectionizer"])
                print("[TEMPORAL] Loaded spaCy large model (en_core_web_lg) - better accuracy for temporal extraction")
            except Exception as e:
                # If TypeError (likely medspacy deserialization issue), try smaller models
                if isinstance(e, TypeError):
                    print(f"[TEMPORAL] Large model error (likely medspacy conflict): {type(e).__name__}")
                    print("[TEMPORAL] Falling back to smaller models...")
                    # Try medium model
                    try:
                        self.nlp_model = spacy.load("en_core_web_md", exclude=["medspacy_pyrush", "medspacy_sectionizer"])
                        print("[TEMPORAL] Loaded spaCy medium model (en_core_web_md)")
                    except Exception as e2:
                        if isinstance(e2, TypeError):
                            print(f"[TEMPORAL] Medium model error (likely medspacy conflict): {type(e2).__name__}")
                            print("[TEMPORAL] Falling back to small model...")
                            # Try small model
                            try:
                                self.nlp_model = spacy.load("en_core_web_sm", exclude=["medspacy_pyrush", "medspacy_sectionizer"])
                                print("[TEMPORAL] Loaded spaCy small model (en_core_web_sm)")
                            except Exception as e3:
                                if isinstance(e3, TypeError):
                                    print(f"[TEMPORAL] All models failed (medspacy conflicts): {type(e3).__name__}")
                                    print("[TEMPORAL] Using pattern-based only - system will still work accurately")
                                    self.nlp_model = None
                                    return
                                else:
                                    # OSError - model not found, skip to pattern-based
                                    print("[TEMPORAL] Warning: No spaCy models available. Using pattern-based only.")
                                    self.nlp_model = None
                                    return
                        else:
                            # OSError - medium model not found, try small
                            try:
                                self.nlp_model = spacy.load("en_core_web_sm", exclude=["medspacy_pyrush", "medspacy_sectionizer"])
                                print("[TEMPORAL] Loaded spaCy small model (en_core_web_sm)")
                            except Exception:
                                print("[TEMPORAL] Warning: No spaCy models available. Using pattern-based only.")
                                self.nlp_model = None
                                return
                else:
                    # OSError (model not found), try other models
                    try:
                        self.nlp_model = spacy.load("en_core_web_md", exclude=["medspacy_pyrush", "medspacy_sectionizer"])
                        print("[TEMPORAL] Loaded spaCy medium model (en_core_web_md)")
                    except Exception as e2:
                        if isinstance(e2, TypeError):
                            print(f"[TEMPORAL] Model loading error (likely medspacy conflict): {type(e2).__name__}")
                            print("[TEMPORAL] Using pattern-based only - system will still work accurately")
                            self.nlp_model = None
                            return
                        try:
                            self.nlp_model = spacy.load("en_core_web_sm", exclude=["medspacy_pyrush", "medspacy_sectionizer"])
                            print("[TEMPORAL] Loaded spaCy small model (en_core_web_sm)")
                        except Exception:
                            try:
                                # Try transformer model last (most likely to have medspacy conflicts)
                                self.nlp_model = spacy.load("en_core_web_trf", exclude=["medspacy_pyrush", "medspacy_sectionizer"])
                                print("[TEMPORAL] Loaded spaCy transformer model (en_core_web_trf)")
                            except Exception:
                                print("[TEMPORAL] Warning: No spaCy models available. Using pattern-based only.")
                                self.nlp_model = None
                                return
        except ImportError:
            print("[TEMPORAL] Warning: spaCy not installed. Using pattern-based only.")
            self.nlp_model = None
    
    def extract_pattern_based(self, text: str, keyword: str) -> TemporalResult:
        """
        Extract temporal information using pattern matching.
        
        Args:
            text: Clinical text
            keyword: Keyword/condition to check
            
        Returns:
            TemporalResult
        """
        text_lower = text.lower()
        keyword_lower = keyword.lower()
        
        # Find keyword position
        keyword_pos = text_lower.find(keyword_lower)
        if keyword_pos == -1:
            return TemporalResult(
                temporal_type=TemporalType.UNKNOWN,
                confidence=0.0,
                method="pattern"
            )
        
        # Extract context window around keyword
        words = text.split()
        keyword_index = -1
        for i, word in enumerate(words):
            if keyword_lower in word.lower():
                keyword_index = i
                break
        
        if keyword_index == -1:
            return TemporalResult(
                temporal_type=TemporalType.UNKNOWN,
                confidence=0.0,
                method="pattern"
            )
        
        # Get context window (±window_size words before keyword)
        start = max(0, keyword_index - self.window_size)
        end = min(len(words), keyword_index + 1)
        context_before = ' '.join(words[start:end])
        context_before_lower = context_before.lower()
        
        # Check for history patterns before keyword
        for i, pattern in enumerate(self.history_compiled):
            if pattern.search(context_before_lower):
                # Check if pattern appears before keyword
                match = pattern.search(context_before_lower)
                if match:
                    match_end = match.end()
                    keyword_pos_in_context = context_before_lower.find(keyword_lower)
                    if keyword_pos_in_context > match_end:
                        # Pattern appears before keyword - likely history
                        z_code = self._get_z_code(keyword)
                        return TemporalResult(
                            temporal_type=TemporalType.HISTORY,
                            confidence=0.9,
                            method="pattern",
                            matched_pattern=self.history_patterns[i],
                            context=context_before,
                            suggested_z_code=z_code
                        )
        
        # Check for current patterns
        for i, pattern in enumerate(self.current_compiled):
            if pattern.search(context_before_lower):
                match = pattern.search(context_before_lower)
                if match:
                    match_end = match.end()
                    keyword_pos_in_context = context_before_lower.find(keyword_lower)
                    if keyword_pos_in_context > match_end:
                        return TemporalResult(
                            temporal_type=TemporalType.CURRENT,
                            confidence=0.9,
                            method="pattern",
                            matched_pattern=self.current_patterns[i],
                            context=context_before
                        )
        
        # Check full text for temporal markers
        # If "history of" appears before keyword in full text
        for i, pattern in enumerate(self.history_compiled):
            match = pattern.search(text_lower)
            if match:
                match_end = match.end()
                keyword_pos_full = text_lower.find(keyword_lower)
                if keyword_pos_full != -1 and keyword_pos_full > match_end:
                    z_code = self._get_z_code(keyword)
                    return TemporalResult(
                        temporal_type=TemporalType.HISTORY,
                        confidence=0.85,
                        method="pattern",
                        matched_pattern=self.history_patterns[i],
                        context=text,
                        suggested_z_code=z_code
                    )
        
        # Default to current if no temporal markers found
        # (Most conditions mentioned are current unless explicitly stated as history)
        return TemporalResult(
            temporal_type=TemporalType.CURRENT,
            confidence=0.5,  # Low confidence - no explicit temporal marker
            method="pattern",
            context=context_before
        )
    
    def extract_nlp_based(self, text: str, keyword: str) -> Optional[TemporalResult]:
        """
        Extract temporal information using NLP.
        
        Args:
            text: Clinical text
            keyword: Keyword/condition to check
            
        Returns:
            TemporalResult or None if NLP not available
        """
        if self.nlp_model is None:
            return None
        
        try:
            doc = self.nlp_model(text)
            
            # Look for temporal relations using dependency parsing
            # This is a simplified approach - full implementation would use
            # temporal relation extraction models
            
            # Check for past tense verbs near keyword
            keyword_lower = keyword.lower()
            for token in doc:
                if keyword_lower in token.text.lower():
                    # Check if verb is past tense
                    for child in token.children:
                        if child.pos_ == "VERB" and child.tag_ in ["VBD", "VBN"]:  # Past tense
                            # Check for temporal markers
                            for ancestor in token.ancestors:
                                if any(pattern.search(ancestor.text.lower()) for pattern in self.history_compiled):
                                    z_code = self._get_z_code(keyword)
                                    return TemporalResult(
                                        temporal_type=TemporalType.HISTORY,
                                        confidence=0.85,
                                        method="nlp",
                                        context=token.sent.text,
                                        suggested_z_code=z_code
                                    )
            
            # Default to current
            return TemporalResult(
                temporal_type=TemporalType.CURRENT,
                confidence=0.6,
                method="nlp"
            )
            
        except Exception as e:
            print(f"[TEMPORAL] Error in NLP extraction: {e}")
            return None
    
    def _get_z_code(self, keyword: str) -> Optional[str]:
        """
        Get appropriate Z code for history of condition.
        
        Args:
            keyword: Condition keyword
            
        Returns:
            Z code string or None if not mapped
        """
        keyword_lower = keyword.lower()
        
        # Direct match
        if keyword_lower in self.z_code_mappings:
            return self.z_code_mappings[keyword_lower]
        
        # Partial match
        for condition, z_code in self.z_code_mappings.items():
            if condition in keyword_lower or keyword_lower in condition:
                return z_code
        
        # Default Z code for personal history (unspecified)
        return "Z86.9"  # Personal history of other specified diseases
    
    def extract(self, text: str, keyword: str) -> TemporalResult:
        """
        Extract temporal information using best available method.
        
        Args:
            text: Clinical text
            keyword: Keyword/condition to check
            
        Returns:
            TemporalResult
        """
        # Try NLP first if available
        if self.nlp_model is not None:
            nlp_result = self.extract_nlp_based(text, keyword)
            if nlp_result is not None and nlp_result.confidence > AuditorConfig.TEMPORAL_CONFIDENCE_THRESHOLD:
                return nlp_result
        
        # Fall back to pattern-based
        return self.extract_pattern_based(text, keyword)
    
    def should_use_z_code(self, text: str, keyword: str) -> Tuple[bool, Optional[str]]:
        """
        Determine if Z code should be used instead of primary diagnosis code.
        
        Args:
            text: Clinical text
            keyword: Condition keyword
            
        Returns:
            Tuple of (should_use_z_code, z_code)
        """
        result = self.extract(text, keyword)
        
        if result.temporal_type == TemporalType.HISTORY:
            return True, result.suggested_z_code
        else:
            return False, None


# Example usage and testing
if __name__ == "__main__":
    extractor = TemporalExtractor(use_nlp=False)
    
    # Test cases
    test_cases = [
        ("Patient has diabetes mellitus.", "diabetes", TemporalType.CURRENT),
        ("History of diabetes mellitus.", "diabetes", TemporalType.HISTORY),
        ("Patient with history of heart failure.", "heart failure", TemporalType.HISTORY),
        ("Current diagnosis: hypertension.", "hypertension", TemporalType.CURRENT),
        ("Patient was diagnosed with asthma 5 years ago.", "asthma", TemporalType.HISTORY),
        ("Admission for pneumonia.", "pneumonia", TemporalType.CURRENT),
        ("H/o diabetes. Currently on insulin.", "diabetes", TemporalType.HISTORY),
        ("Patient presents with chest pain.", "chest pain", TemporalType.CURRENT),
    ]
    
    print("Testing Temporal Extractor:")
    print("=" * 60)
    
    for text, keyword, expected_type in test_cases:
        result = extractor.extract(text, keyword)
        status = "✅" if result.temporal_type == expected_type else "❌"
        print(f"{status} Text: '{text}'")
        print(f"   Keyword: '{keyword}'")
        print(f"   Temporal: {result.temporal_type.value} (expected: {expected_type.value})")
        print(f"   Confidence: {result.confidence:.2f}, Method: {result.method}")
        if result.suggested_z_code:
            print(f"   Suggested Z-code: {result.suggested_z_code}")
        print()
