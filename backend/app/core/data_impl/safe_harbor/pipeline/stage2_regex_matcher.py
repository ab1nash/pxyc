"""
Stage 2: Pattern Matching with Regular Expressions
Detects structured PHI with predictable patterns
"""
import re
from typing import List
from ..models import PHIDetection


class RegexMatcher:
    """High-speed pattern matching for structured PHI"""
    
    # Compiled regex patterns for the 18 HIPAA identifiers
    PATTERNS = {
        # Dates - various formats
        "DATE": [
            (r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b', "date_mdy"),
            (r'\b\d{4}[/-]\d{1,2}[/-]\d{1,2}\b', "date_ymd"),
            (r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2},?\s+\d{4}\b', "date_month_d_y"),
            (r'\b\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}\b', "date_d_month_y"),
        ],
        
        # Contact Information
        "PHONE": [
            (r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b', "phone_us"),
            (r'\(\d{3}\)\s*\d{3}[-.\s]?\d{4}\b', "phone_us_parens"),
        ],
        
        "FAX": [
            (r'\bfax:?\s*\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b', "fax_labeled"),
        ],
        
        "EMAIL": [
            (r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', "email_standard"),
        ],
        
        # Numeric Identifiers
        "SSN": [
            (r'\b\d{3}-\d{2}-\d{4}\b', "ssn_dashed"),
            (r'\b\d{9}\b', "ssn_no_dash"),
        ],
        
        "MRN": [
            (r'\bMRN:?\s*[A-Z0-9]{6,12}\b', "mrn_labeled"),
            (r'\b[A-Z]\d{7,10}\b', "mrn_alpha_numeric"),
        ],
        
        "HEALTH_PLAN_ID": [
            (r'\b(?:Plan|Policy|Member)\s*(?:ID|#|Number):?\s*[A-Z0-9-]{6,20}\b', "health_plan_labeled"),
        ],
        
        "ACCOUNT_NUMBER": [
            (r'\bAccount\s*(?:#|Number|No):?\s*\d{6,15}\b', "account_labeled"),
        ],
        
        "LICENSE": [
            (r'\b(?:DL|License)\s*(?:#|Number|No)?:?\s*[A-Z0-9]{6,12}\b', "license_labeled"),
        ],
        
        # Vehicle and Device
        "VEHICLE_ID": [
            (r'\b[A-HJ-NPR-Z0-9]{17}\b', "vin_17char"),  # VIN standard format
            (r'\b[A-Z]{2,3}\s*\d{3,4}\b', "license_plate"),
        ],
        
        "DEVICE_ID": [
            (r'\bS/N:?\s*[A-Z0-9-]{6,20}\b', "serial_number"),
            (r'\bSerial:?\s*[A-Z0-9-]{6,20}\b', "serial_labeled"),
        ],
        
        # Digital Identifiers
        "URL": [
            (r'\bhttps?://[^\s]+', "url_http"),
            (r'\bwww\.[^\s]+', "url_www"),
        ],
        
        "IP_ADDRESS": [
            (r'\b(?:\d{1,3}\.){3}\d{1,3}\b', "ipv4"),
            (r'\b(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}\b', "ipv6"),
        ],
        
        # ZIP codes (part of geographic identifiers)
        "ZIP": [
            (r'\b\d{5}(?:-\d{4})?\b', "zip_5_or_9"),
        ],
    }
    
    def __init__(self):
        # Pre-compile all patterns for performance
        self.compiled_patterns = {}
        for phi_type, patterns in self.PATTERNS.items():
            self.compiled_patterns[phi_type] = [
                (re.compile(pattern, re.IGNORECASE), rule_id)
                for pattern, rule_id in patterns
            ]
    
    def detect(self, text: str) -> List[PHIDetection]:
        """
        Detect PHI using regex patterns
        Returns list of PHI detections
        """
        detections = []
        
        for phi_type, compiled_patterns in self.compiled_patterns.items():
            for pattern, rule_id in compiled_patterns:
                for match in pattern.finditer(text):
                    detection = PHIDetection(
                        text=match.group(),
                        start_index=match.start(),
                        end_index=match.end(),
                        phi_type=phi_type,
                        detection_rule_id=f"regex_{rule_id}",
                        context={}
                    )
                    detections.append(detection)
        
        return detections
