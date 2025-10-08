"""
Data Anonymizer - Ensures patient data privacy before AI processing
Now uses HIPAA-compliant Safe Harbor service
"""

import re
from typing import Dict, Any, List, Optional
from datetime import datetime
from app.core.logging_core import Logger, LogAction
from app.core.data_core.safe_harbor_gateway import SafeHarborGateway


class DataAnonymizer:
    """
    Anonymizes patient data before sending to AI services
    Uses HIPAA Safe Harbor de-identification service
    """

    def __init__(self, use_safe_harbor: bool = True):
        self.use_safe_harbor = use_safe_harbor

        # Initialize Safe Harbor gateway
        if use_safe_harbor:
            self.safe_harbor = SafeHarborGateway()

        # Legacy patterns (kept for backward compatibility)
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

    def anonymize_text(
        self, text: str, user_id: Optional[str] = None, clinic_id: Optional[str] = None
    ) -> str:
        """
        Anonymize PII in text content
        """
        if not text:
            return text

        anonymized_text = text
        redacted_items = []

        for pii_type, pattern in self.pii_patterns.items():
            matches = re.findall(pattern, anonymized_text, flags=re.IGNORECASE)
            if matches:
                redacted_items.append(pii_type)
                anonymized_text = re.sub(
                    pattern,
                    self.replacements[pii_type],
                    anonymized_text,
                    flags=re.IGNORECASE,
                )

        # Log anonymization if any PII was redacted
        if redacted_items:
            Logger.log(
                action=LogAction.SDH_DATA_ANONYMIZED,
                user_id=user_id,
                clinic_id=clinic_id,
                details={
                    "redacted_pii_types": redacted_items,
                    "text_length": len(text),
                },
            )

        return anonymized_text

    def anonymize_patient_data(
        self,
        patient_data: Dict[str, Any],
        user_id: Optional[str] = None,
        clinic_id: Optional[str] = None,
    ) -> Dict[str, Any]:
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
            anonymized["assessment"] = self.anonymize_text(
                anonymized["assessment"], user_id, clinic_id
            )

        if 'diagnosis' in anonymized:
            anonymized["diagnosis"] = self.anonymize_text(
                anonymized["diagnosis"], user_id, clinic_id
            )

        if 'treatment_plan' in anonymized:
            anonymized["treatment_plan"] = self.anonymize_text(
                anonymized["treatment_plan"], user_id, clinic_id
            )

        # Log safe harbor data access
        Logger.log(
            action=LogAction.SDH_DATA_ACCESSED,
            user_id=user_id,
            clinic_id=clinic_id,
            resource_type="patient_data",
            resource_id=patient_data.get("id", "unknown"),
            details={"anonymized": True},
        )

        return anonymized

    def anonymize_session_data(
        self,
        session_data: Dict[str, Any],
        user_id: Optional[str] = None,
        clinic_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Anonymize session data while preserving clinical information
        Uses Safe Harbor service for HIPAA compliance
        """
        # Use Safe Harbor service if enabled
        if self.use_safe_harbor and hasattr(self, "safe_harbor"):
            return self.safe_harbor.get_safe_session_data(session_data)

        # Legacy implementation (fallback)
        anonymized = session_data.copy()

        # Remove patient identifiers
        anonymized.pop('patient_id', None)
        anonymized.pop('doctor_id', None)
        anonymized.pop('clinic_id', None)

        # Anonymize clinical content
        for field in ['assessment', 'diagnosis', 'treatment_plan', 'notes']:
            if field in anonymized and anonymized[field]:
                anonymized[field] = self.anonymize_text(
                    anonymized[field], user_id, clinic_id
                )

        # Log safe harbor data access
        Logger.log(
            action=LogAction.SDH_DATA_ACCESSED,
            user_id=user_id,
            clinic_id=clinic_id,
            resource_type="session_data",
            resource_id=session_data.get("id", "unknown"),
            details={"anonymized": True},
        )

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
