"""
Tests for Patient Pre-Authorization functionality
"""
import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient

from app.database import get_db
from app.services.patient_service import PatientService
from app.models.database_models import Patient, PreAuthorization, ServiceType


class TestPatientPreAuths:
    """Test patient pre-authorization functionality"""

    @pytest.fixture
    def mock_db_session(self):
        """Mock database session"""
        return Mock()

    @pytest.fixture
    def patient_service(self, mock_db_session):
        """Patient service with mocked database"""
        return PatientService(mock_db_session)

    @pytest.fixture
    def sample_patients(self):
        """Sample patient data for testing"""
        return [
            Patient(
                id="patient-1",
                first_name="John",
                last_name="Doe",
                date_of_birth="1985-03-15",
                gender="M",
                phone="555-123-4567",
                email="john.doe@email.com",
                address="123 Main St",
                city="Anytown",
                state="CA",
                zip_code="12345",
                insurance_name="Blue Cross Blue Shield",
                policy_number="BC123456789",
                subscriber_id="SUB123456",
                relationship_to_subscriber="self",
                effective_date="2024-01-01",
                expiration_date="2024-12-31",
                notes="Test patient 1",
                clinic_id="default_clinic",
                created_by="admin",
                created_at=datetime.now(),
                updated_at=datetime.now()
            ),
            Patient(
                id="patient-2",
                first_name="Jane",
                last_name="Smith",
                date_of_birth="1990-07-22",
                gender="F",
                phone="555-123-4569",
                email="jane.smith@email.com",
                address="456 Oak Ave",
                city="Somewhere",
                state="NY",
                zip_code="67890",
                insurance_name="Aetna",
                policy_number="AET987654321",
                subscriber_id="SUB789012",
                relationship_to_subscriber="self",
                effective_date="2024-01-01",
                expiration_date="2024-12-31",
                notes="Test patient 2",
                clinic_id="default_clinic",
                created_by="admin",
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
        ]

    @pytest.fixture
    def sample_pre_auths(self):
        """Sample pre-authorization data for testing"""
        today = datetime.now().date()
        return [
            PreAuthorization(
                id="preauth-1",
                patient_id="patient-1",
                clinic_id="default_clinic",
                auth_number="AUTH001",
                service_type=ServiceType.INDIVIDUAL_THERAPY,
                approved_sessions=12,
                used_sessions=3,
                start_date="2024-01-01",
                end_date="2024-06-30",  # Expired
                is_active=True,
                payer_name="Blue Cross Blue Shield",
                created_at=datetime.now(),
                updated_at=datetime.now()
            ),
            PreAuthorization(
                id="preauth-2",
                patient_id="patient-2",
                clinic_id="default_clinic",
                auth_number="AUTH002",
                service_type=ServiceType.INDIVIDUAL_THERAPY,
                approved_sessions=12,
                used_sessions=9,
                start_date=(today - timedelta(days=80)).strftime("%Y-%m-%d"),
                end_date=(today + timedelta(days=10)).strftime("%Y-%m-%d"),  # Expiring soon
                is_active=True,
                payer_name="Aetna",
                created_at=datetime.now(),
                updated_at=datetime.now()
            ),
            PreAuthorization(
                id="preauth-3",
                patient_id="patient-1",
                clinic_id="default_clinic",
                auth_number="AUTH003",
                service_type=ServiceType.GROUP_THERAPY,
                approved_sessions=8,
                used_sessions=2,
                start_date=(today - timedelta(days=30)).strftime("%Y-%m-%d"),
                end_date=(today + timedelta(days=60)).strftime("%Y-%m-%d"),  # Active
                is_active=True,
                payer_name="Blue Cross Blue Shield",
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
        ]

    def test_get_patients_with_pre_auths(self, patient_service, sample_patients, sample_pre_auths):
        """Test getting patients with pre-authorizations included"""
        # Mock the get_patients method
        patient_service.get_patients = Mock(return_value=sample_patients)
        
        # Mock the get_patient_pre_auths method
        def mock_get_patient_pre_auths(patient_id, clinic_id, active_only=False):
            return [pa for pa in sample_pre_auths if pa.patient_id == patient_id]
        
        patient_service.get_patient_pre_auths = Mock(side_effect=mock_get_patient_pre_auths)
        
        # Call the method
        result = patient_service.get_patients_with_pre_auths("default_clinic")
        
        # Assertions
        assert len(result) == 2
        
        # Check patient 1 (has 2 pre-auths)
        patient_1 = next(p for p in result if p["id"] == "patient-1")
        assert patient_1["demographics"]["first_name"] == "John"
        assert patient_1["demographics"]["last_name"] == "Doe"
        assert len(patient_1["pre_auths"]) == 2
        
        # Check pre-auth details for patient 1
        pre_auth_1 = next(pa for pa in patient_1["pre_auths"] if pa["auth_number"] == "AUTH001")
        assert pre_auth_1["service_type"] == "individual_therapy"
        assert pre_auth_1["approved_sessions"] == 12
        assert pre_auth_1["used_sessions"] == 3
        assert pre_auth_1["is_active"] == True
        
        # Check patient 2 (has 1 pre-auth)
        patient_2 = next(p for p in result if p["id"] == "patient-2")
        assert patient_2["demographics"]["first_name"] == "Jane"
        assert len(patient_2["pre_auths"]) == 1
        
        # Verify get_patient_pre_auths was called for each patient
        assert patient_service.get_patient_pre_auths.call_count == 2

    def test_pre_auth_data_structure(self, patient_service, sample_patients, sample_pre_auths):
        """Test that pre-auth data is properly structured"""
        patient_service.get_patients = Mock(return_value=sample_patients[:1])
        patient_service.get_patient_pre_auths = Mock(return_value=sample_pre_auths[:1])
        
        result = patient_service.get_patients_with_pre_auths("default_clinic")
        
        pre_auth = result[0]["pre_auths"][0]
        
        # Check all required fields are present
        required_fields = [
            "id", "auth_number", "service_type", "approved_sessions", 
            "used_sessions", "start_date", "end_date", "is_active", 
            "payer_name", "created_at", "updated_at"
        ]
        
        for field in required_fields:
            assert field in pre_auth, f"Missing field: {field}"
        
        # Check data types
        assert isinstance(pre_auth["approved_sessions"], int)
        assert isinstance(pre_auth["used_sessions"], int)
        assert isinstance(pre_auth["is_active"], bool)
        assert isinstance(pre_auth["auth_number"], str)

    def test_empty_pre_auths(self, patient_service, sample_patients):
        """Test handling of patients with no pre-authorizations"""
        patient_service.get_patients = Mock(return_value=sample_patients)
        patient_service.get_patient_pre_auths = Mock(return_value=[])
        
        result = patient_service.get_patients_with_pre_auths("default_clinic")
        
        # All patients should have empty pre_auths arrays
        for patient in result:
            assert patient["pre_auths"] == []

    def test_inactive_pre_auths_included(self, patient_service, sample_patients):
        """Test that inactive pre-auths are included when active_only=False"""
        # Create an inactive pre-auth
        inactive_pre_auth = PreAuthorization(
            id="preauth-inactive",
            patient_id="patient-1",
            clinic_id="default_clinic",
            auth_number="AUTH_INACTIVE",
            service_type=ServiceType.INDIVIDUAL_THERAPY,
            approved_sessions=10,
            used_sessions=10,
            start_date="2024-01-01",
            end_date="2024-03-31",
            is_active=False,  # Inactive
            payer_name="Test Insurance",
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        patient_service.get_patients = Mock(return_value=sample_patients[:1])
        patient_service.get_patient_pre_auths = Mock(return_value=[inactive_pre_auth])
        
        result = patient_service.get_patients_with_pre_auths("default_clinic")
        
        # Verify inactive pre-auth is included
        pre_auths = result[0]["pre_auths"]
        assert len(pre_auths) == 1
        assert pre_auths[0]["is_active"] == False
        assert pre_auths[0]["auth_number"] == "AUTH_INACTIVE"


class TestPreAuthCategorization:
    """Test pre-authorization categorization logic"""

    def test_categorize_pre_auths_by_status(self):
        """Test categorizing pre-auths by expiry status"""
        from datetime import datetime, timedelta
        
        today = datetime.now().date()
        
        # Create test pre-auths with different expiry dates
        test_pre_auths = [
            {
                "id": "expired-1",
                "end_date": (today - timedelta(days=5)).strftime("%Y-%m-%d"),  # 5 days ago
                "is_active": True
            },
            {
                "id": "expiring-1", 
                "end_date": (today + timedelta(days=5)).strftime("%Y-%m-%d"),  # 5 days from now
                "is_active": True
            },
            {
                "id": "expiring-2",
                "end_date": (today + timedelta(days=25)).strftime("%Y-%m-%d"),  # 25 days from now
                "is_active": True
            },
            {
                "id": "active-1",
                "end_date": (today + timedelta(days=60)).strftime("%Y-%m-%d"),  # 60 days from now
                "is_active": True
            },
            {
                "id": "inactive-1",
                "end_date": (today + timedelta(days=10)).strftime("%Y-%m-%d"),  # Would be expiring but inactive
                "is_active": False
            }
        ]
        
        # Categorize pre-auths
        def calculate_days_difference(end_date, start_date):
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            start = start_date
            return (end - start).days
        
        expired = []
        expiring = []
        active = []
        
        for pa in test_pre_auths:
            if not pa["is_active"]:
                continue
                
            days_until_expiry = calculate_days_difference(pa["end_date"], today)
            
            if days_until_expiry < 0:
                expired.append(pa)
            elif days_until_expiry <= 30:
                expiring.append(pa)
            else:
                active.append(pa)
        
        # Assertions
        assert len(expired) == 1
        assert expired[0]["id"] == "expired-1"
        
        assert len(expiring) == 2
        assert expiring[0]["id"] == "expiring-1"
        assert expiring[1]["id"] == "expiring-2"
        
        assert len(active) == 1
        assert active[0]["id"] == "active-1"

    def test_edge_cases_categorization(self):
        """Test edge cases in pre-auth categorization"""
        from datetime import datetime, timedelta
        
        today = datetime.now().date()
        
        # Test edge cases
        edge_cases = [
            {
                "id": "exactly-30-days",
                "end_date": (today + timedelta(days=30)).strftime("%Y-%m-%d"),
                "is_active": True
            },
            {
                "id": "exactly-0-days",
                "end_date": today.strftime("%Y-%m-%d"),
                "is_active": True
            },
            {
                "id": "exactly-1-day-ago",
                "end_date": (today - timedelta(days=1)).strftime("%Y-%m-%d"),
                "is_active": True
            }
        ]
        
        def calculate_days_difference(end_date, start_date):
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            start = start_date
            return (end - start).days
        
        expired = []
        expiring = []
        active = []
        
        for pa in edge_cases:
            if not pa["is_active"]:
                continue
                
            days_until_expiry = calculate_days_difference(pa["end_date"], today)
            
            if days_until_expiry < 0:
                expired.append(pa)
            elif days_until_expiry <= 30:
                expiring.append(pa)
            else:
                active.append(pa)
        
        # Assertions for edge cases
        assert len(expired) == 1
        assert expired[0]["id"] == "exactly-1-day-ago"
        
        assert len(expiring) == 2
        expiring_ids = [pa["id"] for pa in expiring]
        assert "exactly-30-days" in expiring_ids
        assert "exactly-0-days" in expiring_ids
        
        assert len(active) == 0


class TestPatientPreAuthAPI:
    """Test patient pre-authorization API endpoints"""

    @pytest.fixture
    def client(self):
        """Test client"""
        try:
            from app.main import app
            return TestClient(app)
        except ImportError:
            pytest.skip("App module not available for API testing")

    @pytest.mark.api
    def test_get_patients_with_pre_auths_api(self, client):
        """Test GET /api/v1/patients/ endpoint with pre-auths"""
        # This test requires a running database with sample data
        response = client.get("/api/v1/patients/?clinic_id=default_clinic&include_pre_auths=true")
        
        # Should return 200
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        
        # Check that patients have pre_auths field
        for patient in data:
            assert "pre_auths" in patient
            assert isinstance(patient["pre_auths"], list)
            
            # Check pre-auth structure if any exist
            for pre_auth in patient["pre_auths"]:
                required_fields = [
                    "id", "auth_number", "service_type", "approved_sessions",
                    "used_sessions", "start_date", "end_date", "is_active"
                ]
                for field in required_fields:
                    assert field in pre_auth

    @pytest.mark.api
    def test_get_patients_without_pre_auths_api(self, client):
        """Test GET /api/v1/patients/ endpoint without pre-auths"""
        response = client.get("/api/v1/patients/?clinic_id=default_clinic&include_pre_auths=false")
        
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        
        # Check that patients have empty pre_auths arrays
        for patient in data:
            assert "pre_auths" in patient
            assert patient["pre_auths"] == []

    @pytest.mark.api
    def test_get_patients_default_behavior(self, client):
        """Test that include_pre_auths defaults to true"""
        response = client.get("/api/v1/patients/?clinic_id=default_clinic")
        
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        
        # Should include pre-auths by default
        for patient in data:
            assert "pre_auths" in patient
            assert isinstance(patient["pre_auths"], list)
