"""
Coverage Requirements Discovery (CRD) Service

Implements Da Vinci CRD workflow to determine if prior authorization is required
for a specific service before appointment is finalized.
"""
from typing import Dict, List, Optional, Tuple
from sqlalchemy.orm import Session

from app.models.payer import Payer
from app.models.patient import Patient as PatientModel
from app.models.database_models import Patient as DBPatient, Session as DBSession
from app.hooks.cds_hooks_client import CDSHooksClient
from app.fhir.auth.smart_auth import get_payer_auth_client


class CRDService:
    """Coverage Requirements Discovery service"""
    
    def __init__(self, db: Session):
        """
        Initialize CRD service
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
    
    def check_pa_requirement(
        self,
        patient_id: str,
        payer_id: str,
        provider_id: str,
        service_code: str,
        appointment_date: Optional[str] = None,
        clinic_id: Optional[str] = None
    ) -> Tuple[bool, Optional[str], Optional[Dict]]:
        """
        Check if prior authorization is required for a service
        
        Args:
            patient_id: Patient ID
            payer_id: Payer ID
            provider_id: Provider/practitioner ID
            service_code: CPT code for the service
            appointment_date: Proposed appointment date (ISO format)
            clinic_id: Clinic ID (for multi-tenant)
            
        Returns:
            Tuple of (pa_required: bool, reason: Optional[str], card_details: Optional[Dict])
        """
        # Get payer configuration
        payer = self.db.query(Payer).filter(Payer.id == payer_id).first()
        
        if not payer:
            return False, "Payer not found", None
        
        # Check if payer supports CRD workflow
        if not payer.supports_workflow("CRD"):
            # Fallback: Check static configuration
            if payer.requires_pre_auth_codes and service_code in payer.requires_pre_auth_codes:
                return True, f"Service code {service_code} requires prior authorization per payer policy", None
            return False, "Payer does not support CRD workflow", None
        
        # Check if CRD endpoint is configured
        if not payer.payer_fhir_endpoint_crd:
            # Fallback to static check
            if payer.requires_pre_auth_codes and service_code in payer.requires_pre_auth_codes:
                return True, f"Service code {service_code} requires prior authorization per payer policy", None
            return False, "CRD endpoint not configured", None
        
        # Get patient data
        patient = self.db.query(DBPatient).filter(DBPatient.id == patient_id).first()
        if not patient:
            return False, "Patient not found", None
        
        # Build CDS Hooks context
        context = self._build_appointment_book_context(
            patient=patient,
            provider_id=provider_id,
            service_code=service_code,
            appointment_date=appointment_date
        )
        
        try:
            # Get authentication if needed
            auth_client = get_payer_auth_client(payer.id)
            headers = {}
            if auth_client:
                headers = auth_client.get_headers()
            
            # Call CDS Hook
            cds_client = CDSHooksClient(payer.payer_fhir_endpoint_crd)
            response = cds_client.call_hook(
                hook_name="appointment-book",
                context=context,
                headers=headers
            )
            
            # Parse response
            cards = cds_client.parse_cards(response)
            pa_required = cds_client.has_pa_requirement(cards)
            pa_details = cds_client.extract_pa_details(cards)
            
            # Extract first card for details
            card_data = cards[0] if cards else None
            
            return pa_required, pa_details, card_data
            
        except Exception as e:
            # Log error and fall back to static check
            print(f"CRD service error: {e}")
            
            # Fallback: Check static configuration
            if payer.requires_pre_auth_codes and service_code in payer.requires_pre_auth_codes:
                return True, f"Service code {service_code} requires prior authorization (CRD unavailable)", None
            
            return False, f"CRD check failed: {str(e)}", None
    
    def _build_appointment_book_context(
        self,
        patient: DBPatient,
        provider_id: str,
        service_code: str,
        appointment_date: Optional[str] = None
    ) -> Dict:
        """
        Build CDS Hooks context for appointment-book hook
        
        Args:
            patient: Patient database model
            provider_id: Provider ID
            service_code: CPT code
            appointment_date: ISO format date string
            
        Returns:
            CDS Hooks context dict
        """
        # Build minimal FHIR-like context
        # In production, would use FHIR builders for proper resources
        context = {
            "userId": f"Practitioner/{provider_id}",
            "patientId": f"Patient/{patient.id}",
            "encounterId": None,  # No encounter yet for appointment booking
            "appointments": [
                {
                    "resourceType": "Appointment",
                    "status": "proposed",
                    "serviceType": [
                        {
                            "coding": [
                                {
                                    "system": "http://www.ama-assn.org/go/cpt",
                                    "code": service_code
                                }
                            ]
                        }
                    ],
                    "participant": [
                        {
                            "actor": {
                                "reference": f"Patient/{patient.id}"
                            },
                            "status": "accepted"
                        },
                        {
                            "actor": {
                                "reference": f"Practitioner/{provider_id}"
                            },
                            "status": "accepted"
                        }
                    ]
                }
            ]
        }
        
        if appointment_date:
            context["appointments"][0]["start"] = appointment_date
        
        return context

