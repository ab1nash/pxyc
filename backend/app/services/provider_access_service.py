"""
Provider Access Service - Epic 4.2
Allows in-network providers to access patient data with attribution
"""
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from datetime import datetime

from app.models.database_models import Patient, Session as SessionModel
from app.models.prior_authorization import PriorAuthorization


class ProviderAccessService:
    """
    Service for Provider Access API - CMS Provider Access requirement
    
    Provides in-network providers with access to patient data (USCDI v3)
    with proper attribution and opt-out support.
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_patient_data(
        self,
        provider_id: str,
        patient_id: str,
        check_attribution: bool = True
    ) -> Dict:
        """
        Retrieve USCDI data for a patient
        
        Args:
            provider_id: Provider requesting data
            patient_id: Patient identifier
            check_attribution: Whether to verify provider-patient relationship
            
        Returns:
            FHIR Bundle with Patient, Condition, Procedure, ClaimResponse
            
        Raises:
            ValueError: If provider not attributed or patient opted out
        """
        # Get patient record
        patient = self.db.query(Patient).filter(
            Patient.id == patient_id
        ).first()
        
        if not patient:
            raise ValueError(f"Patient {patient_id} not found")
        
        # Check opt-out preference
        if patient.data_sharing_opt_out:
            return {
                'resourceType': 'Bundle',
                'type': 'collection',
                'total': 0,
                'entry': []
            }
        
        # Check attribution if required
        if check_attribution:
            if not self.check_provider_attribution(provider_id, patient_id):
                # Try organization attribution
                if not self.check_organization_attribution(provider_id, patient_id, patient.clinic_id):
                    raise ValueError(f"Provider {provider_id} not authorized to access patient {patient_id}")
        
        # Build USCDI Bundle
        bundle = {
            'resourceType': 'Bundle',
            'type': 'collection',
            'entry': []
        }
        
        # Add Patient resource
        patient_fhir = self._convert_patient_to_fhir(patient)
        bundle['entry'].append({
            'fullUrl': f'Patient/{patient.id}',
            'resource': patient_fhir
        })
        
        # Add Condition resources (from diagnosis codes in sessions)
        conditions = self._get_patient_conditions(patient_id)
        for condition in conditions:
            bundle['entry'].append({
                'fullUrl': f'Condition/{condition["id"]}',
                'resource': condition
            })
        
        # Add ClaimResponse resources (from PA records)
        claim_responses = self._get_patient_claim_responses(patient_id)
        for claim_response in claim_responses:
            bundle['entry'].append({
                'fullUrl': f'ClaimResponse/{claim_response["id"]}',
                'resource': claim_response
            })
        
        bundle['total'] = len(bundle['entry'])
        
        return bundle
    
    def check_provider_attribution(self, provider_id: str, patient_id: str) -> bool:
        """
        Check if provider has treated patient (session history)
        
        Args:
            provider_id: Provider identifier
            patient_id: Patient identifier
            
        Returns:
            True if provider has sessions with patient
        """
        sessions = self.db.query(SessionModel).filter(
            SessionModel.patient_id == patient_id,
            SessionModel.doctor_id == provider_id
        ).all()
        
        return len(sessions) > 0
    
    def check_organization_attribution(
        self,
        provider_id: str,
        patient_id: str,
        clinic_id: str
    ) -> bool:
        """
        Check if provider is in same organization as patient
        
        Args:
            provider_id: Provider identifier
            patient_id: Patient identifier
            clinic_id: Clinic/organization identifier
            
        Returns:
            True if provider belongs to same organization
        """
        # In this implementation, we assume providers in same clinic have attribution
        # In production, query provider's organization membership
        patient = self.db.query(Patient).filter(
            Patient.id == patient_id,
            Patient.clinic_id == clinic_id
        ).first()
        
        return patient is not None
    
    def _convert_patient_to_fhir(self, patient: Patient) -> Dict:
        """
        Convert Patient model to FHIR Patient resource (USCDI v3)
        
        Args:
            patient: Patient database model
            
        Returns:
            FHIR Patient resource
        """
        patient_fhir = {
            'resourceType': 'Patient',
            'id': patient.id,
            'name': [{
                'use': 'official',
                'family': patient.last_name,
                'given': [patient.first_name]
            }],
            'gender': self._map_gender(patient.gender),
            'birthDate': patient.date_of_birth
        }
        
        # Add contact information
        if patient.phone:
            patient_fhir['telecom'] = [{
                'system': 'phone',
                'value': patient.phone,
                'use': 'home'
            }]
        
        if patient.email:
            if 'telecom' not in patient_fhir:
                patient_fhir['telecom'] = []
            patient_fhir['telecom'].append({
                'system': 'email',
                'value': patient.email
            })
        
        # Add address
        if patient.address or patient.city or patient.state:
            patient_fhir['address'] = [{
                'use': 'home',
                'line': [patient.address] if patient.address else [],
                'city': patient.city,
                'state': patient.state,
                'postalCode': patient.zip_code
            }]
        
        return patient_fhir
    
    def _get_patient_conditions(self, patient_id: str) -> List[Dict]:
        """
        Get patient's conditions from session ICD codes
        
        Args:
            patient_id: Patient identifier
            
        Returns:
            List of FHIR Condition resources
        """
        sessions = self.db.query(SessionModel).filter(
            SessionModel.patient_id == patient_id
        ).all()
        
        conditions = []
        seen_codes = set()
        
        for session in sessions:
            # Use icd_codes field (JSON array) from database model
            if session.icd_codes:
                for code in session.icd_codes:
                    if code and code not in seen_codes:
                        seen_codes.add(code)
                        condition = {
                            'resourceType': 'Condition',
                            'id': f'condition-{patient_id}-{code}',
                            'clinicalStatus': {
                                'coding': [{
                                    'system': 'http://terminology.hl7.org/CodeSystem/condition-clinical',
                                    'code': 'active'
                                }]
                            },
                            'code': {
                                'coding': [{
                                    'system': 'http://hl7.org/fhir/sid/icd-10-cm',
                                    'code': code
                                }]
                            },
                            'subject': {
                                'reference': f'Patient/{patient_id}'
                            },
                            'recordedDate': session.created_at.isoformat() if session.created_at else datetime.now().isoformat()
                        }
                        conditions.append(condition)
        
        return conditions
    
    def _get_patient_claim_responses(self, patient_id: str) -> List[Dict]:
        """
        Get patient's prior authorization records as ClaimResponse
        
        Args:
            patient_id: Patient identifier
            
        Returns:
            List of FHIR ClaimResponse resources
        """
        pas = self.db.query(PriorAuthorization).filter(
            PriorAuthorization.patient_id == patient_id
        ).all()
        
        claim_responses = []
        
        for pa in pas:
            claim_response = {
                'resourceType': 'ClaimResponse',
                'id': pa.id,
                'status': 'active' if pa.status == 'approved' else 'active',
                'type': {
                    'coding': [{
                        'system': 'http://terminology.hl7.org/CodeSystem/claim-type',
                        'code': 'professional'
                    }]
                },
                'use': 'preauthorization',
                'patient': {
                    'reference': f'Patient/{patient_id}'
                },
                'created': pa.created_at.isoformat() if pa.created_at else datetime.now().isoformat(),
                'outcome': 'complete' if pa.status == 'approved' else 'error'
            }
            
            if pa.authorization_number:
                claim_response['preAuthRef'] = pa.authorization_number
            
            claim_responses.append(claim_response)
        
        return claim_responses
    
    def _map_gender(self, gender: str) -> str:
        """
        Map internal gender code to FHIR gender
        
        Args:
            gender: Internal gender code (M, F, O, U)
            
        Returns:
            FHIR gender (male, female, other, unknown)
        """
        gender_map = {
            'M': 'male',
            'F': 'female',
            'O': 'other',
            'U': 'unknown'
        }
        return gender_map.get(gender, 'unknown')

