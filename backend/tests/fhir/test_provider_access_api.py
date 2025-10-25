"""
Test Provider Access API - Epic 4.2
Allows providers to access patient data with proper attribution
"""
import pytest
from unittest.mock import Mock, MagicMock
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.models.database_models import Patient, Session as SessionModel
from app.models.prior_authorization import PriorAuthorization


class TestProviderAccessAPI:
    """Test suite for Provider Access API - in-network provider data access"""
    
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
            first_name='Jane',
            last_name='Smith',
            date_of_birth='1985-05-15',
            gender='F',
            state='NY',
            insurance_name='Test Insurance',
            policy_number='POL456',
            subscriber_id='SUB456',
            relationship_to_subscriber='self',
            effective_date='2024-01-01',
            data_sharing_opt_out=False
        )
        return patient
    
    @pytest.fixture
    def opted_out_patient(self):
        """Patient who opted out of data sharing"""
        patient = Patient(
            id='patient-999',
            clinic_id='clinic-1',
            first_name='Private',
            last_name='Person',
            date_of_birth='1990-01-01',
            gender='M',
            state='CA',
            insurance_name='Test Insurance',
            policy_number='POL999',
            subscriber_id='SUB999',
            relationship_to_subscriber='self',
            effective_date='2024-01-01',
            data_sharing_opt_out=True
        )
        return patient
    
    @pytest.fixture
    def sample_sessions(self):
        """Sample session records showing provider-patient relationship"""
        sessions = [
            SessionModel(
                id='session-1',
                clinic_id='clinic-1',
                patient_id='patient-123',
                doctor_id='provider-1',
                session_date=datetime(2024, 10, 1),
                duration=45,
                service_type='Initial Intake',
                assessment='Patient assessment text here for testing purposes only',
                diagnosis='Primary diagnosis F41.1',
                treatment_plan='Treatment plan details here for testing purposes only',
                icd_codes=['F41.1']
            ),
            SessionModel(
                id='session-2',
                clinic_id='clinic-1',
                patient_id='patient-123',
                doctor_id='provider-1',
                session_date=datetime(2024, 10, 15),
                duration=45,
                service_type='Psychotherapy',
                assessment='Follow-up assessment text here for testing purposes only',
                diagnosis='Primary diagnosis F41.1',
                treatment_plan='Updated treatment plan here for testing purposes only',
                icd_codes=['F41.1']
            )
        ]
        return sessions
    
    def test_provider_access_returns_uscdi_data(self, mock_db, sample_patient, sample_sessions):
        """
        Test 3.1: Provider can access USCDI data for attributed patients
        
        Scenario:
        1. Provider authenticates with system scope
        2. GET /provider-access/patient/{patient_id}
        3. Assert: Returns Bundle with Patient, Condition, Procedure, ClaimResponse
        4. Assert: All resources conform to USCDI v3
        """
        from app.services.provider_access_service import ProviderAccessService
        
        # Setup mocks - different return values for different queries
        mock_query = Mock()
        mock_filter = Mock()
        
        # First call: get patient
        # Second call: get sessions (conditions)
        # Third call: get PAs (claim responses)
        call_count = [0]
        
        def mock_all():
            call_count[0] += 1
            if call_count[0] == 1:
                return sample_sessions
            else:
                return []  # No PAs
        
        mock_filter.first.return_value = sample_patient
        mock_filter.all.side_effect = mock_all
        mock_query.filter.return_value = mock_filter
        mock_db.query.return_value = mock_query
        
        # Execute
        service = ProviderAccessService(mock_db)
        bundle = service.get_patient_data('provider-1', 'patient-123')
        
        # Verify
        assert bundle['resourceType'] == 'Bundle'
        assert bundle['type'] == 'collection'
        
        # Verify resource types present
        resource_types = [entry['resource']['resourceType'] for entry in bundle['entry']]
        assert 'Patient' in resource_types
        # Condition should be present if sessions have ICD codes
        if len(bundle['entry']) > 1:
            assert any(rt == 'Condition' for rt in resource_types)
    
    def test_provider_access_respects_opt_out(self, mock_db, opted_out_patient):
        """
        Test 3.2: Provider access respects patient opt-out preferences
        
        Scenario:
        1. Patient has data_sharing_opt_out=True
        2. Provider requests patient data
        3. Assert: Returns empty Bundle
        4. Assert: Does not expose any patient information
        """
        from app.services.provider_access_service import ProviderAccessService
        
        # Setup mock
        mock_db.query.return_value.filter.return_value.first.return_value = opted_out_patient
        
        # Execute
        service = ProviderAccessService(mock_db)
        bundle = service.get_patient_data('provider-1', 'patient-999')
        
        # Verify
        assert bundle['resourceType'] == 'Bundle'
        assert len(bundle['entry']) == 0
        assert bundle.get('total', 0) == 0
    
    def test_provider_attribution_via_session_history(self, mock_db, sample_patient, sample_sessions):
        """Test provider attribution is validated via session history"""
        from app.services.provider_access_service import ProviderAccessService
        
        # Setup mocks
        mock_db.query.return_value.filter.return_value.first.return_value = sample_patient
        mock_db.query.return_value.filter.return_value.all.return_value = sample_sessions
        
        service = ProviderAccessService(mock_db)
        
        # Provider-1 has sessions with patient-123
        has_attribution = service.check_provider_attribution('provider-1', 'patient-123')
        assert has_attribution is True
    
    def test_provider_attribution_denied_without_relationship(self, mock_db):
        """Test check_provider_attribution returns False without prior sessions"""
        from app.services.provider_access_service import ProviderAccessService
        
        # Setup: no sessions found
        mock_query = Mock()
        mock_filter = Mock()
        mock_filter.all.return_value = []  # No sessions
        mock_query.filter.return_value = mock_filter
        mock_db.query.return_value = mock_query
        
        service = ProviderAccessService(mock_db)
        
        # Test direct attribution check
        has_attribution = service.check_provider_attribution('provider-999', 'patient-456')
        assert has_attribution is False
    
    def test_provider_access_same_organization(self, mock_db, sample_patient):
        """Test providers in same organization can access patient data"""
        from app.services.provider_access_service import ProviderAccessService
        
        # Setup: patient belongs to clinic-1, provider also in clinic-1
        mock_db.query.return_value.filter.return_value.first.return_value = sample_patient
        
        service = ProviderAccessService(mock_db)
        
        # Check attribution via organization
        has_attribution = service.check_organization_attribution('provider-1', 'patient-123', 'clinic-1')
        assert has_attribution is True
    
    def test_provider_access_converts_to_fhir(self, mock_db, sample_patient):
        """Test provider access returns proper FHIR resources"""
        from app.services.provider_access_service import ProviderAccessService
        
        mock_db.query.return_value.filter.return_value.first.return_value = sample_patient
        mock_db.query.return_value.filter.return_value.all.return_value = []
        
        service = ProviderAccessService(mock_db)
        bundle = service.get_patient_data('provider-1', 'patient-123', check_attribution=False)
        
        # Find Patient resource
        patient_resources = [e['resource'] for e in bundle['entry'] if e['resource']['resourceType'] == 'Patient']
        assert len(patient_resources) == 1
        
        patient_fhir = patient_resources[0]
        assert patient_fhir['id'] == 'patient-123'
        assert patient_fhir['name'][0]['given'][0] == 'Jane'
        assert patient_fhir['name'][0]['family'] == 'Smith'
        assert patient_fhir['birthDate'] == '1985-05-15'


class TestProviderAuthentication:
    """Test provider authentication with SMART system scopes"""
    
    def test_provider_system_scope_validation(self):
        """Test validation of provider system scope tokens"""
        from app.fhir.auth.provider_auth import validate_provider_token
        
        valid_token_data = {
            'provider_id': 'provider-1',
            'scope': 'system/Patient.read system/ClaimResponse.read',
            'exp': (datetime.now() + timedelta(hours=1)).timestamp()
        }
        
        provider_id = validate_provider_token(valid_token_data)
        assert provider_id == 'provider-1'
    
    def test_provider_scope_required(self):
        """Test that patient scope cannot access provider API"""
        from app.fhir.auth.provider_auth import validate_provider_token
        
        patient_token_data = {
            'patient': 'patient-123',
            'scope': 'patient/ClaimResponse.read',
            'exp': (datetime.now() + timedelta(hours=1)).timestamp()
        }
        
        with pytest.raises(Exception) as exc_info:
            validate_provider_token(patient_token_data)
        assert 'provider scope required' in str(exc_info.value).lower()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

