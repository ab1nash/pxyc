"""
Data Anonymizer - Ensures patient data privacy before AI processing
"""
import re
from typing import Dict, Any, List
from datetime import datetime


class DataAnonymizer:
    """
    Anonymizes patient data before sending to AI services
    """
    
    def __init__(self):
        # Common patterns for PII
        self.pii_patterns = {
            'ssn': r'\b\d{3}-?\d{2}-?\d{4}\b',
            'phone': r'\b\d{3}-?\d{3}-?\d{4}\b',
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'date_of_birth': r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
            'address': r'\b\d+\s+[A-Za-z0-9\s,.-]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd|Way|Place|Pl)\b',
            'zip_code': r'\b\d{5}(?:-\d{4})?\b'
        }
        
        # Replacement tokens
        self.replacements = {
            'ssn': '[SSN_REDACTED]',
            'phone': '[PHONE_REDACTED]',
            'email': '[EMAIL_REDACTED]',
            'date_of_birth': '[DOB_REDACTED]',
            'address': '[ADDRESS_REDACTED]',
            'zip_code': '[ZIP_REDACTED]'
        }
    
    def anonymize_text(self, text: str) -> str:
        """
        Anonymize PII in text content
        """
        if not text:
            return text
        
        anonymized_text = text
        
        for pii_type, pattern in self.pii_patterns.items():
            anonymized_text = re.sub(
                pattern, 
                self.replacements[pii_type], 
                anonymized_text, 
                flags=re.IGNORECASE
            )
        
        return anonymized_text
    
    def anonymize_patient_data(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Anonymize patient data while preserving clinical information
        """
        anonymized = patient_data.copy()
        
        # Anonymize demographics
        if 'demographics' in anonymized:
            demo = anonymized['demographics'].copy()
            demo['first_name'] = '[FIRST_NAME]'
            demo['last_name'] = '[LAST_NAME]'
            demo['date_of_birth'] = '[DOB_REDACTED]'
            demo['phone'] = '[PHONE_REDACTED]'
            demo['email'] = '[EMAIL_REDACTED]'
            demo['address'] = '[ADDRESS_REDACTED]'
            demo['zip_code'] = '[ZIP_REDACTED]'
            anonymized['demographics'] = demo
        
        # Anonymize insurance info
        if 'insurance' in anonymized:
            insurance = anonymized['insurance'].copy()
            insurance['policy_number'] = '[POLICY_REDACTED]'
            insurance['subscriber_id'] = '[SUBSCRIBER_REDACTED]'
            anonymized['insurance'] = insurance
        
        # Anonymize clinical notes
        if 'assessment' in anonymized:
            anonymized['assessment'] = self.anonymize_text(anonymized['assessment'])
        
        if 'diagnosis' in anonymized:
            anonymized['diagnosis'] = self.anonymize_text(anonymized['diagnosis'])
        
        if 'treatment_plan' in anonymized:
            anonymized['treatment_plan'] = self.anonymize_text(anonymized['treatment_plan'])
        
        return anonymized
    
    def anonymize_session_data(self, session_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Anonymize session data while preserving clinical information
        """
        anonymized = session_data.copy()
        
        # Remove patient identifiers
        anonymized.pop('patient_id', None)
        anonymized.pop('doctor_id', None)
        anonymized.pop('clinic_id', None)
        
        # Anonymize clinical content
        for field in ['assessment', 'diagnosis', 'treatment_plan', 'notes']:
            if field in anonymized and anonymized[field]:
                anonymized[field] = self.anonymize_text(anonymized[field])
        
        return anonymized
    
    def is_safe_for_ai(self, data: Dict[str, Any]) -> bool:
        """
        Check if data is safe to send to AI services
        """
        # Convert to string for pattern matching
        data_str = str(data)
        
        # Check for any remaining PII patterns
        for pattern in self.pii_patterns.values():
            if re.search(pattern, data_str, re.IGNORECASE):
                return False
        
        return True
