"""
Patient Access Service - Epic 4.1
Allows patients to retrieve their PA history as FHIR ClaimResponse resources
"""
from typing import List, Dict
from sqlalchemy.orm import Session
from datetime import datetime

from app.models.prior_authorization import PriorAuthorization


class PatientAccessService:
    """
    Service for Patient Access API - CMS Patient Access requirement
    
    Provides patients with access to their prior authorization history
    as FHIR ClaimResponse resources.
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_patient_pa_history(self, patient_id: str) -> Dict:
        """
        Retrieve all PA records for a patient as FHIR Bundle
        
        Args:
            patient_id: Patient identifier
            
        Returns:
            FHIR Bundle containing ClaimResponse resources
        """
        # Query all PA records for patient
        pas = self.db.query(PriorAuthorization).filter(
            PriorAuthorization.patient_id == patient_id
        ).all()
        
        # Convert to FHIR Bundle
        bundle = {
            'resourceType': 'Bundle',
            'type': 'collection',
            'total': len(pas),
            'entry': []
        }
        
        for pa in pas:
            claim_response = self._convert_pa_to_claimresponse(pa)
            bundle['entry'].append({
                'fullUrl': f'ClaimResponse/{pa.id}',
                'resource': claim_response
            })
        
        return bundle
    
    def _convert_pa_to_claimresponse(self, pa: PriorAuthorization) -> Dict:
        """
        Convert PriorAuthorization to FHIR ClaimResponse
        
        Per FHIR R4 ClaimResponse structure for prior authorization
        
        Args:
            pa: PriorAuthorization record
            
        Returns:
            FHIR ClaimResponse resource
        """
        # Base ClaimResponse structure
        claim_response = {
            'resourceType': 'ClaimResponse',
            'id': pa.id,
            'status': self._map_status_to_fhir(pa.status),
            'type': {
                'coding': [{
                    'system': 'http://terminology.hl7.org/CodeSystem/claim-type',
                    'code': 'professional'
                }]
            },
            'use': 'preauthorization',
            'patient': {
                'reference': f'Patient/{pa.patient_id}'
            },
            'created': pa.created_at.isoformat() if pa.created_at else datetime.now().isoformat(),
            'insurer': {
                'reference': f'Organization/{pa.payer_id}'
            },
            'outcome': self._map_outcome(pa.status)
        }
        
        # Add authorization reference if approved
        if pa.authorization_number:
            claim_response['preAuthRef'] = pa.authorization_number
        
        # Add period if dates available
        if pa.start_date or pa.end_date:
            claim_response['preAuthPeriod'] = {}
            if pa.start_date:
                claim_response['preAuthPeriod']['start'] = pa.start_date.isoformat()
            if pa.end_date:
                claim_response['preAuthPeriod']['end'] = pa.end_date.isoformat()
        
        # Add service details if available
        if pa.cpt_code or pa.approved_units:
            claim_response['item'] = [{
                'itemSequence': 1,
                'adjudication': []
            }]
            
            if pa.cpt_code:
                claim_response['item'][0]['productOrService'] = {
                    'coding': [{
                        'system': 'http://www.ama-assn.org/go/cpt',
                        'code': pa.cpt_code
                    }]
                }
            
            if pa.approved_units:
                claim_response['item'][0]['adjudication'].append({
                    'category': {
                        'coding': [{
                            'system': 'http://terminology.hl7.org/CodeSystem/adjudication',
                            'code': 'benefit'
                        }]
                    },
                    'value': pa.approved_units
                })
        
        # Add error information for denied PAs
        if pa.status == 'denied' and pa.denial_reason:
            claim_response['error'] = [{
                'code': {
                    'coding': [{
                        'system': 'http://terminology.hl7.org/CodeSystem/adjudication-error',
                        'code': 'a001',
                        'display': 'Denial'
                    }]
                },
                'detailText': pa.denial_reason
            }]
        
        return claim_response
    
    def _map_status_to_fhir(self, status: str) -> str:
        """
        Map internal PA status to FHIR ClaimResponse status
        
        Args:
            status: Internal status (approved, denied, pended, etc.)
            
        Returns:
            FHIR status code (active, cancelled, draft, entered-in-error)
        """
        status_map = {
            'approved': 'active',
            'denied': 'active',
            'pended': 'active',
            'submitted': 'active',
            'draft': 'draft',
            'error': 'active'
        }
        return status_map.get(status, 'active')
    
    def _map_outcome(self, status: str) -> str:
        """
        Map internal PA status to FHIR outcome
        
        Args:
            status: Internal status
            
        Returns:
            FHIR outcome (complete, error, partial, queued)
        """
        outcome_map = {
            'approved': 'complete',
            'denied': 'error',
            'pended': 'queued',
            'error': 'error'
        }
        return outcome_map.get(status, 'complete')
    
    def get_pa_by_id(self, patient_id: str, pa_id: str) -> Dict:
        """
        Retrieve specific PA record for a patient
        
        Args:
            patient_id: Patient identifier
            pa_id: Prior authorization ID
            
        Returns:
            FHIR ClaimResponse resource
            
        Raises:
            ValueError: If PA not found or doesn't belong to patient
        """
        pa = self.db.query(PriorAuthorization).filter(
            PriorAuthorization.id == pa_id,
            PriorAuthorization.patient_id == patient_id
        ).first()
        
        if not pa:
            raise ValueError(f"Prior authorization {pa_id} not found for patient {patient_id}")
        
        return self._convert_pa_to_claimresponse(pa)

