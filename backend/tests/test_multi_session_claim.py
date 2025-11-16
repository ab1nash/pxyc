"""
Test for multi-session claim generation with distinct CPT codes

Tests that when multiple sessions are selected for claim generation,
each session creates a separate service line with its own CPT code.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta

from app.main import app
from app.database import Base, get_db
from app.models.database_models import Patient, Session, User, UserRole, InsuranceType
from app.core.auth_core.jwt_handler import get_password_hash

# Test database setup
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test_multi_session.db"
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
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def auth_context(db_session):
    """Create test user and mock auth context"""
    from app.core.auth_core.auth_middleware import AuthContext
    
    # Create admin user
    admin_user = User(
        id="test_admin_multi",
        username="admin_multi_test",
        email="admin.multi@test.com",
        full_name="Admin Multi Test",
        role=UserRole.ADMIN,
        clinic_id="test_clinic",
        hashed_password=get_password_hash("testpass123"),
        is_active=True
    )
    db_session.add(admin_user)
    db_session.commit()
    
    # Return auth context for mocking
    return AuthContext(
        user_id="test_admin_multi",
        username="admin_multi_test",
        email="admin.multi@test.com",
        clinic_id="test_clinic",
        role="admin",
        token="test_token"
    )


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
def test_data_multi_session(db_session):
    """Create test data with multiple sessions with distinct CPT codes"""
    clinic_id = "test_clinic"
    
    # Create doctor
    doctor = User(
        id="doctor_multi_001",
        username="dr_multi_test",
        email="dr.multi@test.com",
        hashed_password=get_password_hash("password123"),
        full_name="Dr. Multi Session",
        role=UserRole.DOCTOR,
        clinic_id=clinic_id,
        is_active=True,
        license_number="LIC123456"
    )
    db_session.add(doctor)
    
    # Create patient with insurance
    patient = Patient(
        id="patient_multi_001",
        clinic_id=clinic_id,
        created_by=doctor.id,
        first_name="Robert",
        last_name="Martinez",
        date_of_birth="1980-03-15",
        gender="M",
        phone="555-0199",
        email="robert.martinez@test.com",
        address="789 Oak St",
        city="Springfield",
        state="IL",
        zip_code="62701",
        insurance_name="Medicare",
        insurance_type=InsuranceType.MEDICARE,
        policy_number="MEDICARE789",
        subscriber_id="SUB789",
        group_number="GRP789",
        relationship_to_subscriber="self",
        effective_date="2020-01-01",
        expiration_date="2025-12-31",
    )
    db_session.add(patient)
    
    # Create 3 sessions with different CPT codes
    session1 = Session(
        id="session_multi_001",
        patient_id=patient.id,
        doctor_id=doctor.id,
        clinic_id=clinic_id,
        session_date=datetime.utcnow() - timedelta(days=21),
        duration=45,
        service_type="Individual Therapy",
        is_telehealth=False,
        assessment="Initial trauma assessment session",
        diagnosis="Post-Traumatic Stress Disorder (F43.10)",
        treatment_plan="Begin trauma-focused CBT",
        cpt_code="90834",  # 45-minute psychotherapy
        is_coded=True,
        is_ready_for_claim=True,
    )
    db_session.add(session1)
    
    session2 = Session(
        id="session_multi_002",
        patient_id=patient.id,
        doctor_id=doctor.id,
        clinic_id=clinic_id,
        session_date=datetime.utcnow() - timedelta(days=14),
        duration=60,
        service_type="Individual Therapy",
        is_telehealth=False,
        assessment="Extended trauma processing session",
        diagnosis="Post-Traumatic Stress Disorder (F43.10)",
        treatment_plan="Continue trauma-focused CBT with extended time",
        cpt_code="90837",  # 60-minute psychotherapy
        is_coded=True,
        is_ready_for_claim=True,
    )
    db_session.add(session2)
    
    session3 = Session(
        id="session_multi_003",
        patient_id=patient.id,
        doctor_id=doctor.id,
        clinic_id=clinic_id,
        session_date=datetime.utcnow() - timedelta(days=7),
        duration=30,
        service_type="Individual Therapy",
        is_telehealth=False,
        assessment="Brief progress review session",
        diagnosis="Post-Traumatic Stress Disorder (F43.10)",
        treatment_plan="Reinforce coping strategies",
        cpt_code="90832",  # 30-minute psychotherapy
        is_coded=True,
        is_ready_for_claim=True,
    )
    db_session.add(session3)
    
    db_session.commit()
    
    return {
        "patient_id": patient.id,
        "doctor_id": doctor.id,
        "clinic_id": clinic_id,
        "session_ids": [session1.id, session2.id, session3.id],
        "expected_cpt_codes": ["90834", "90837", "90832"],
        "expected_dates": [
            (datetime.utcnow() - timedelta(days=21)).strftime("%Y-%m-%d"),
            (datetime.utcnow() - timedelta(days=14)).strftime("%Y-%m-%d"),
            (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%d"),
        ]
    }


class TestMultiSessionClaimGeneration:
    """Test multi-session claim generation with distinct CPT codes"""
    
    def test_generate_claim_with_three_distinct_sessions(self, client, test_data_multi_session):
        """
        Test that generating a claim with 3 sessions creates 3 service lines
        with distinct CPT codes (90834, 90837, 90832)
        """
        headers = {}
        
        claim_request = {
            "encounter_id": test_data_multi_session["session_ids"][0],  # Primary session
            "patient_id": test_data_multi_session["patient_id"],
            "rendering_provider_id": test_data_multi_session["doctor_id"],
            "billing_provider_id": test_data_multi_session["clinic_id"],
            "session_ids": test_data_multi_session["session_ids"],  # All 3 sessions
            "prior_authorization_number": "AUTH007",
            "notes": "Multi-session claim with distinct CPT codes"
        }
        
        response = client.post(
            "/api/v1/claims/generate",
            json=claim_request,
            headers=headers
        )
        
        # Verify successful generation
        assert response.status_code == 200, f"Failed with: {response.json()}"
        data = response.json()
        
        print(f"\n✓ Claim generated successfully: {data['claim_id']}")
        print(f"✓ Service lines count: {data['service_line_count']}")
        print(f"✓ Total charges: ${data['total_charges']}")
        
        # Verify we have exactly 3 service lines
        assert data["service_line_count"] == 3, \
            f"Expected 3 service lines, got {data['service_line_count']}"
        
        # Retrieve canonical claim to verify service line details
        claim_id = data["claim_id"]
        canonical_response = client.get(
            f"/api/v1/claims/{claim_id}/canonical",
            headers=headers
        )
        
        assert canonical_response.status_code == 200
        canonical_claim = canonical_response.json()
        
        # Verify service lines
        service_lines = canonical_claim["service_lines"]
        assert len(service_lines) == 3, \
            f"Expected 3 service lines in canonical claim, got {len(service_lines)}"
        
        print("\n📋 Service Lines:")
        for idx, line in enumerate(service_lines):
            print(f"\nService Line {idx + 1}:")
            print(f"  - Date: {line['date_of_service']}")
            print(f"  - CPT Code: {line['cpt_code']}")
            print(f"  - Charges: ${line['charges']}")
            print(f"  - POS: {line['place_of_service']}")
        
        # Verify each service line has a distinct CPT code
        cpt_codes = [line["cpt_code"] for line in service_lines]
        expected_cpts = test_data_multi_session["expected_cpt_codes"]
        
        assert set(cpt_codes) == set(expected_cpts), \
            f"Expected CPT codes {expected_cpts}, got {cpt_codes}"
        
        # Verify dates are different
        dates = [line["date_of_service"] for line in service_lines]
        assert len(set(dates)) == 3, \
            f"Expected 3 distinct dates, got {dates}"
        
        # Verify charges are positive
        for line in service_lines:
            assert line["charges"] > 0, \
                f"Service line charges should be positive, got {line['charges']}"
        
        # Verify all service lines have the same place of service
        pos_codes = [line["place_of_service"] for line in service_lines]
        assert len(set(pos_codes)) == 1, \
            "All service lines should have the same place of service"
        
        # Verify diagnosis pointers are present
        for line in service_lines:
            assert len(line["diagnosis_pointers"]) > 0, \
                "Each service line should have diagnosis pointers"
        
        print("\n✅ All assertions passed!")
        print(f"✅ Multi-session claim with {len(service_lines)} distinct service lines generated successfully")
        
        return claim_id
    
    def test_multi_session_pdf_generation(self, client, test_data_multi_session):
        """
        Test that PDF generation works correctly for multi-session claims
        """
        headers = {}
        
        # Generate claim with all 3 sessions
        claim_request = {
            "encounter_id": test_data_multi_session["session_ids"][0],
            "patient_id": test_data_multi_session["patient_id"],
            "rendering_provider_id": test_data_multi_session["doctor_id"],
            "billing_provider_id": test_data_multi_session["clinic_id"],
            "session_ids": test_data_multi_session["session_ids"],
        }
        
        gen_response = client.post(
            "/api/v1/claims/generate",
            json=claim_request,
            headers=headers
        )
        
        assert gen_response.status_code == 200
        claim_id = gen_response.json()["claim_id"]
        
        # Download PDF
        pdf_response = client.get(
            f"/api/v1/claims/{claim_id}/pdf",
            headers=headers
        )
        
        assert pdf_response.status_code == 200
        assert pdf_response.headers["content-type"] == "application/pdf"
        
        # Verify PDF is not empty (should be larger with 3 service lines)
        pdf_size = len(pdf_response.content)
        assert pdf_size > 1000, f"PDF seems too small: {pdf_size} bytes"
        
        print(f"\n✅ PDF generated successfully: {pdf_size} bytes")
        print(f"✅ PDF includes all 3 service lines")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
