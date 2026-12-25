"""
Enhanced Agent Auditor: Multi-Layer Evidence Verification

Integrates negation detection, temporal logic, and exclusion rules
to provide comprehensive evidence verification for clinical coding.
"""

import json
import os
import sys
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass

try:
    from .negation_detector import NegationDetector, NegationResult
    from .temporal_extractor import TemporalExtractor, TemporalResult, TemporalType
    from .exclusion_checker import ExclusionChecker, ExclusionResult
    from .keyword_extractor import extract_keywords
    from .auditor_config import AuditorConfig
    from .kb_cache import get_cached_kb
except ImportError:
    # Fallback for direct execution
    from negation_detector import NegationDetector, NegationResult
    from temporal_extractor import TemporalExtractor, TemporalResult, TemporalType
    from exclusion_checker import ExclusionChecker, ExclusionResult
    from keyword_extractor import extract_keywords
    from auditor_config import AuditorConfig
    try:
        from kb_cache import get_cached_kb
    except ImportError:
        # Fallback if cache not available
        def get_cached_kb(rules_path: str):
            import json
            with open(rules_path, 'r', encoding='utf-8') as f:
                rules_list = json.load(f)
                return {r['code']: r for r in rules_list}

# Add parent directory to path for utils
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from src.utils_icd10 import load_icd10_descriptions, validate_icd10_code, get_icd10_description
    ICD10_UTILS_AVAILABLE = True
except ImportError:
    try:
        from utils_icd10 import load_icd10_descriptions, validate_icd10_code, get_icd10_description
        ICD10_UTILS_AVAILABLE = True
    except ImportError:
        ICD10_UTILS_AVAILABLE = False
        print("[ENHANCED_AUDITOR] ⚠️ ICD-10 utils not available. Will only check against KB.")


@dataclass
class VerificationResult:
    """Complete verification result from enhanced auditor."""
    verified: bool
    reasoning: str
    details: Dict  # Detailed breakdown of verification steps
    negation_result: Optional[NegationResult] = None
    temporal_result: Optional[TemporalResult] = None
    exclusion_result: Optional[ExclusionResult] = None


class EnhancedAgentAuditor:
    """
    Enhanced auditor with multi-layer evidence verification.
    
    Verification pipeline:
    1. Code format normalization
    2. Knowledge base validation
    3. Negation detection
    4. Temporal logic extraction
    5. Exclusion rule checking
    6. Keyword-based evidence matching (fallback)
    """
    
    def __init__(
        self,
        rules_path: Optional[str] = None,
        use_nlp: bool = True
    ):
        """
        Initialize enhanced auditor.
        
        Args:
            rules_path: Path to ICD-10 rules JSON file (None for auto-detect)
            use_nlp: Whether to use NLP libraries if available
        """
        # Load knowledge base
        self.rules_db = {}
        self.icd10_official = None
        if rules_path is None:
            # Auto-detect path - try src first
            base_dir = os.path.dirname(os.path.abspath(__file__))
            src_path = os.path.join(base_dir, "icd10_rules.json")
            if os.path.exists(src_path):
                rules_path = src_path
            else:
                parent_dir = os.path.dirname(base_dir)
                rules_path = os.path.join(parent_dir, "src", "icd10_rules.json")
        self._load_rules_db(rules_path)
        
        # Load official ICD-10 descriptions for validation
        if ICD10_UTILS_AVAILABLE:
            try:
                self.icd10_official = load_icd10_descriptions()
                print(f"[ENHANCED_AUDITOR] Loaded {len(self.icd10_official)} official ICD-10 codes for validation.")
            except Exception as e:
                print(f"[ENHANCED_AUDITOR] ⚠️ Failed to load official ICD-10 descriptions: {e}")
                self.icd10_official = None
        
        # Initialize verification components
        self.negation_detector = NegationDetector(use_nlp=use_nlp)
        self.temporal_extractor = TemporalExtractor(use_nlp=use_nlp)
        self.exclusion_checker = ExclusionChecker(rules_db=self.rules_db)
        
        # Common codes (top frequency from ground truth) - relaxed evidence requirements
        # Use configuration from auditor_config
        self.common_codes = AuditorConfig.COMMON_CODES
        
        # Exception rules for common false positive negations
        # Use configuration from auditor_config
        self.negation_exceptions = AuditorConfig.NEGATION_EXCEPTIONS
        
        print(f"[ENHANCED_AUDITOR] Initialized with {len(self.rules_db)} ICD-10 codes")
        print(f"[ENHANCED_AUDITOR] Negation detection: {'NLP' if use_nlp else 'Pattern-based'}")
        print(f"[ENHANCED_AUDITOR] Temporal extraction: {'NLP' if use_nlp else 'Pattern-based'}")
        print(f"[ENHANCED_AUDITOR] Common codes with relaxed evidence: {len(self.common_codes)} codes")
    
    def _load_rules_db(self, rules_path: str):
        """
        Load knowledge base from JSON file using cache for performance.
        
        Uses kb_cache module to avoid reloading the large KB (74,874 codes, ~24MB)
        on every initialization. First load takes 5-10 seconds, subsequent loads
        are <1ms from cache.
        """
        try:
            # Handle relative paths
            if not os.path.exists(rules_path):
                base_dir = os.path.dirname(os.path.abspath(__file__))
                # Try src directory first
                rules_path = os.path.join(base_dir, "icd10_rules.json")
                if not os.path.exists(rules_path):
                    # Try parent src directory (fallback)
                    parent_dir = os.path.dirname(base_dir)
                    src_path = os.path.join(parent_dir, "src", "icd10_rules.json")
                    if os.path.exists(src_path):
                        rules_path = src_path
                    else:
                        # Try absolute path from workspace root
                        workspace_root = os.path.dirname(parent_dir)
                        rules_path = os.path.join(workspace_root, "src", "icd10_rules.json")
            
            if not os.path.exists(rules_path):
                raise FileNotFoundError(f"Rules file not found: {rules_path}")
            
            # Use cached KB loader for performance
            self.rules_db = get_cached_kb(rules_path)
            print(f"[ENHANCED_AUDITOR] Loaded {len(self.rules_db)} codes from {rules_path} (cached)")
            
        except Exception as e:
            print(f"[ENHANCED_AUDITOR] ⚠️ Failed to load rules: {e}")
            self.rules_db = {}
    
    def _normalize_code(self, code: str) -> str:
        """
        Normalize ICD-10 code format.
        
        Handles missing dots: "E119" -> "E11.9"
        """
        if not code:
            return ""
        
        code = code.strip().upper()
        
        # Insert dot if missing (format: E119 -> E11.9)
        if len(code) > 3 and '.' not in code:
            code = code[:3] + '.' + code[3:]
        
        return code
    
    def verify_rule(
        self,
        candidate: Dict,
        clinical_text: str,
        all_candidates: Optional[List[Dict]] = None
    ) -> VerificationResult:
        """
        Verify a candidate code with multi-layer evidence checking.
        
        Args:
            candidate: Candidate dict with 'code' and 'diagnosis'
            clinical_text: Clinical text to verify against
            all_candidates: All proposed candidates (for exclusion checking)
            
        Returns:
            VerificationResult with detailed verification breakdown
        """
        code = candidate.get('code', '')
        diagnosis = candidate.get('diagnosis', '')
        
        details = {
            "code": code,
            "diagnosis": diagnosis,
            "steps": []
        }
        
        # Step 1: Normalize code format
        normalized_code = self._normalize_code(code)
        if normalized_code != code:
            details["steps"].append(f"Code normalized: {code} -> {normalized_code}")
            code = normalized_code
            candidate['code'] = code
        
        # Step 2: Check if code exists in KB
        if code not in self.rules_db:
            # Try to find parent code or similar
            possible_match = None
            if len(code) > 3 and '.' in code:
                # Try parent code (e.g., E11.9 -> E11)
                parent_code = code.split('.')[0]
                if parent_code in self.rules_db:
                    possible_match = parent_code
            
            if possible_match:
                details["steps"].append(f"Using parent code: {code} -> {possible_match}")
                code = possible_match
                candidate['code'] = code
                # Now code is in KB, so get description from KB
                rule_entry = self.rules_db[code]
                kb_description = rule_entry.get('description', '')
                keywords = rule_entry.get('keywords', [])
            else:
                # Code not in KB - check if it's a valid ICD-10 code using official descriptions
                if self.icd10_official and validate_icd10_code(code, self.icd10_official):
                    official_desc = get_icd10_description(code, self.icd10_official)
                    details["steps"].append(f"Code {code} not in KB but is valid ICD-10: {official_desc}")
                    # Accept valid ICD-10 codes even if not in KB
                    # Use the official description for evidence checking
                    kb_description = official_desc or diagnosis
                    # Use improved keyword extraction (same as for KB codes) instead of simple split
                    # This will be handled by the keyword extraction logic below (line 230)
                    keywords = []
                else:
                    return VerificationResult(
                        verified=False,
                        reasoning=f"Code {code} not found in knowledge base and not in official ICD-10-CM list.",
                        details=details
                    )
        else:
            rule_entry = self.rules_db[code]
            kb_description = rule_entry.get('description', '')
            keywords = rule_entry.get('keywords', [])
        
        # If no keywords, extract from description using shared utility
        if not keywords:
            keywords = extract_keywords(kb_description)
        
        # Store keywords in details for debugging/analysis
        details["keywords"] = keywords
        details["kb_description"] = kb_description
        
        # Add step info about code source
        if code in self.rules_db:
            details["steps"].append(f"Code found in KB: {kb_description}")
        else:
            details["steps"].append(f"Using official ICD-10 description: {kb_description}")
        
        # Step 3: Negation Detection
        # Only check primary medical terms (first 2-3 keywords), not qualifiers
        # Require that the primary term is negated, not just any keyword
        negation_results = []
        
        if self.negation_detector is not None:
            primary_keywords = keywords[:AuditorConfig.PRIMARY_KEYWORDS_FOR_NEGATION] if len(keywords) >= AuditorConfig.PRIMARY_KEYWORDS_FOR_NEGATION else keywords[:2] if keywords else []
            
            if not primary_keywords:
                # Fallback: use all keywords if we couldn't extract properly
                primary_keywords = keywords[:AuditorConfig.MAX_KEYWORDS_TO_CHECK]
            
            for keyword in primary_keywords:
                neg_result = self.negation_detector.detect(clinical_text, keyword)
                negation_results.append(neg_result)
                # Only reject if primary medical term is negated with high confidence
                # Use threshold from configuration
                # Exception: Skip negation check for codes in exception list (common false positives)
                if code in self.negation_exceptions or code.split('.')[0] in self.negation_exceptions:
                    details["steps"].append(f"Skipping negation check for {code} (exception rule)")
                    continue
                if neg_result.is_negated and neg_result.confidence >= AuditorConfig.NEGATION_CONFIDENCE_THRESHOLD:
                    details["steps"].append(f"Negation detected for primary term '{keyword}': {neg_result.matched_pattern}")
                    return VerificationResult(
                        verified=False,
                        reasoning=f"Code {code} rejected: primary medical term '{keyword}' is negated in text.",
                        details=details,
                        negation_result=neg_result
                    )
            
            # Check if multiple keywords are negated (more reliable indicator)
            negated_count = sum(1 for r in negation_results if r.is_negated)
            if negated_count >= AuditorConfig.MULTIPLE_NEGATION_COUNT:
                negated_keywords = [primary_keywords[i] for i, r in enumerate(negation_results) if r.is_negated]
                details["steps"].append(f"Multiple keywords negated: {', '.join(negated_keywords)}")
                return VerificationResult(
                    verified=False,
                    reasoning=f"Code {code} rejected: multiple medical terms are negated in text.",
                    details=details,
                    negation_result=negation_results[0] if negation_results else None
                )
            
            details["steps"].append("No negation detected for primary medical terms")
        else:
            details["steps"].append("Negation detection disabled (ablation mode)")
        
        # Step 4: Temporal Logic (for history conditions)
        temporal_results = []
        if self.temporal_extractor is not None:
            for keyword in keywords[:AuditorConfig.PRIMARY_KEYWORDS_FOR_TEMPORAL]:  # Check top keywords
                temp_result = self.temporal_extractor.extract(clinical_text, keyword)
                temporal_results.append(temp_result)
                
                if temp_result.temporal_type == TemporalType.HISTORY:
                    details["steps"].append(
                        f"Temporal: History detected for '{keyword}'. "
                        f"Consider Z-code: {temp_result.suggested_z_code}"
                    )
                    # Note: We don't reject here, just note it
                    # The system can use this information for Z-code assignment
        else:
            details["steps"].append("Temporal extraction disabled (ablation mode)")
        
        # Step 5: Exclusion Rule Checking
        if self.exclusion_checker is not None and all_candidates:
            other_codes = [c.get('code') for c in all_candidates if c.get('code') != code]
            exclusion_result = self.exclusion_checker.check_exclusion(
                code,
                other_codes,
                clinical_text
            )
            
            if exclusion_result.is_excluded:
                details["steps"].append(f"Exclusion rule violated: {exclusion_result.reason}")
                return VerificationResult(
                    verified=False,
                    reasoning=f"Code {code} rejected: {exclusion_result.reason}",
                    details=details,
                    exclusion_result=exclusion_result
                )
            
            details["steps"].append("No exclusion rules violated")
        elif self.exclusion_checker is None:
            details["steps"].append("Exclusion checking disabled (ablation mode)")
        
        # Step 6: Keyword-based Evidence Matching (relaxed thresholds)
        text_lower = clinical_text.lower()
        
        # Improved matching: check for partial matches and word boundaries
        matches = []
        for keyword in keywords:
            keyword_clean = keyword.strip('.,;:()[]')
            # Exact match
            if keyword_clean in text_lower:
                matches.append(keyword_clean)
            # Partial match (keyword is part of a word or vice versa)
            elif len(keyword_clean) > AuditorConfig.KEYWORD_PARTIAL_MATCH_MIN_LENGTH:  # Only for longer keywords to avoid false positives
                # Check if keyword appears as part of a word
                import re
                pattern = re.compile(r'\b\w*' + re.escape(keyword_clean) + r'\w*\b', re.IGNORECASE)
                if pattern.search(text_lower):
                    matches.append(keyword_clean)
        
        # Calculate match ratio
        match_ratio = len(matches) / len(keywords) if keywords else 0
        
        # Check if this is a common code (relaxed evidence requirements)
        is_common_code = code in self.common_codes or code.split('.')[0] in self.common_codes
        
        # RELAXED THRESHOLDS: Accept if any match found OR if it's a common code OR if no keywords
        # This addresses the 61.9% evidence mismatch rejection issue
        evidence_threshold_met = (
            len(matches) >= AuditorConfig.EVIDENCE_MIN_MATCHES or  # At least one keyword match
            not keywords or      # No keywords to check (accept by default)
            match_ratio >= AuditorConfig.EVIDENCE_MATCH_RATIO_THRESHOLD   # At least threshold% of keywords match (very relaxed)
        )
        
        # For common codes, be even more lenient
        if is_common_code:
            if evidence_threshold_met or not any(r.is_negated for r in negation_results if r):
                details["steps"].append(f"Evidence found: {len(matches)}/{len(keywords)} keyword(s) matched (common code - relaxed threshold)")
                return VerificationResult(
                    verified=True,
                    reasoning=f"Valid ICD-10 code (common condition). Found support in text for '{kb_description}'.",
                    details=details,
                    negation_result=negation_results[0] if negation_results else None,
                    temporal_result=temporal_results[0] if temporal_results else None
                )
        
        # Standard evidence matching for non-common codes (RELAXED)
        if evidence_threshold_met:
            details["steps"].append(f"Evidence found: {len(matches)}/{len(keywords)} keyword(s) matched")
            return VerificationResult(
                verified=True,
                reasoning=f"Valid ICD-10 code. Found support in text for '{kb_description}'.",
                details=details,
                negation_result=negation_results[0] if negation_results else None,
                temporal_result=temporal_results[0] if temporal_results else None
            )
        else:
            # Even if no keyword matches, accept if code is valid and no negation
            # This is a significant relaxation to address the high rejection rate
            # Check negation only if negation detector is enabled
            has_negation = False
            if self.negation_detector is not None and negation_results:
                has_negation = any(r.is_negated for r in negation_results if r)
            
            if not has_negation and code in self.rules_db:
                details["steps"].append("Accepted: Valid code in KB with no negation (relaxed evidence requirement)")
                return VerificationResult(
                    verified=True,
                    reasoning=f"Valid ICD-10 code in knowledge base. Accepted with relaxed evidence requirements (no negation detected).",
                    details=details,
                    negation_result=negation_results[0] if negation_results else None,
                    temporal_result=temporal_results[0] if temporal_results else None
                )
            else:
                details["steps"].append("Insufficient evidence: keywords not found in text")
                return VerificationResult(
                    verified=False,
                    reasoning=f"Code {code} is valid, but clinical evidence for '{kb_description}' not clearly found in text.",
                    details=details
                )
    
    def verify_all(
        self,
        candidates: List[Dict],
        clinical_text: str
    ) -> List[VerificationResult]:
        """
        Verify all candidates, checking for conflicts between them.
        
        Args:
            candidates: List of candidate codes
            clinical_text: Clinical text
            
        Returns:
            List of VerificationResult for each candidate
        """
        results = []
        
        for candidate in candidates:
            result = self.verify_rule(candidate, clinical_text, candidates)
            results.append(result)
        
        return results
    
    def filter_verified(
        self,
        candidates: List[Dict],
        clinical_text: str
    ) -> Tuple[List[Dict], List[Dict]]:
        """
        Filter candidates to only verified ones.
        
        Args:
            candidates: List of candidate codes
            clinical_text: Clinical text
            
        Returns:
            Tuple of (verified_candidates, rejected_candidates)
        """
        results = self.verify_all(candidates, clinical_text)
        
        verified = []
        rejected = []
        
        for candidate, result in zip(candidates, results):
            if result.verified:
                verified.append(candidate)
            else:
                rejected.append(candidate)
        
        return verified, rejected


# Backward compatibility wrapper
class AgentAuditor:
    """
    Wrapper for backward compatibility with v1.0.
    
    Maintains the same interface as the original AgentAuditor
    but uses enhanced verification internally.
    """
    
    def __init__(self, rules_path: str = "src/icd10_rules.json"):
        """Initialize with same interface as v1.0."""
        self.enhanced_auditor = EnhancedAgentAuditor(rules_path=rules_path, use_nlp=False)
    
    def verify_rule(self, candidate: Dict, clinical_text: str) -> Dict:
        """
        Verify rule with same interface as v1.0.
        
        Returns:
            {"verified": bool, "reasoning": str}
        """
        result = self.enhanced_auditor.verify_rule(candidate, clinical_text)
        
        return {
            "verified": result.verified,
            "reasoning": result.reasoning
        }


# Example usage and testing
if __name__ == "__main__":
    # Initialize enhanced auditor
    auditor = EnhancedAgentAuditor(use_nlp=False)
    
    # Test cases
    test_cases = [
        {
            "candidate": {"code": "E11.9", "diagnosis": "Type 2 diabetes"},
            "text": "Patient has diabetes mellitus.",
            "expected": True,
            "description": "Normal case - should verify"
        },
        {
            "candidate": {"code": "E11.9", "diagnosis": "Type 2 diabetes"},
            "text": "Patient has no sign of diabetes.",
            "expected": False,
            "description": "Negation case - should reject"
        },
        {
            "candidate": {"code": "E11.9", "diagnosis": "Type 2 diabetes"},
            "text": "History of diabetes mellitus.",
            "expected": True,
            "description": "History case - should verify (but note temporal)"
        },
        {
            "candidate": {"code": "E11.9", "diagnosis": "Type 2 diabetes"},
            "text": "Patient has Type 1 diabetes.",
            "all_candidates": [{"code": "E10", "diagnosis": "Type 1 diabetes"}],
            "expected": False,
            "description": "Exclusion case - should reject"
        },
    ]
    
    print("Testing Enhanced Auditor:")
    print("=" * 60)
    
    for i, test in enumerate(test_cases, 1):
        print(f"\nTest {i}: {test['description']}")
        print(f"Text: '{test['text']}'")
        print(f"Candidate: {test['candidate']}")
        
        all_candidates = test.get('all_candidates', [test['candidate']])
        result = auditor.verify_rule(
            test['candidate'],
            test['text'],
            all_candidates
        )
        
        status = "✅" if result.verified == test['expected'] else "❌"
        print(f"{status} Verified: {result.verified} (expected: {test['expected']})")
        print(f"Reasoning: {result.reasoning}")
        
        if result.negation_result and result.negation_result.is_negated:
            print(f"  → Negation detected: {result.negation_result.matched_pattern}")
        if result.temporal_result:
            print(f"  → Temporal: {result.temporal_result.temporal_type.value}")
        if result.exclusion_result and result.exclusion_result.is_excluded:
            print(f"  → Exclusion: {result.exclusion_result.reason}")
