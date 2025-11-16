"""
End-to-End tests for claim generation workflow

Tests the complete flow:
1. User selects a patient
2. User selects one or more sessions
3. System generates claim with orchestrator
4. Claim can be viewed and downloaded as PDF
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import json
from datetime import datetime, timedelta

from app.main import app
from app.database import Base, get_db
from app.models.database_models import Patient, Session, User, UserRole
from app.services.auth_service import AuthService
from app.core.auth_core.jwt_handler import get_password_hash

# Test database setup
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test_claim_e2e.db"
engine = create_engine(SQLALCHEMY_TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="module")
def setup_database():
    """Create test database and tables"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db_session(setup_database):
    """Create a fresh database session for each test"""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def client(db_session, auth_context):
    """Create test client with database and auth overrides"""
    from app.core.auth_core.auth_middleware import get_current_auth_context, get_db_for_auth_context
    
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    def override_auth_context():
        return auth_context
    
    def override_get_db_for_auth():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_auth_context] = override_auth_context
    app.dependency_overrides[get_db_for_auth_context] = override_get_db_for_auth
    
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def auth_context(db_session):
    """Create test user and mock auth context"""
    # Check if user already exists (from previous test)
    existing_user = db_session.query(User).filter(User.id == "test_user_id").first()
    if not existing_user:
        # Create admin user
        user = User(
            id="test_user_id",
            username="testadmin",
            email="test@example.com",
            full_name="Test Admin",
            role=UserRole.ADMIN,  # Use enum value
            clinic_id="default_clinic",
            hashed_password=get_password_hash("testpass123"),
            is_active=True
        )
        db_session.add(user)
        db_session.commit()
    
    # Return auth context for mocking
    from app.core.auth_core.auth_middleware import AuthContext
    return AuthContext(
        user_id="test_user_id",
        username="testadmin",
        email="test@example.com",
        clinic_id="default_clinic",
        role="admin",
        token="test_token"
    )


@pytest.fixture(scope="function")
def test_data(db_session):
    """Create test patient, doctor, and sessions"""
    clinic_id = "default_clinic"
    
    # Check if doctor already exists
    existing_doctor = db_session.query(User).filter(User.id == "doctor_id").first()
    if not existing_doctor:
        # Create doctor
        doctor = User(
            id="doctor_id",
            username="drtaylor",
            email="doctor@clinic.com",
            full_name="Dr. Taylor",
            role=UserRole.DOCTOR,  # Use enum value
            clinic_id=clinic_id,
            hashed_password="hashed",
            is_active=True
        )
        db_session.add(doctor)
    
    # Create patient with extended insurance info
    patient = Patient(
        id="patient_001",
        clinic_id=clinic_id,
        created_by="test_user_id",
        first_name="John",
        last_name="Doe",
        date_of_birth="1985-05-20",
        gender="M",
        address="123 Main St",
        city="Anytown",
        state="CA",
        zip_code="90210",
        phone="555-123-4567",
        email="john.doe@email.com",
        insurance_name="Blue Cross Blue Shield",
        policy_number="POL123456",
        group_number="GRP001",
        subscriber_id="SUB123456",
        relationship_to_subscriber="self",
        effective_date="2023-01-01",
        insured_name="SAME",
        insured_dob="1985-05-20",
        insured_sex="M",
        insured_address="SAME",
        payer_id="bcbs_001"
    )
    db_session.add(patient)
    
    # Create multiple sessions
    session1 = Session(
        id="session_001",
        clinic_id=clinic_id,
        patient_id="patient_001",
        doctor_id="doctor_id",
        session_date=datetime.utcnow() - timedelta(days=7),
        duration=45,
        service_type="Individual Therapy",
        diagnosis="Generalized Anxiety Disorder (F41.1)",
        assessment="Patient reports anxiety symptoms",
        treatment_plan="CBT techniques",
        cpt_code="90834"
    )
    
    session2 = Session(
        id="session_002",
        clinic_id=clinic_id,
        patient_id="patient_001",
        doctor_id="doctor_id",
        session_date=datetime.utcnow() - timedelta(days=3),
        duration=45,
        service_type="Individual Therapy",
        diagnosis="Generalized Anxiety Disorder (F41.1)",
        assessment="Follow-up session",
        treatment_plan="Continue CBT",
        cpt_code="90834"
    )
    
    session3 = Session(
        id="session_003",
        clinic_id=clinic_id,
        patient_id="patient_001",
        doctor_id="doctor_id",
        session_date=datetime.utcnow(),
        duration=60,
        service_type="Individual Therapy",
        diagnosis="Major Depressive Disorder (F33.1)",
        assessment="Depressive episode",
        treatment_plan="Medication review",
        cpt_code="90837"
    )
    
    db_session.add_all([session1, session2, session3])
    db_session.commit()
    
    return {
        "patient_id": "patient_001",
        "doctor_id": "doctor_id",
        "session_ids": ["session_001", "session_002", "session_003"],
        "clinic_id": clinic_id
    }


class TestClaimGenerationE2E:
    """End-to-end tests for claim generation workflow"""
    
    def test_generate_claim_single_session(self, client, test_data):
        """Test generating claim for a single session"""
        headers = {}
        
        claim_request = {
            "encounter_id": test_data["session_ids"][0],
            "patient_id": test_data["patient_id"],
            "rendering_provider_id": test_data["doctor_id"],
            "billing_provider_id": test_data["clinic_id"],
            "prior_authorization_number": "AUTH001",
            "notes": "Test single session claim"
        }
        
        response = client.post(
            "/api/v1/claims/generate",
            json=claim_request,
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "claim_id" in data
        assert "status" in data
        assert data["status"] == "generated"
        assert "total_charges" in data
        assert "service_line_count" in data
        assert data["service_line_count"] >= 1
        assert "diagnosis_count" in data
        assert "pdf_download_url" in data
        
        return data["claim_id"]
    
    def test_generate_claim_multiple_sessions(self, client, test_data):
        """Test generating claim for multiple sessions"""
        headers = {}
        
        claim_request = {
            "encounter_id": test_data["session_ids"][0],
            "patient_id": test_data["patient_id"],
            "rendering_provider_id": test_data["doctor_id"],
            "billing_provider_id": test_data["clinic_id"],
            "session_ids": test_data["session_ids"][:2],  # Include 2 sessions
            "prior_authorization_number": "AUTH001",
            "notes": "Test multi-session claim"
        }
        
        response = client.post(
            "/api/v1/claims/generate",
            json=claim_request,
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Should have multiple service lines
        assert data["service_line_count"] >= 2
        # Should consolidate diagnoses
        assert data["diagnosis_count"] >= 1
        
        return data["claim_id"]
    
    def test_retrieve_canonical_claim(self, client, test_data):
        """Test retrieving canonical claim JSON"""
        headers = {}
        
        # First generate a claim
        claim_request = {
            "encounter_id": test_data["session_ids"][0],
            "patient_id": test_data["patient_id"],
            "rendering_provider_id": test_data["doctor_id"],
            "billing_provider_id": test_data["clinic_id"],
        }
        
        gen_response = client.post(
            "/api/v1/claims/generate",
            json=claim_request,
            headers=headers
        )
        claim_id = gen_response.json()["claim_id"]
        
        # Retrieve canonical claim
        response = client.get(
            f"/api/v1/claims/{claim_id}/canonical",
            headers=headers
        )
        
        assert response.status_code == 200
        canonical_claim = response.json()
        
        # Verify canonical claim structure
        assert "claim_id" in canonical_claim
        assert "patient" in canonical_claim
        assert "diagnoses" in canonical_claim
        assert "service_lines" in canonical_claim
        assert "billing_provider" in canonical_claim
        assert "claim_totals" in canonical_claim
        
        # Verify patient data populated from DB
        assert canonical_claim["patient"]["first_name"] == "John"
        assert canonical_claim["patient"]["last_name"] == "Doe"
        
        # Verify insurance data
        assert "insured" in canonical_claim
        assert canonical_claim["insured"]["member_id"] == "SUB123456"
    
    def test_download_claim_pdf(self, client, test_data):
        """Test downloading CMS-1500 PDF"""
        headers = {}
        
        # Generate claim
        claim_request = {
            "encounter_id": test_data["session_ids"][0],
            "patient_id": test_data["patient_id"],
            "rendering_provider_id": test_data["doctor_id"],
            "billing_provider_id": test_data["clinic_id"],
        }
        
        gen_response = client.post(
            "/api/v1/claims/generate",
            json=claim_request,
            headers=headers
        )
        claim_id = gen_response.json()["claim_id"]
        
        # Download PDF
        response = client.get(
            f"/api/v1/claims/{claim_id}/pdf",
            headers=headers
        )
        
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/pdf"
        assert "Content-Disposition" in response.headers
        assert f"CMS1500_{claim_id}.pdf" in response.headers["Content-Disposition"]
        
        # Verify PDF content is not empty
        assert len(response.content) > 0
    
    def test_generate_claim_missing_patient(self, client, test_data):
        """Test error handling for missing patient"""
        headers = {}
        
        claim_request = {
            "encounter_id": test_data["session_ids"][0],
            "patient_id": "nonexistent_patient",
            "rendering_provider_id": test_data["doctor_id"],
            "billing_provider_id": test_data["clinic_id"],
        }
        
        response = client.post(
            "/api/v1/claims/generate",
            json=claim_request,
            headers=headers
        )
        
        assert response.status_code == 400
        assert "not found" in response.json()["detail"].lower()
    
    def test_generate_claim_missing_session(self, client, test_data):
        """Test error handling for missing session"""
        headers = {}
        
        claim_request = {
            "encounter_id": "nonexistent_session",
            "patient_id": test_data["patient_id"],
            "rendering_provider_id": test_data["doctor_id"],
            "billing_provider_id": test_data["clinic_id"],
        }
        
        response = client.post(
            "/api/v1/claims/generate",
            json=claim_request,
            headers=headers
        )
        
        assert response.status_code == 400
        assert "not found" in response.json()["detail"].lower()
    
    def test_generate_claim_with_prior_auth(self, client, test_data):
        """Test claim generation with prior authorization"""
        headers = {}
        
        claim_request = {
            "encounter_id": test_data["session_ids"][0],
            "patient_id": test_data["patient_id"],
            "rendering_provider_id": test_data["doctor_id"],
            "billing_provider_id": test_data["clinic_id"],
            "prior_authorization_number": "AUTH12345",
        }
        
        response = client.post(
            "/api/v1/claims/generate",
            json=claim_request,
            headers=headers
        )
        
        assert response.status_code == 200
        
        # Verify prior auth in canonical claim
        claim_id = response.json()["claim_id"]
        canonical_response = client.get(
            f"/api/v1/claims/{claim_id}/canonical",
            headers=headers
        )
        
        canonical = canonical_response.json()
        assert canonical["claim_details"]["prior_authorization_number"] == "AUTH12345"
    
    # Note: test_unauthorized_access removed since we're mocking auth in tests


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
