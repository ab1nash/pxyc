"""
Tenant Isolation Test

This test verifies that the "one database per tenant" logic is working correctly.
It ensures that data from one clinic cannot be accessed from another clinic's context.
"""
import pytest
from sqlalchemy.orm import Session
from app.database import get_db_session, create_tables
from app.models.database_models import User, Patient, UserRole
from app.services.user_service import UserService
from app.services.patient_service import PatientService
from datetime import datetime


@pytest.mark.database
@pytest.mark.unit
class TestTenantIsolation:
    """Test suite for tenant isolation"""

    @pytest.fixture(autouse=True)
    def setup_databases(self, setup_test_databases):
        """Use the test database fixture"""
        # Fixture from conftest.py handles setup and cleanup
        yield

    @pytest.mark.auth
    def test_user_isolation_between_clinics(self):
        """Test that users from one clinic cannot be accessed from another clinic"""
        # Create a user in clinic A
        db_a = get_db_session("clinic_a")
        try:
            user_service_a = UserService(db_a)
            user_data = {
                "username": "doctor_a",
                "email": "doctor@clinica.com",
                "full_name": "Dr. Alice",
                "role": "doctor",
                "hashed_password": "hashed_password_here",
                "is_active": True
            }
            user_a = user_service_a.create_user("clinic_a", user_data)
            user_a_id = user_a.id
        finally:
            db_a.close()

        # Create a user in clinic B
        db_b = get_db_session("clinic_b")
        try:
            user_service_b = UserService(db_b)
            user_data_b = {
                "username": "doctor_b",
                "email": "doctor@clinicb.com",
                "full_name": "Dr. Bob",
                "role": "doctor",
                "hashed_password": "hashed_password_here",
                "is_active": True
            }
            user_b = user_service_b.create_user("clinic_b", user_data_b)
            user_b_id = user_b.id
        finally:
            db_b.close()

        # Verify: Clinic A can access its own user
        db_a = get_db_session("clinic_a")
        try:
            user_service_a = UserService(db_a)
            user = user_service_a.get_user(user_a_id, "clinic_a")
            assert user is not None
            assert user.username == "doctor_a"
            assert user.email == "doctor@clinica.com"
        finally:
            db_a.close()

        # Verify: Clinic B cannot access Clinic A's user
        db_b = get_db_session("clinic_b")
        try:
            user_service_b = UserService(db_b)
            user = user_service_b.get_user(user_a_id, "clinic_b")
            assert user is None, "Clinic B should not be able to access Clinic A's user"
        finally:
            db_b.close()

        # Verify: Clinic B can access its own user
        db_b = get_db_session("clinic_b")
        try:
            user_service_b = UserService(db_b)
            user = user_service_b.get_user(user_b_id, "clinic_b")
            assert user is not None
            assert user.username == "doctor_b"
            assert user.email == "doctor@clinicb.com"
        finally:
            db_b.close()

        # Verify: Clinic A cannot access Clinic B's user
        db_a = get_db_session("clinic_a")
        try:
            user_service_a = UserService(db_a)
            user = user_service_a.get_user(user_b_id, "clinic_a")
            assert user is None, "Clinic A should not be able to access Clinic B's user"
        finally:
            db_a.close()

    @pytest.mark.database
    def test_patient_isolation_between_clinics(self):
        """Test that patients from one clinic cannot be accessed from another clinic"""
        # Create a patient in clinic A
        db_a = get_db_session("clinic_a")
        try:
            patient_service_a = PatientService(db_a)
            patient_data_a = {
                "first_name": "Alice",
                "last_name": "Anderson",
                "date_of_birth": "1980-01-01",
                "gender": "female",
                "phone": "111-111-1111",
                "email": "alice@example.com",
                "address": "123 Main St",
                "city": "City A",
                "state": "CA",
                "zip_code": "11111",
                "insurance_name": "Insurance A",
                "policy_number": "POL123",
                "group_number": "GRP123",
                "subscriber_id": "SUB123",
                "relationship_to_subscriber": "self",
                "effective_date": "2020-01-01"
            }
            patient_a = patient_service_a.create_patient("clinic_a", patient_data_a)
            patient_a_id = patient_a.id
        finally:
            db_a.close()

        # Create a patient in clinic B
        db_b = get_db_session("clinic_b")
        try:
            patient_service_b = PatientService(db_b)
            patient_data_b = {
                "first_name": "Bob",
                "last_name": "Brown",
                "date_of_birth": "1985-02-02",
                "gender": "male",
                "phone": "222-222-2222",
                "email": "bob@example.com",
                "address": "456 Oak St",
                "city": "City B",
                "state": "NY",
                "zip_code": "22222",
                "insurance_name": "Insurance B",
                "policy_number": "POL456",
                "group_number": "GRP456",
                "subscriber_id": "SUB456",
                "relationship_to_subscriber": "self",
                "effective_date": "2020-02-02"
            }
            patient_b = patient_service_b.create_patient("clinic_b", patient_data_b)
            patient_b_id = patient_b.id
        finally:
            db_b.close()

        # Verify: Clinic A can access its own patient
        db_a = get_db_session("clinic_a")
        try:
            patient_service_a = PatientService(db_a)
            patient = patient_service_a.get_patient(patient_a_id, "clinic_a")
            assert patient is not None
            assert patient.first_name == "Alice"
            assert patient.last_name == "Anderson"
        finally:
            db_a.close()

        # Verify: Clinic B cannot access Clinic A's patient
        db_b = get_db_session("clinic_b")
        try:
            patient_service_b = PatientService(db_b)
            patient = patient_service_b.get_patient(patient_a_id, "clinic_b")
            assert patient is None, "Clinic B should not be able to access Clinic A's patient"
        finally:
            db_b.close()

        # Verify: Clinic B can access its own patient
        db_b = get_db_session("clinic_b")
        try:
            patient_service_b = PatientService(db_b)
            patient = patient_service_b.get_patient(patient_b_id, "clinic_b")
            assert patient is not None
            assert patient.first_name == "Bob"
            assert patient.last_name == "Brown"
        finally:
            db_b.close()

        # Verify: Clinic A cannot access Clinic B's patient
        db_a = get_db_session("clinic_a")
        try:
            patient_service_a = PatientService(db_a)
            patient = patient_service_a.get_patient(patient_b_id, "clinic_a")
            assert patient is None, "Clinic A should not be able to access Clinic B's patient"
        finally:
            db_a.close()

    @pytest.mark.database
    @pytest.mark.auth
    def test_list_users_only_returns_clinic_users(self):
        """Test that listing users only returns users from the specified clinic"""
        # Create users in clinic A
        db_a = get_db_session("clinic_a")
        try:
            user_service_a = UserService(db_a)
            for i in range(3):
                user_data = {
                    "username": f"user_a_{i}",
                    "email": f"user{i}@clinica.com",
                    "full_name": f"User A {i}",
                    "role": "doctor",
                    "hashed_password": "hashed_password_here",
                    "is_active": True
                }
                user_service_a.create_user("clinic_a", user_data)
        finally:
            db_a.close()

        # Create users in clinic B
        db_b = get_db_session("clinic_b")
        try:
            user_service_b = UserService(db_b)
            for i in range(2):
                user_data = {
                    "username": f"user_b_{i}",
                    "email": f"user{i}@clinicb.com",
                    "full_name": f"User B {i}",
                    "role": "biller",
                    "hashed_password": "hashed_password_here",
                    "is_active": True
                }
                user_service_b.create_user("clinic_b", user_data)
        finally:
            db_b.close()

        # Verify: Clinic A sees only its 3 users
        db_a = get_db_session("clinic_a")
        try:
            user_service_a = UserService(db_a)
            users_a = user_service_a.get_users("clinic_a", skip=0, limit=100)
            assert len(users_a) == 3, f"Clinic A should have exactly 3 users, got {len(users_a)}"
            for user in users_a:
                assert user.username.startswith("user_a_")
        finally:
            db_a.close()

        # Verify: Clinic B sees only its 2 users
        db_b = get_db_session("clinic_b")
        try:
            user_service_b = UserService(db_b)
            users_b = user_service_b.get_users("clinic_b", skip=0, limit=100)
            assert len(users_b) == 2, f"Clinic B should have exactly 2 users, got {len(users_b)}"
            for user in users_b:
                assert user.username.startswith("user_b_")
        finally:
            db_b.close()


if __name__ == "__main__":
    # Run tests
    test = TestTenantIsolation()
    test.setup_databases()
    
    print("Running test_user_isolation_between_clinics...")
    test.test_user_isolation_between_clinics()
    print("✅ PASSED")
    
    print("\nRunning test_patient_isolation_between_clinics...")
    test.test_patient_isolation_between_clinics()
    print("✅ PASSED")
    
    print("\nRunning test_list_users_only_returns_clinic_users...")
    test.test_list_users_only_returns_clinic_users()
    print("✅ PASSED")
    
    print("\n✅ All tenant isolation tests passed!")

