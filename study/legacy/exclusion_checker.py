"""
Exclusion Checker: Enhanced Evidence Verification Component

Enforces exclusion rules from the knowledge base to prevent conflicting codes.
For example, prevents coding Type 2 diabetes (E11.9) when Type 1 diabetes (E10) is present.
"""

import re
from typing import List, Dict, Set, Optional, Tuple
from dataclasses import dataclass


@dataclass
class ExclusionResult:
    """Result of exclusion rule checking."""
    is_excluded: bool
    reason: Optional[str] = None
    conflicting_codes: List[str] = None
    rule_matched: Optional[str] = None


class ExclusionChecker:
    """
    Checks exclusion rules to prevent conflicting code assignments.
    
    Exclusion rules are defined in the knowledge base and specify
    conditions under which a code should not be assigned.
    """
    
    def __init__(self, rules_db: Dict[str, Dict] = None):
        """
        Initialize exclusion checker.
        
        Args:
            rules_db: Dictionary mapping ICD-10 codes to their rule entries
                     Format: {code: {"rules": [...], "description": "...", ...}}
        """
        self.rules_db = rules_db or {}
        self.exclusion_cache = {}  # Cache parsed exclusion rules
    
    def _parse_exclusion_rule(self, rule: str) -> Optional[Dict]:
        """
        Parse an exclusion rule string into structured format.
        
        Rule formats:
        - "Exclude if Type 1 (E10)" -> {"exclude_if": ["E10"], "condition": "Type 1"}
        - "Exclude if E10 or E11" -> {"exclude_if": ["E10", "E11"]}
        - "Exclude if diabetes" -> {"exclude_if_keywords": ["diabetes"]}
        
        Args:
            rule: Exclusion rule string
            
        Returns:
            Parsed rule dictionary or None if invalid
        """
        rule = rule.strip()
        if not rule or not rule.lower().startswith("exclude"):
            return None
        
        parsed = {
            "exclude_if": [],
            "exclude_if_keywords": [],
            "condition": None
        }
        
        # Pattern 1: "Exclude if Type 1 (E10)"
        match = re.search(r'exclude\s+if\s+([^(]+)\s*\(([A-Z0-9.]+)\)', rule, re.IGNORECASE)
        if match:
            parsed["condition"] = match.group(1).strip()
            parsed["exclude_if"].append(match.group(2).strip())
            return parsed
        
        # Pattern 2: "Exclude if E10 or E11" or "Exclude if E10, E11"
        match = re.search(r'exclude\s+if\s+([A-Z0-9.\s,or]+)', rule, re.IGNORECASE)
        if match:
            codes_str = match.group(1)
            # Extract ICD-10 codes (format: E10, E11.9, etc.)
            codes = re.findall(r'[A-Z][0-9]{2}(?:\.[0-9A-Z]+)?', codes_str)
            parsed["exclude_if"] = codes
            return parsed
        
        # Pattern 3: "Exclude if [keyword]"
        match = re.search(r'exclude\s+if\s+(.+)', rule, re.IGNORECASE)
        if match:
            condition = match.group(1).strip()
            # Check if it's a keyword or code
            if re.match(r'^[A-Z][0-9]', condition):
                # It's a code
                parsed["exclude_if"].append(condition)
            else:
                # It's a keyword
                parsed["exclude_if_keywords"].append(condition.lower())
            return parsed
        
        return None
    
    def _load_exclusion_rules(self):
        """Load and parse all exclusion rules from knowledge base."""
        if not self.rules_db:
            return
        
        for code, rule_entry in self.rules_db.items():
            rules = rule_entry.get("rules", [])
            parsed_rules = []
            
            for rule in rules:
                if isinstance(rule, str) and "exclude" in rule.lower():
                    parsed = self._parse_exclusion_rule(rule)
                    if parsed:
                        parsed_rules.append(parsed)
            
            if parsed_rules:
                self.exclusion_cache[code] = parsed_rules
    
    def check_exclusion(
        self,
        candidate_code: str,
        other_codes: List[str],
        clinical_text: str = ""
    ) -> ExclusionResult:
        """
        Check if a candidate code should be excluded based on other codes.
        
        Args:
            candidate_code: Code to check for exclusion
            other_codes: List of other codes already assigned/being considered
            clinical_text: Clinical text (for keyword-based exclusions)
            
        Returns:
            ExclusionResult
        """
        # Load exclusion rules if not cached
        if not self.exclusion_cache and self.rules_db:
            self._load_exclusion_rules()
        
        # Get exclusion rules for candidate code
        exclusion_rules = self.exclusion_cache.get(candidate_code, [])
        
        if not exclusion_rules:
            # No exclusion rules for this code
            return ExclusionResult(
                is_excluded=False,
                reason=None
            )
        
        # Check each exclusion rule
        for rule in exclusion_rules:
            # Check code-based exclusions
            exclude_if_codes = rule.get("exclude_if", [])
            for exclude_code in exclude_if_codes:
                # Normalize code format (handle missing dots)
                exclude_code_normalized = self._normalize_code(exclude_code)
                
                for other_code in other_codes:
                    other_code_normalized = self._normalize_code(other_code)
                    
                    # Check exact match or parent code match
                    if (exclude_code_normalized == other_code_normalized or
                        self._is_parent_code(exclude_code_normalized, other_code_normalized) or
                        self._is_parent_code(other_code_normalized, exclude_code_normalized)):
                        
                        condition = rule.get("condition", exclude_code)
                        return ExclusionResult(
                            is_excluded=True,
                            reason=f"Excluded because {condition} ({exclude_code}) is present",
                            conflicting_codes=[exclude_code],
                            rule_matched=str(rule)
                        )
            
            # Check keyword-based exclusions
            exclude_if_keywords = rule.get("exclude_if_keywords", [])
            if exclude_if_keywords and clinical_text:
                text_lower = clinical_text.lower()
                for keyword in exclude_if_keywords:
                    if keyword in text_lower:
                        # Check if any of the other codes match this keyword
                        for other_code in other_codes:
                            if other_code in self.rules_db:
                                other_desc = self.rules_db[other_code].get("description", "").lower()
                                if keyword in other_desc:
                                    return ExclusionResult(
                                        is_excluded=True,
                                        reason=f"Excluded because '{keyword}' condition is present ({other_code})",
                                        conflicting_codes=[other_code],
                                        rule_matched=str(rule)
                                    )
        
        return ExclusionResult(
            is_excluded=False,
            reason=None
        )
    
    def _normalize_code(self, code: str) -> str:
        """
        Normalize ICD-10 code format.
        
        Handles:
        - Missing dots: "E119" -> "E11.9"
        - Extra spaces
        - Case variations
        
        Args:
            code: ICD-10 code string
            
        Returns:
            Normalized code string
        """
        if not code:
            return ""
        
        code = code.strip().upper()
        
        # Insert dot if missing (format: E119 -> E11.9)
        if len(code) > 3 and '.' not in code:
            code = code[:3] + '.' + code[3:]
        
        return code
    
    def _is_parent_code(self, code1: str, code2: str) -> bool:
        """
        Check if code1 is a parent of code2.
        
        Examples:
        - E11 is parent of E11.9
        - E11.9 is NOT parent of E11
        
        Args:
            code1: First code
            code2: Second code
            
        Returns:
            True if code1 is parent of code2
        """
        code1 = self._normalize_code(code1)
        code2 = self._normalize_code(code2)
        
        # If code1 has no dot and code2 starts with code1
        if '.' not in code1 and '.' in code2:
            return code2.startswith(code1 + '.')
        
        return False
    
    def check_all_codes(self, codes: List[str], clinical_text: str = "") -> List[ExclusionResult]:
        """
        Check exclusion rules for all codes, considering conflicts between them.
        
        Args:
            codes: List of candidate codes
            clinical_text: Clinical text (for keyword-based exclusions)
            
        Returns:
            List of ExclusionResult for each code
        """
        results = []
        
        for i, code in enumerate(codes):
            # Check against all other codes
            other_codes = [c for j, c in enumerate(codes) if j != i]
            result = self.check_exclusion(code, other_codes, clinical_text)
            results.append(result)
        
        return results
    
    def filter_excluded_codes(
        self,
        codes: List[str],
        clinical_text: str = ""
    ) -> Tuple[List[str], List[str]]:
        """
        Filter out codes that should be excluded.
        
        Args:
            codes: List of candidate codes
            clinical_text: Clinical text
            
        Returns:
            Tuple of (accepted_codes, excluded_codes)
        """
        results = self.check_all_codes(codes, clinical_text)
        
        accepted = []
        excluded = []
        
        for code, result in zip(codes, results):
            if result.is_excluded:
                excluded.append(code)
            else:
                accepted.append(code)
        
        return accepted, excluded


# Example usage and testing
if __name__ == "__main__":
    # Sample knowledge base with exclusion rules
    sample_rules_db = {
        "E11.9": {
            "code": "E11.9",
            "description": "Type 2 diabetes mellitus without complications",
            "rules": [
                "Exclude if Type 1 (E10)",
                "Exclude if E10.9"
            ]
        },
        "E10": {
            "code": "E10",
            "description": "Type 1 diabetes mellitus",
            "rules": []
        },
        "E10.9": {
            "code": "E10.9",
            "description": "Type 1 diabetes mellitus without complications",
            "rules": []
        },
        "I10": {
            "code": "I10",
            "description": "Essential (primary) hypertension",
            "rules": [
                "Exclude if secondary hypertension"
            ]
        }
    }
    
    checker = ExclusionChecker(rules_db=sample_rules_db)
    
    # Test cases
    test_cases = [
        {
            "candidate": "E11.9",
            "other_codes": ["E10"],
            "expected_excluded": True,
            "description": "Type 2 diabetes excluded when Type 1 present"
        },
        {
            "candidate": "E11.9",
            "other_codes": ["E10.9"],
            "expected_excluded": True,
            "description": "Type 2 diabetes excluded when Type 1.9 present"
        },
        {
            "candidate": "E11.9",
            "other_codes": ["I10"],
            "expected_excluded": False,
            "description": "Type 2 diabetes not excluded when only hypertension present"
        },
        {
            "candidate": "E10",
            "other_codes": ["E11.9"],
            "expected_excluded": False,
            "description": "Type 1 diabetes not excluded (no rule for it)"
        },
    ]
    
    print("Testing Exclusion Checker:")
    print("=" * 60)
    
    for test in test_cases:
        result = checker.check_exclusion(
            test["candidate"],
            test["other_codes"]
        )
        
        status = "✅" if result.is_excluded == test["expected_excluded"] else "❌"
        print(f"{status} {test['description']}")
        print(f"   Candidate: {test['candidate']}, Other codes: {test['other_codes']}")
        print(f"   Excluded: {result.is_excluded} (expected: {test['expected_excluded']})")
        if result.reason:
            print(f"   Reason: {result.reason}")
        print()
    
    # Test filtering
    print("Testing Code Filtering:")
    print("=" * 60)
    codes = ["E11.9", "E10", "I10"]
    accepted, excluded = checker.filter_excluded_codes(codes)
    print(f"Input codes: {codes}")
    print(f"Accepted: {accepted}")
    print(f"Excluded: {excluded}")
