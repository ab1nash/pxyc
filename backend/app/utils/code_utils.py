"""
Utility functions for handling medical codes in various formats
"""
from typing import List, Union, Optional


def extract_code_strings(codes: Optional[List]) -> List[str]:
    """
    Extract code strings from a list that may contain strings or objects
    
    Args:
        codes: List of codes, can be:
            - List[str]: ["90834", "90837"]
            - List[dict]: [{"code": "90834", "description": "Psychotherapy, 45 minutes"}]
            - Mixed list
            - None
    
    Returns:
        List of code strings
    
    Examples:
        >>> extract_code_strings(["90834", "90837"])
        ["90834", "90837"]
        
        >>> extract_code_strings([{"code": "90834", "description": "Psychotherapy"}])
        ["90834"]
        
        >>> extract_code_strings(None)
        []
    """
    if not codes:
        return []
    
    result = []
    for code in codes:
        if isinstance(code, dict):
            result.append(code.get("code", ""))
        elif isinstance(code, str):
            result.append(code)
    
    return [c for c in result if c]  # Filter out empty strings


def normalize_codes_to_objects(codes: Optional[List], default_description: str = "") -> List[dict]:
    """
    Normalize code list to object format with descriptions
    
    Args:
        codes: List of codes in any format
        default_description: Default description for codes without one
    
    Returns:
        List of code objects with 'code' and 'description' keys
    
    Examples:
        >>> normalize_codes_to_objects(["90834"])
        [{"code": "90834", "description": ""}]
        
        >>> normalize_codes_to_objects([{"code": "90834", "description": "Psychotherapy"}])
        [{"code": "90834", "description": "Psychotherapy"}]
    """
    if not codes:
        return []
    
    result = []
    for code in codes:
        if isinstance(code, dict):
            result.append({
                "code": code.get("code", ""),
                "description": code.get("description", default_description)
            })
        elif isinstance(code, str):
            result.append({
                "code": code,
                "description": default_description
            })
    
    return [c for c in result if c.get("code")]  # Filter out items without codes


def extract_first_code_string(codes: Optional[List]) -> Optional[str]:
    """
    Extract the first code string from a list
    
    Args:
        codes: List of codes in any format
    
    Returns:
        First code string or None
    
    Examples:
        >>> extract_first_code_string(["90834"])
        "90834"
        
        >>> extract_first_code_string([{"code": "90834", "description": "..."}])
        "90834"
        
        >>> extract_first_code_string([])
        None
    """
    code_strings = extract_code_strings(codes)
    return code_strings[0] if code_strings else None

