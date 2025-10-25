"""
FHIR ServiceRequest Resource Builder

Converts Pxyc session/appointment data to FHIR R4 ServiceRequest resource
Critical for Prior Authorization Support (PAS) workflow
"""
from datetime import datetime
from fhir.resources.servicerequest import ServiceRequest as FHIRServiceRequest
from fhir.resources.reference import Reference
from fhir.resources.codeableconcept import CodeableConcept
from fhir.resources.coding import Coding


class ServiceRequestBuilder:
    """Build FHIR ServiceRequest resource from Pxyc session/appointment data"""
    
    def build(self, pxyc_session, patient_id: str, provider_id: str, diagnosis_codes: list = None) -> FHIRServiceRequest:
        """
        Convert Pxyc session to FHIR ServiceRequest resource
        
        Args:
            pxyc_session: Pxyc Session model or dict
            patient_id: Patient ID for reference
            provider_id: Provider ID for reference
            diagnosis_codes: List of diagnosis codes (ICD-10)
            
        Returns:
            FHIR ServiceRequest resource
        """
        # Extract session fields
        if hasattr(pxyc_session, 'id'):
            session_id = pxyc_session.id
            cpt_code = getattr(pxyc_session, 'cpt_code', None)
            session_date = getattr(pxyc_session, 'session_date', None)
            diagnosis = getattr(pxyc_session, 'diagnosis', None)
        else:
            session_id = pxyc_session.get('id') or pxyc_session.get('appointment_id')
            cpt_code = pxyc_session.get('cpt_code') or pxyc_session.get('service_type')
            session_date = pxyc_session.get('session_date')
            diagnosis = pxyc_session.get('diagnosis')
        
        # If diagnosis codes not provided, try to extract from session
        if not diagnosis_codes and diagnosis:
            diagnosis_codes = [diagnosis]
        
        # Build code (CPT code for procedure)
        code = self._build_code(cpt_code)
        
        # Build subject reference (patient)
        subject = Reference(reference=f"Patient/{patient_id}")
        
        # Build requester reference (provider)
        requester = Reference(reference=f"Practitioner/{provider_id}")
        
        # Build reasonCode (diagnosis/indication)
        reason_code = self._build_reason_codes(diagnosis_codes) if diagnosis_codes else None
        
        # Build occurrenceDateTime (when service is requested)
        occurrence = self._format_datetime(session_date)
        
        service_request = FHIRServiceRequest(
            id=f"servicerequest-{session_id}",
            status="active",  # draft, active, on-hold, revoked, completed
            intent="order",  # proposal, plan, order
            code=code,
            subject=subject,
            requester=requester,
            reasonCode=reason_code,
            occurrenceDateTime=occurrence
        )
        
        return service_request
    
    def _build_code(self, cpt_code: str) -> CodeableConcept:
        """Build FHIR CodeableConcept for CPT code"""
        if not cpt_code:
            # Default for behavioral health therapy
            cpt_code = "90834"
        
        # Map common codes to descriptions
        cpt_descriptions = {
            "90791": "Psychiatric diagnostic evaluation",
            "90832": "Psychotherapy, 30 minutes",
            "90834": "Psychotherapy, 45 minutes",
            "90837": "Psychotherapy, 60 minutes",
            "90846": "Family psychotherapy (without patient)",
            "90847": "Family psychotherapy (with patient)",
            "90853": "Group psychotherapy"
        }
        
        display = cpt_descriptions.get(cpt_code, f"Mental health service (CPT {cpt_code})")
        
        return CodeableConcept(
            coding=[Coding(
                system="http://www.ama-assn.org/go/cpt",
                code=cpt_code,
                display=display
            )],
            text=display
        )
    
    def _build_reason_codes(self, diagnosis_codes: list) -> list:
        """Build FHIR CodeableConcept list for diagnoses"""
        reason_codes = []
        
        for diagnosis in diagnosis_codes:
            # Parse diagnosis (may have description)
            if isinstance(diagnosis, str):
                code, description = self._parse_diagnosis(diagnosis)
            else:
                code = diagnosis
                description = None
            
            reason_codes.append(CodeableConcept(
                coding=[Coding(
                    system="http://hl7.org/fhir/sid/icd-10-cm",
                    code=code,
                    display=description
                )],
                text=description or code
            ))
        
        return reason_codes if reason_codes else None
    
    def _parse_diagnosis(self, diagnosis_code: str) -> tuple:
        """Parse diagnosis string to extract code and description"""
        if ' - ' in diagnosis_code:
            parts = diagnosis_code.split(' - ', 1)
            return parts[0].strip(), parts[1].strip()
        else:
            return diagnosis_code.strip(), None
    
    def _format_datetime(self, session_date) -> str:
        """Format datetime for FHIR"""
        if not session_date:
            return datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S.%fZ")
        
        if isinstance(session_date, str):
            # Try to parse if it's a string
            try:
                dt = datetime.fromisoformat(session_date.replace('Z', '+00:00'))
                return dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
            except:
                return session_date
        elif isinstance(session_date, datetime):
            return session_date.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
        else:
            return datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S.%fZ")

