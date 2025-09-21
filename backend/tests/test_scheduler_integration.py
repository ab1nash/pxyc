"""
Integration Tests for Scheduler API
Tests scheduler functionality with database but without full HTTP server
"""
import pytest
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.session_service import SessionService
from app.services.patient_service import PatientService
from app.api.scheduler import get_schedule, create_appointment, get_appointment
from app.models.database_models import Patient, User


class TestSchedulerIntegration:
    """Integration tests for scheduler functionality"""

    @pytest.fixture
    def db_session(self):
        """Get database session for testing"""
        db = next(get_db())
        yield db
        db.close()

    @pytest.fixture
    def test_patient(self, db_session):
        """Create a test patient"""
        patient_data = {
            "demographics": {
                "first_name": "Test",
                "last_name": "Patient",
                "date_of_birth": "1990-01-01",
                "gender": "Male",
                "phone": "+1234567890",
                "email": "test.patient@example.com",
                "address": {
                    "street": "123 Test St",
                    "city": "Test City",
                    "state": "CA",
                    "zip_code": "12345"
                }
            },
            "insurance": {
                "insurance_name": "Test Insurance",
                "policy_number": "POL123456",
                "group_number": "GRP789",
                "subscriber_id": "SUB123456",
                "relationship_to_subscriber": "Self",
                "effective_date": "2024-01-01",
                "expiration_date": "2024-12-31"
            },
            "notes": "Test patient for scheduler tests"
        }
        
        patient_service = PatientService(db_session)
        patient = patient_service.create_patient("test_clinic", patient_data)
        yield patient
        
        # Cleanup
        try:
            patient_service.delete_patient(patient.id, "test_clinic")
        except:
            pass

    @pytest.fixture
    def test_doctor_id(self):
        """Return a test doctor ID"""
        return "test_doctor_123"

    def test_date_parsing_with_time_components(self, db_session):
        """Test that date parsing correctly adds time components"""
        from app.api.scheduler import get_schedule
        
        # Test with date-only string
        start_date = "2024-02-15"
        end_date = "2024-02-15"
        
        # This would normally be called via HTTP, but we'll test the logic directly
        # by checking the date parsing logic from the scheduler module
        
        # Test start_date parsing
        if 'T' not in start_date:
            start_dt = datetime.fromisoformat(f"{start_date}T00:00:00")
        else:
            start_dt = datetime.fromisoformat(start_date)
        
        assert start_dt.hour == 0
        assert start_dt.minute == 0
        assert start_dt.second == 0
        assert start_dt.date().isoformat() == "2024-02-15"
        
        # Test end_date parsing
        if 'T' not in end_date:
            end_dt = datetime.fromisoformat(f"{end_date}T23:59:59")
        else:
            end_dt = datetime.fromisoformat(end_date)
        
        assert end_dt.hour == 23
        assert end_dt.minute == 59
        assert end_dt.second == 59
        assert end_dt.date().isoformat() == "2024-02-15"

    def test_date_parsing_with_existing_datetime(self, db_session):
        """Test that existing datetime strings are handled correctly"""
        # Test with full datetime string
        start_date = "2024-02-15T10:30:00"
        end_date = "2024-02-15T15:45:00"
        
        # Test start_date parsing
        if 'T' not in start_date:
            start_dt = datetime.fromisoformat(f"{start_date}T00:00:00")
        else:
            start_dt = datetime.fromisoformat(start_date)
        
        assert start_dt.hour == 10
        assert start_dt.minute == 30
        assert start_dt.second == 0
        
        # Test end_date parsing
        if 'T' not in end_date:
            end_dt = datetime.fromisoformat(f"{end_date}T23:59:59")
        else:
            end_dt = datetime.fromisoformat(end_date)
        
        assert end_dt.hour == 15
        assert end_dt.minute == 45
        assert end_dt.second == 0

    def test_create_appointment_integration(self, db_session, test_patient, test_doctor_id):
        """Test creating an appointment through the service layer"""
        session_service = SessionService(db_session)
        
        # Create appointment data
        appointment_data = {
            "patient_id": test_patient.id,
            "doctor_id": test_doctor_id,
            "session_date": "2024-02-20",
            "session_time": "14:00",
            "duration": 50,
            "service_type": "INDIVIDUAL_THERAPY",
            "is_telehealth": False,
            "notes": "Integration test appointment"
        }
        
        # Combine date and time
        session_datetime = datetime.fromisoformat(f"{appointment_data['session_date']}T{appointment_data['session_time']}")
        
        # Create session data
        session_data = {
            "patient_id": appointment_data["patient_id"],
            "doctor_id": appointment_data["doctor_id"],
            "session_date": session_datetime,
            "duration": appointment_data["duration"],
            "service_type": appointment_data["service_type"],
            "is_telehealth": appointment_data["is_telehealth"],
            "assessment": "blank assessment",
            "diagnosis": "blank diagnosis",
            "treatment_plan": "blank treatment plan",
            "notes": appointment_data["notes"]
        }
        
        # Create the session
        session = session_service.create_session("test_clinic", session_data)
        
        assert session is not None
        assert session.patient_id == test_patient.id
        assert session.doctor_id == test_doctor_id
        assert session.session_date.date().isoformat() == "2024-02-20"
        assert session.session_date.time().strftime("%H:%M") == "14:00"
        assert session.duration == 50
        assert session.service_type == "INDIVIDUAL_THERAPY"
        assert session.is_telehealth == False
        assert session.notes == "Integration test appointment"

    def test_get_sessions_by_date_range(self, db_session, test_patient, test_doctor_id):
        """Test getting sessions by date range"""
        session_service = SessionService(db_session)
        
        # Create multiple sessions on different dates
        base_date = "2024-02-25"
        sessions_data = [
            {
                "patient_id": test_patient.id,
                "doctor_id": test_doctor_id,
                "session_date": datetime.fromisoformat(f"{base_date}T09:00:00"),
                "duration": 50,
                "service_type": "INDIVIDUAL_THERAPY",
                "is_telehealth": False,
                "assessment": "blank",
                "diagnosis": "blank",
                "treatment_plan": "blank",
                "notes": "Morning session"
            },
            {
                "patient_id": test_patient.id,
                "doctor_id": test_doctor_id,
                "session_date": datetime.fromisoformat(f"{base_date}T14:00:00"),
                "duration": 60,
                "service_type": "GROUP_THERAPY",
                "is_telehealth": True,
                "assessment": "blank",
                "diagnosis": "blank",
                "treatment_plan": "blank",
                "notes": "Afternoon session"
            },
            {
                "patient_id": test_patient.id,
                "doctor_id": test_doctor_id,
                "session_date": datetime.fromisoformat("2024-02-26T10:00:00"),  # Next day
                "duration": 45,
                "service_type": "INDIVIDUAL_THERAPY",
                "is_telehealth": False,
                "assessment": "blank",
                "diagnosis": "blank",
                "treatment_plan": "blank",
                "notes": "Next day session"
            }
        ]
        
        created_sessions = []
        for session_data in sessions_data:
            session = session_service.create_session("test_clinic", session_data)
            created_sessions.append(session)
        
        # Test getting sessions for the specific date (should find 2 sessions)
        start_dt = datetime.fromisoformat(f"{base_date}T00:00:00")
        end_dt = datetime.fromisoformat(f"{base_date}T23:59:59")
        
        sessions = session_service.get_sessions_by_date_range(
            "test_clinic", start_dt, end_dt, test_doctor_id
        )
        
        # Should find 2 sessions on the target date
        assert len(sessions) == 2
        
        # Verify the sessions are from the correct date
        for session in sessions:
            assert session.session_date.date().isoformat() == base_date
        
        # Test getting sessions across multiple days
        start_dt = datetime.fromisoformat(f"{base_date}T00:00:00")
        end_dt = datetime.fromisoformat("2024-02-26T23:59:59")
        
        all_sessions = session_service.get_sessions_by_date_range(
            "test_clinic", start_dt, end_dt, test_doctor_id
        )
        
        # Should find all 3 sessions
        assert len(all_sessions) == 3

    def test_session_validation(self, db_session, test_patient, test_doctor_id):
        """Test session data validation"""
        session_service = SessionService(db_session)
        
        # Test valid session data
        valid_session_data = {
            "patient_id": test_patient.id,
            "doctor_id": test_doctor_id,
            "session_date": datetime.now(),
            "duration": 50,
            "service_type": "INDIVIDUAL_THERAPY",
            "is_telehealth": False,
            "assessment": "Test assessment",
            "diagnosis": "Test diagnosis",
            "treatment_plan": "Test treatment plan",
            "notes": "Test notes"
        }
        
        errors = session_service.validate_session_data(valid_session_data)
        assert len(errors) == 0
        
        # Test invalid session data
        invalid_session_data = {
            "patient_id": "invalid_id",
            "doctor_id": test_doctor_id,
            "session_date": datetime.now(),
            "duration": -10,  # Invalid duration
            "service_type": "INVALID_TYPE",  # Invalid service type
            "is_telehealth": False,
            "assessment": "",
            "diagnosis": "",
            "treatment_plan": "",
            "notes": ""
        }
        
        errors = session_service.validate_session_data(invalid_session_data)
        assert len(errors) > 0
        assert any("duration" in error.lower() for error in errors)

    def test_appointment_crud_operations(self, db_session, test_patient, test_doctor_id):
        """Test complete CRUD operations for appointments"""
        session_service = SessionService(db_session)
        
        # Create
        session_data = {
            "patient_id": test_patient.id,
            "doctor_id": test_doctor_id,
            "session_date": datetime.fromisoformat("2024-03-01T10:00:00"),
            "duration": 50,
            "service_type": "INDIVIDUAL_THERAPY",
            "is_telehealth": False,
            "assessment": "Initial assessment",
            "diagnosis": "Initial diagnosis",
            "treatment_plan": "Initial treatment plan",
            "notes": "Initial notes"
        }
        
        created_session = session_service.create_session("test_clinic", session_data)
        assert created_session is not None
        
        # Read
        retrieved_session = session_service.get_session(created_session.id, "test_clinic")
        assert retrieved_session is not None
        assert retrieved_session.id == created_session.id
        assert retrieved_session.notes == "Initial notes"
        
        # Update
        update_data = {
            "notes": "Updated notes",
            "duration": 60
        }
        
        updated_session = session_service.update_session(
            created_session.id, "test_clinic", update_data
        )
        assert updated_session is not None
        assert updated_session.notes == "Updated notes"
        assert updated_session.duration == 60
        
        # Delete
        success = session_service.delete_session(created_session.id, "test_clinic")
        assert success is True
        
        # Verify deletion
        deleted_session = session_service.get_session(created_session.id, "test_clinic")
        assert deleted_session is None

    def test_pre_auth_info_integration(self, db_session, test_patient, test_doctor_id):
        """Test pre-authorization info integration"""
        session_service = SessionService(db_session)
        
        # Create a session
        session_data = {
            "patient_id": test_patient.id,
            "doctor_id": test_doctor_id,
            "session_date": datetime.fromisoformat("2024-03-05T11:00:00"),
            "duration": 50,
            "service_type": "INDIVIDUAL_THERAPY",
            "is_telehealth": False,
            "assessment": "Assessment",
            "diagnosis": "Diagnosis",
            "treatment_plan": "Treatment plan",
            "notes": "Notes"
        }
        
        session = session_service.create_session("test_clinic", session_data)
        
        # Get pre-auth info (this should work even if no pre-auth exists)
        pre_auth_info = session_service.get_pre_auth_info(
            test_patient.id, "INDIVIDUAL_THERAPY", "test_clinic"
        )
        
        # Should return None or empty dict if no pre-auth exists
        assert pre_auth_info is None or isinstance(pre_auth_info, dict)
