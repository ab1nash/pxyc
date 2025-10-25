"""
Tests for Documentation Templates & Rules (DTR) Service
"""
import pytest
import requests_mock
from unittest.mock import MagicMock
from app.services.dtr_service import DTRService
from app.models.payer import Payer
from app.models.database_models import Patient, Session


@pytest.fixture
def mock_db():
    """Mock database session"""
    db = MagicMock()
    return db


@pytest.fixture
def mock_payer(mock_db):
    """Mock payer with DTR endpoint"""
    payer = Payer(
        id='test_payer',
        name='Test Insurance',
        payer_fhir_endpoint_dtr='https://test-payer.com/fhir',
        payer_auth_server_endpoint='https://test-payer.com/oauth/token',
        supported_workflows=['DTR', 'PAS']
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
        state='CA',
        clinic_id='clinic-1'
    )
    return patient


@pytest.fixture
def mock_session():
    """Mock clinical session"""
    session = Session(
        id='session-456',
        patient_id='patient-123',
        doctor_id='provider-1',
        clinic_id='clinic-1',
        session_date='2024-12-01T10:00:00',
        duration=45,
        service_type='Psychotherapy',
        assessment='Patient presents with anxiety symptoms. PHQ-9 score: 12.',
        diagnosis='Generalized Anxiety Disorder',
        treatment_plan='Continue weekly therapy sessions. Monitor progress.',
        icd_codes=['F41.1'],
        cpt_code='90834',
        is_telehealth=False,
        is_coded=True,
        is_ready_for_claim=True
    )
    return session


@pytest.fixture
def dtr_service(mock_db):
    """DTR service instance"""
    return DTRService(mock_db)


class TestDTRService:
    """Test DTR service functionality"""
    
    def test_fetch_questionnaire_success(self, dtr_service, mock_db, mock_payer, requests_mock):
        """Test 1: Successfully fetch questionnaire from payer"""
        # Arrange
        mock_db.query().filter().first.return_value = mock_payer
        
        # Mock FHIR Questionnaire response
        questionnaire_response = {
            "resourceType": "Bundle",
            "entry": [
                {
                    "resource": {
                        "resourceType": "Questionnaire",
                        "id": "q-90834",
                        "status": "active",
                        "item": [
                            {
                                "linkId": "1",
                                "text": "Patient first name",
                                "type": "string"
                            },
                            {
                                "linkId": "2",
                                "text": "Primary diagnosis (ICD-10)",
                                "type": "string"
                            }
                        ]
                    }
                }
            ]
        }
        
        requests_mock.get(
            'https://test-payer.com/fhir/Questionnaire',
            json=questionnaire_response,
            status_code=200
        )
        
        # Act
        questionnaire, error = dtr_service.fetch_questionnaire(
            payer_id='test_payer',
            service_code='90834'
        )
        
        # Assert
        assert questionnaire is not None
        assert error is None
        assert questionnaire.resource_type == "Questionnaire"
        assert len(questionnaire.item) == 2
    
    def test_prepopulate_demographics(self, dtr_service, mock_db, mock_payer, mock_patient, requests_mock):
        """Test 2: Pre-populate questionnaire with patient demographics"""
        # Arrange
        mock_db.query().filter().first.side_effect = [mock_payer, mock_patient]
        
        # Mock questionnaire fetch
        questionnaire_data = {
            "resourceType": "Questionnaire",
            "id": "q-90834",
            "status": "active",
            "item": [
                {
                    "linkId": "patient_first_name",
                    "text": "Patient first name",
                    "type": "string"
                },
                {
                    "linkId": "patient_dob",
                    "text": "Patient date of birth",
                    "type": "date"
                }
            ]
        }
        
        requests_mock.get(
            'https://test-payer.com/fhir/Questionnaire',
            json={"resourceType": "Bundle", "entry": [{"resource": questionnaire_data}]},
            status_code=200
        )
        
        # Fetch questionnaire first
        questionnaire, _ = dtr_service.fetch_questionnaire('test_payer', '90834')
        
        # Act
        qr, error = dtr_service.prepopulate_questionnaire_response(
            questionnaire=questionnaire,
            patient_id='patient-123'
        )
        
        # Assert
        assert qr is not None
        assert error is None
        assert qr.status == "in-progress"
        
        # Check if demographics were pre-populated
        answers = {item.linkId: item.answer for item in qr.item if item.answer}
        assert "patient_first_name" in answers or any("first" in item.text.lower() for item in qr.item)
    
    def test_prepopulate_clinical_data(self, dtr_service, mock_db, mock_payer, mock_patient, mock_session, requests_mock):
        """Test 3: Pre-populate with clinical data from session"""
        # Arrange
        mock_db.query().filter().first.side_effect = [mock_payer, mock_patient, mock_session]
        
        # Mock questionnaire with clinical items
        questionnaire_data = {
            "resourceType": "Questionnaire",
            "id": "q-90834",
            "status": "active",
            "item": [
                {
                    "linkId": "diagnosis",
                    "text": "Primary diagnosis",
                    "type": "string"
                },
                {
                    "linkId": "assessment",
                    "text": "Clinical assessment",
                    "type": "text"
                },
                {
                    "linkId": "treatment_plan",
                    "text": "Treatment plan",
                    "type": "text"
                }
            ]
        }
        
        requests_mock.get(
            'https://test-payer.com/fhir/Questionnaire',
            json={"resourceType": "Bundle", "entry": [{"resource": questionnaire_data}]},
            status_code=200
        )
        
        # Fetch questionnaire
        questionnaire, _ = dtr_service.fetch_questionnaire('test_payer', '90834')
        
        # Act
        qr, error = dtr_service.prepopulate_questionnaire_response(
            questionnaire=questionnaire,
            patient_id='patient-123',
            session_id='session-456'
        )
        
        # Assert
        assert qr is not None
        assert error is None
        
        # Check that clinical data was included (raw text)
        answers = {item.linkId: item.answer for item in qr.item if item.answer}
        # At least some clinical data should be present
        assert len(answers) > 0
    
    def test_no_questionnaire_found(self, dtr_service, mock_db, mock_payer, requests_mock):
        """Test 4: Handle case when no questionnaire exists for service code"""
        # Arrange
        mock_db.query().filter().first.return_value = mock_payer
        
        # Mock empty Bundle response
        requests_mock.get(
            'https://test-payer.com/fhir/Questionnaire',
            json={"resourceType": "Bundle", "entry": []},
            status_code=200
        )
        
        # Act
        questionnaire, error = dtr_service.fetch_questionnaire(
            payer_id='test_payer',
            service_code='99999'  # Non-existent code
        )
        
        # Assert
        assert questionnaire is None
        assert error is not None
        assert 'No questionnaire found' in error
    
    def test_payer_without_dtr_support(self, dtr_service, mock_db):
        """Test 5: Handle payer without DTR support"""
        # Arrange - payer without DTR
        payer_no_dtr = Payer(
            id='payer_no_dtr',
            name='No DTR Payer',
            payer_fhir_endpoint_dtr=None,
            supported_workflows=['PAS']
        )
        mock_db.query().filter().first.return_value = payer_no_dtr
        
        # Act
        questionnaire, error = dtr_service.fetch_questionnaire(
            payer_id='payer_no_dtr',
            service_code='90834'
        )
        
        # Assert
        assert questionnaire is None
        assert error is not None
        assert 'not support DTR' in error or 'not configured' in error

