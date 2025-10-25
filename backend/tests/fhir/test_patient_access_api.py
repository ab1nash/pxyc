"""
Test Patient Access API - Epic 4.1
Allows patients to retrieve their PA history per CMS regulations
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.models.prior_authorization import PriorAuthorization
from app.models.database_models import Patient


class TestPatientAccessAPI:
    """Test suite for Patient Access API - retrieving PA history"""
    
    @pytest.fixture
    def mock_db(self):
        """Mock database session"""
        return Mock(spec=Session)
    
    @pytest.fixture
    def sample_patient(self):
        """Sample patient record"""
        patient = Patient(
            id='patient-123',
            clinic_id='clinic-1',
            first_name='John',
            last_name='Doe',
            date_of_birth='1980-01-01',
            gender='M',
            state='CA',
            insurance_name='Test Insurance',
            policy_number='POL123',
            subscriber_id='SUB123',
            relationship_to_subscriber='self',
            effective_date='2024-01-01'
        )
        return patient
    
    @pytest.fixture
    def sample_pas(self):
        """Sample prior authorization records"""
        pas = [
            PriorAuthorization(
                id='pa-1',
                clinic_id='clinic-1',
                patient_id='patient-123',
                payer_id='test_payer',
                status='approved',
                authorization_number='AUTH-2025-001',
                service_type='Psychotherapy',
                cpt_code='90834',
                approved_units=12,
                used_units=5,
                start_date=(datetime.now() - timedelta(days=30)).date(),
                end_date=(datetime.now() + timedelta(days=335)).date(),
                decision_date=datetime.now() - timedelta(days=30),
                created_at=datetime.now() - timedelta(days=30),
                fhir_response_bundle={
                    'resourceType': 'Bundle',
                    'type': 'collection',
                    'entry': [
                        {
                            'resource': {
                                'resourceType': 'ClaimResponse',
                                'id': 'cr-1',
                                'status': 'active',
                                'type': {'coding': [{'code': 'professional'}]},
                                'use': 'preauthorization',
                                'patient': {'reference': 'Patient/patient-123'},
                                'outcome': 'complete',
                                'preAuthRef': 'AUTH-2025-001'
                            }
                        }
                    ]
                }
            ),
            PriorAuthorization(
                id='pa-2',
                clinic_id='clinic-1',
                patient_id='patient-123',
                payer_id='test_payer',
                status='denied',
                denial_reason='Service not covered',
                service_type='Psychotherapy',
                cpt_code='90837',
                decision_date=datetime.now() - timedelta(days=60),
                created_at=datetime.now() - timedelta(days=60)
            )
        ]
        return pas
    
    def test_patient_access_retrieves_pa_claimresponse(self, mock_db, sample_patient, sample_pas):
        """
        Test 2.1: Patient can retrieve their PA history as FHIR ClaimResponse Bundle
        
        Scenario:
        1. Patient authenticates with valid patient scope token
        2. GET /patient-access/prior-authorizations
        3. Assert: Returns Bundle with ClaimResponse resources
        4. Assert: preAuthRef is populated for approved PAs
        """
        from app.services.patient_access_service import PatientAccessService
        
        # Setup mock
        mock_db.query.return_value.filter.return_value.all.return_value = sample_pas
        
        # Execute
        service = PatientAccessService(mock_db)
        bundle = service.get_patient_pa_history('patient-123')
        
        # Verify
        assert bundle['resourceType'] == 'Bundle'
        assert bundle['type'] == 'collection'
        assert len(bundle['entry']) == 2
        
        # Check first entry (approved)
        approved_entry = bundle['entry'][0]
        assert approved_entry['resource']['resourceType'] == 'ClaimResponse'
        assert approved_entry['resource']['status'] == 'active'
        assert approved_entry['resource']['preAuthRef'] == 'AUTH-2025-001'
        assert approved_entry['resource']['patient']['reference'] == 'Patient/patient-123'
        
        # Check second entry (denied)
        denied_entry = bundle['entry'][1]
        assert denied_entry['resource']['resourceType'] == 'ClaimResponse'
        assert denied_entry['resource']['outcome'] == 'error'
    
    def test_patient_access_requires_authentication(self):
        """Test that patient access requires valid authentication token"""
        from app.api.patient_access import verify_patient_token
        
        # Test missing token
        with pytest.raises(Exception) as exc_info:
            verify_patient_token(None)
        assert 'authentication required' in str(exc_info.value).lower()
        
        # Test invalid token
        with pytest.raises(Exception) as exc_info:
            verify_patient_token('invalid-token')
        assert 'invalid token' in str(exc_info.value).lower()
    
    def test_patient_access_only_returns_own_records(self, mock_db, sample_pas):
        """Test that patients can only access their own PA records"""
        from app.services.patient_access_service import PatientAccessService
        
        # Setup: only PAs for patient-123 should be returned
        mock_db.query.return_value.filter.return_value.all.return_value = sample_pas
        
        service = PatientAccessService(mock_db)
        bundle = service.get_patient_pa_history('patient-123')
        
        # Verify all returned records belong to the patient
        for entry in bundle['entry']:
            patient_ref = entry['resource']['patient']['reference']
            assert 'patient-123' in patient_ref
    
    def test_patient_access_converts_to_fhir_claimresponse(self, mock_db):
        """Test PA record is properly converted to FHIR ClaimResponse"""
        from app.services.patient_access_service import PatientAccessService
        
        pa = PriorAuthorization(
            id='pa-test',
            clinic_id='clinic-1',
            patient_id='patient-123',
            payer_id='test_payer',
            status='approved',
            authorization_number='AUTH-TEST-001',
            cpt_code='90834',
            approved_units=10,
            start_date=datetime.now().date(),
            end_date=(datetime.now() + timedelta(days=365)).date()
        )
        
        mock_db.query.return_value.filter.return_value.all.return_value = [pa]
        
        service = PatientAccessService(mock_db)
        bundle = service.get_patient_pa_history('patient-123')
        
        claim_response = bundle['entry'][0]['resource']
        
        # Verify FHIR ClaimResponse structure
        assert claim_response['resourceType'] == 'ClaimResponse'
        assert claim_response['id'] == 'pa-test'
        assert claim_response['status'] == 'active'
        assert claim_response['use'] == 'preauthorization'
        assert claim_response['preAuthRef'] == 'AUTH-TEST-001'
        assert claim_response['outcome'] == 'complete'
    
    def test_patient_access_empty_history(self, mock_db):
        """Test patient with no PA history returns empty bundle"""
        from app.services.patient_access_service import PatientAccessService
        
        mock_db.query.return_value.filter.return_value.all.return_value = []
        
        service = PatientAccessService(mock_db)
        bundle = service.get_patient_pa_history('patient-999')
        
        assert bundle['resourceType'] == 'Bundle'
        assert bundle['type'] == 'collection'
        assert len(bundle['entry']) == 0


class TestPatientAuthentication:
    """Test patient authentication with SMART on FHIR patient scope"""
    
    def test_patient_scope_token_validation(self):
        """Test validation of patient-scoped access tokens"""
        from app.fhir.auth.patient_auth import validate_patient_token
        
        # Valid token with patient scope
        valid_token_data = {
            'patient': 'patient-123',
            'scope': 'patient/ClaimResponse.read patient/Observation.read',
            'exp': (datetime.now() + timedelta(hours=1)).timestamp()
        }
        
        patient_id = validate_patient_token(valid_token_data)
        assert patient_id == 'patient-123'
    
    def test_patient_scope_token_expired(self):
        """Test expired token is rejected"""
        from app.fhir.auth.patient_auth import validate_patient_token
        
        expired_token_data = {
            'patient': 'patient-123',
            'scope': 'patient/ClaimResponse.read',
            'exp': (datetime.now() - timedelta(hours=1)).timestamp()
        }
        
        with pytest.raises(Exception) as exc_info:
            validate_patient_token(expired_token_data)
        assert 'expired' in str(exc_info.value).lower()
    
    def test_patient_scope_required(self):
        """Test that system scope cannot access patient API"""
        from app.fhir.auth.patient_auth import validate_patient_token
        
        system_token_data = {
            'scope': 'system/ClaimResponse.read',
            'exp': (datetime.now() + timedelta(hours=1)).timestamp()
        }
        
        with pytest.raises(Exception) as exc_info:
            validate_patient_token(system_token_data)
        assert 'patient scope required' in str(exc_info.value).lower()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

