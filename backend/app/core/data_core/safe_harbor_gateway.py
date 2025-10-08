"""
Safe Harbor Gateway - Clean interface for de-identification
Architectural boundary ensuring AI layer never accesses raw PHI
"""
from typing import Dict, Optional
from app.core.data_impl.safe_harbor import DeidentificationService
from app.core.data_impl.safe_harbor.models import (
    DeidentificationRequest,
    DeidentificationResponse
)
from app.core.data_impl.safe_harbor.config.safe_harbor_config import SafeHarborConfig


class SafeHarborGateway:
    """
    Gateway for safe data access
    Ensures all clinical text is de-identified before reaching AI layer
    """
    
    def __init__(self, config: Optional[SafeHarborConfig] = None):
        self.service = DeidentificationService(config)
    
    def deidentify_clinical_note(
        self,
        document_id: str,
        tenant_id: str,
        assessment: str = "",
        diagnosis: str = "",
        treatment_plan: str = "",
        notes: str = ""
    ) -> DeidentificationResponse:
        """
        De-identify clinical note fields
        Convenience method for common use case
        """
        text_fields = {}
        
        if assessment:
            text_fields["assessment"] = assessment
        if diagnosis:
            text_fields["diagnosis"] = diagnosis
        if treatment_plan:
            text_fields["treatment_plan"] = treatment_plan
        if notes:
            text_fields["notes"] = notes
        
        request = DeidentificationRequest(
            document_id=document_id,
            tenant_id=tenant_id,
            text_fields=text_fields
        )
        
        return self.service.deidentify(request)
    
    def deidentify_text_fields(
        self,
        document_id: str,
        tenant_id: str,
        text_fields: Dict[str, str],
        options: Optional[Dict] = None
    ) -> DeidentificationResponse:
        """
        De-identify arbitrary text fields
        Generic method for any text content
        """
        request = DeidentificationRequest(
            document_id=document_id,
            tenant_id=tenant_id,
            text_fields=text_fields,
            options=options
        )
        
        return self.service.deidentify(request)
    
    def get_safe_session_data(self, session_data: Dict) -> Dict:
        """
        Get de-identified version of session data
        Compatible with existing DataAnonymizer interface
        """
        if not session_data:
            return session_data
        
        # Extract identifiers
        document_id = session_data.get("id", "unknown")
        tenant_id = session_data.get("clinic_id", "unknown")
        
        # Prepare text fields
        text_fields = {}
        for field in ["assessment", "diagnosis", "treatment_plan", "notes"]:
            if field in session_data and session_data[field]:
                text_fields[field] = session_data[field]
        
        if not text_fields:
            return session_data
        
        # De-identify
        response = self.deidentify_text_fields(
            document_id=document_id,
            tenant_id=tenant_id,
            text_fields=text_fields
        )
        
        if response.status != "SUCCESS":
            # Fail closed - return empty session data on error
            return {}
        
        # Create safe copy
        safe_data = session_data.copy()
        
        # Remove direct identifiers
        safe_data.pop("patient_id", None)
        safe_data.pop("doctor_id", None)
        
        # Replace text fields with sanitized versions
        for field_name, sanitized_text in response.sanitized_text_fields.items():
            safe_data[field_name] = sanitized_text
        
        return safe_data
