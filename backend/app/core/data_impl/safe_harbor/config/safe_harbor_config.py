"""
Safe Harbor Configuration
"""
import os
from typing import Dict, Optional


class SafeHarborConfig:
    """Configuration for Safe Harbor de-identification"""
    
    # Default transformation strategies per PHI type
    DEFAULT_TRANSFORMATIONS = {
        "PHONE": "REDACT",
        "FAX": "REDACT",
        "EMAIL": "REDACT",
        "SSN": "REDACT",
        "ACCOUNT_NUMBER": "REDACT",
        "LICENSE": "REDACT",
        "VEHICLE_ID": "REDACT",
        "DEVICE_ID": "REDACT",
        "URL": "REDACT",
        "IP_ADDRESS": "REDACT",
        "BIOMETRIC_REF": "REDACT",
        "PHOTO_REF": "REDACT",
        
        "DATE": "GENERALIZE",
        "AGE": "GENERALIZE",
        
        "PATIENT_NAME": "PSEUDONYMIZE",
        "CITY": "PSEUDONYMIZE",
        "COUNTY": "PSEUDONYMIZE",
        "ZIP": "PSEUDONYMIZE",
        "MRN": "PSEUDONYMIZE",
        "HEALTH_PLAN_ID": "PSEUDONYMIZE",
        
        "PROVIDER_NAME": "PASS_THROUGH",  # Only if in whitelist
    }
    
    def __init__(self, config_dict: Optional[Dict] = None):
        config = config_dict or {}
        
        # Pipeline settings
        self.enable_heuristics = config.get("enable_heuristics", True)
        self.enable_abbreviation_expansion = config.get("enable_abbreviation_expansion", False)
        
        # Transformation settings
        self.default_transformation = config.get("default_transformation", "PSEUDONYMIZE")
        self.transformation_overrides = {
            **self.DEFAULT_TRANSFORMATIONS,
            **config.get("transformation_overrides", {})
        }
        
        # Policy settings
        self.redact_provider_names = config.get("redact_provider_names", True)
        self.enable_cross_document_consistency = config.get("enable_cross_document_consistency", False)
        
        # Paths (will be set up later)
        self.gazetteer_path = config.get("gazetteer_path", 
            os.path.join(os.path.dirname(__file__), "../../../../data/gazetteers"))
        self.regex_path = config.get("regex_path",
            os.path.join(os.path.dirname(__file__), "../../../../data/phi_patterns"))
    
    def get_transformation_strategy(self, phi_type: str) -> str:
        """Get transformation strategy for PHI type"""
        return self.transformation_overrides.get(phi_type, self.default_transformation)
