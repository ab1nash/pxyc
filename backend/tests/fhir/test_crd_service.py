"""
Tests for Coverage Requirements Discovery (CRD) Service
"""
import pytest
import requests_mock
from unittest.mock import MagicMock, patch
from app.services.crd_service import CRDService
from app.models.payer import Payer
from app.models.database_models import Patient


@pytest.fixture
def mock_db():
    """Mock database session"""
    db = MagicMock()
    return db


@pytest.fixture
def mock_payer(mock_db):
    """Mock payer with CRD endpoint"""
    payer = Payer(
        id='test_payer',
        name='Test Insurance',
        payer_fhir_endpoint_crd='https://test-payer.com/fhir/cds-services',
        payer_fhir_endpoint_pas='https://test-payer.com/fhir',
        payer_auth_server_endpoint='https://test-payer.com/oauth/token',
        supported_workflows=['CRD', 'PAS'],
        requires_pre_auth_codes=['90834', '90837']
    )
    mock_db.query().filter().first.return_value = payer
    return payer


@pytest.fixture
def mock_patient():
    """Mock patient"""
    patient = Patient(
        id='patient-123',
        first_name='John',
        last_name='Doe',
        date_of_birth='1980-01-01',
        gender='M',
        insurance_name='Test Insurance',
        policy_number='POL123',
        subscriber_id='SUB123',
        relationship_to_subscriber='self',
        effective_date='2024-01-01',
        state='CA'
    )
    return patient


@pytest.fixture
def crd_service(mock_db):
    """CRD service instance"""
    return CRDService(mock_db)


class TestCRDService:
    """Test CRD service functionality"""
    
    def test_pa_required_via_cds_hook(self, crd_service, mock_db, mock_payer, mock_patient, requests_mock):
        """Test 1: PA required returned via CDS Hooks"""
        # Arrange
        mock_db.query().filter().first.side_effect = [mock_payer, mock_patient]
        
        # Mock CDS Hooks response indicating PA required
        cds_response = {
            "cards": [
                {
                    "summary": "Prior Authorization Required",
                    "detail": "Service 90834 requires prior authorization for this payer",
                    "indicator": "warning",
                    "source": {
                        "label": "Test Payer"
                    }
                }
            ]
        }
        
        requests_mock.post(
            'https://test-payer.com/fhir/cds-services/appointment-book',
            json=cds_response,
            status_code=200
        )
        
        # Act
        pa_required, reason, card_details = crd_service.check_pa_requirement(
            patient_id='patient-123',
            payer_id='test_payer',
            provider_id='provider-1',
            service_code='90834'
        )
        
        # Assert
        assert pa_required is True
        assert 'prior authorization' in reason.lower() or 'authorization' in reason.lower()
        assert card_details is not None
    
    def test_no_pa_required_via_cds_hook(self, crd_service, mock_db, mock_payer, mock_patient, requests_mock):
        """Test 2: No PA required returned via CDS Hooks"""
        # Arrange
        mock_db.query().filter().first.side_effect = [mock_payer, mock_patient]
        
        # Mock CDS Hooks response with no PA requirement
        cds_response = {
            "cards": [
                {
                    "summary": "No special requirements",
                    "detail": "Service can proceed without additional authorization",
                    "indicator": "info"
                }
            ]
        }
        
        requests_mock.post(
            'https://test-payer.com/fhir/cds-services/appointment-book',
            json=cds_response,
            status_code=200
        )
        
        # Act
        pa_required, reason, card_details = crd_service.check_pa_requirement(
            patient_id='patient-123',
            payer_id='test_payer',
            provider_id='provider-1',
            service_code='90791'  # Different code not in requires_pre_auth_codes
        )
        
        # Assert
        assert pa_required is False
    
    def test_fallback_to_static_config_on_cds_error(self, crd_service, mock_db, mock_payer, mock_patient, requests_mock):
        """Test 3: Falls back to static config when CDS service fails"""
        # Arrange
        mock_db.query().filter().first.side_effect = [mock_payer, mock_patient]
        
        # Mock CDS Hooks failure
        requests_mock.post(
            'https://test-payer.com/fhir/cds-services/appointment-book',
            status_code=500
        )
        
        # Act
        pa_required, reason, card_details = crd_service.check_pa_requirement(
            patient_id='patient-123',
            payer_id='test_payer',
            provider_id='provider-1',
            service_code='90834'  # In requires_pre_auth_codes
        )
        
        # Assert
        assert pa_required is True
        assert '90834' in reason
        assert 'CRD unavailable' in reason or 'failed' in reason.lower()
    
    def test_static_config_only_when_no_crd_endpoint(self, crd_service, mock_db, mock_patient):
        """Test 4: Uses static config when payer has no CRD endpoint"""
        # Arrange - payer without CRD endpoint
        payer_no_crd = Payer(
            id='payer_no_crd',
            name='Static Payer',
            payer_fhir_endpoint_crd=None,  # No CRD endpoint
            supported_workflows=['PAS'],
            requires_pre_auth_codes=['90834']
        )
        mock_db.query().filter().first.side_effect = [payer_no_crd, mock_patient]
        
        # Act
        pa_required, reason, card_details = crd_service.check_pa_requirement(
            patient_id='patient-123',
            payer_id='payer_no_crd',
            provider_id='provider-1',
            service_code='90834'
        )
        
        # Assert
        assert pa_required is True
        assert '90834' in reason
        assert card_details is None  # No CDS card since no CDS call made
    
    def test_payer_not_found(self, crd_service, mock_db):
        """Test 5: Handles missing payer gracefully"""
        # Arrange - no payer found
        mock_db.query().filter().first.return_value = None
        
        # Act
        pa_required, reason, card_details = crd_service.check_pa_requirement(
            patient_id='patient-123',
            payer_id='nonexistent_payer',
            provider_id='provider-1',
            service_code='90834'
        )
        
        # Assert
        assert pa_required is False
        assert 'not found' in reason.lower()

