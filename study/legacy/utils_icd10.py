"""
Utilities for loading and working with ICD-10-CM codes from official sources.
"""

import os
from typing import Dict, Optional


def load_icd10_descriptions(file_path="ICD-10-CM-v28/icd10cm-codes-2026.txt") -> Dict[str, str]:
    """
    Load ICD-10-CM code descriptions from official CMS file.
    
    Format: Code (with spaces/padding) + Description
    Example: "A000    Cholera due to Vibrio cholerae 01, biovar cholerae"
    
    Args:
        file_path: Path to icd10cm-codes file
        
    Returns:
        Dictionary mapping code (normalized) to description
    """
    mapping = {}
    
    if not os.path.exists(file_path):
        print(f"[ICD10 Utils] Warning: ICD-10-CM file not found at {file_path}")
        return mapping
    
    try:
        with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                
                # Find where description starts (after code and whitespace)
                # Code is typically first 7 characters (with spaces)
                # But codes can be 3-7 characters, so we need to find the split
                
                # Try to find the split: code ends when we hit a letter after digits
                # or when we have significant whitespace
                parts = line.split(None, 1)  # Split on whitespace, max 1 split
                if len(parts) == 2:
                    code_raw, description = parts
                    # Normalize code: remove spaces, uppercase
                    code = code_raw.strip().upper()
                    if code and description:
                        mapping[code] = description
        print(f"[ICD10 Utils] Loaded {len(mapping)} ICD-10-CM descriptions.")
    except Exception as e:
        print(f"[ICD10 Utils] Error loading ICD-10-CM file: {e}")
    
    return mapping


def get_icd10_description(code: str, icd10_mapping: Dict[str, str]) -> Optional[str]:
    """
    Get official ICD-10-CM description for a code.
    
    Args:
        code: ICD-10 code (e.g., "I10", "E11.9")
        icd10_mapping: Dictionary from load_icd10_descriptions()
        
    Returns:
        Official description or None if not found
    """
    if not code:
        return None
    
    # Normalize code: remove dots, uppercase
    code_norm = code.replace('.', '').upper()
    
    # Try exact match
    if code_norm in icd10_mapping:
        return icd10_mapping[code_norm]
    
    # Try with dot (if code doesn't have one)
    if '.' not in code:
        # Try adding dot after 3rd character
        if len(code) > 3:
            code_with_dot = code[:3] + '.' + code[3:]
            code_norm_dot = code_with_dot.replace('.', '').upper()
            if code_norm_dot in icd10_mapping:
                return icd10_mapping[code_norm_dot]
    
    return None


def validate_icd10_code(code: str, icd10_mapping: Dict[str, str]) -> bool:
    """
    Check if an ICD-10 code exists in the official ICD-10-CM list.
    
    Args:
        code: ICD-10 code to validate
        icd10_mapping: Dictionary from load_icd10_descriptions()
        
    Returns:
        True if code exists in official list
    """
    return get_icd10_description(code, icd10_mapping) is not None

