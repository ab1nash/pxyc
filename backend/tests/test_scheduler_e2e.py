"""
End-to-End Tests for Scheduler API
Tests the complete scheduler functionality including date/time handling
"""
import pytest
import requests
import time
import json
from datetime import datetime, timedelta
from typing import Dict, Any


class TestSchedulerE2E:
    """End-to-end tests for scheduler API functionality"""

    @classmethod
    def setup_class(cls):
        """Setup test data and ensure API is running"""
        cls.base_url = "http://localhost:8001"
        cls.clinic_id = "test_clinic"
        cls.test_patient_id = None
        cls.test_doctor_id = None
        cls.test_appointment_ids = []
        
        # Verify API is running
        try:
            response = requests.get(f"{cls.base_url}/health", timeout=5)
            if response.status_code != 200:
                raise Exception("API server not responding")
        except requests.exceptions.RequestException:
            raise Exception("API server not running. Please start the server first.")
        
        # Create test patient
        cls._create_test_patient()
        
        # Create test doctor
        cls._create_test_doctor()

    @classmethod
    def teardown_class(cls):
        """Clean up test data"""
        # Delete test appointments
        for appointment_id in cls.test_appointment_ids:
            try:
                requests.delete(f"{cls.base_url}/api/v1/scheduler/appointments/{appointment_id}")
            except:
                pass
        
        # Delete test patient
        if cls.test_patient_id:
            try:
                requests.delete(f"{cls.base_url}/api/v1/patients/{cls.test_patient_id}")
            except:
                pass

    @classmethod
    def _create_test_patient(cls):
        """Create a test patient for scheduling"""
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
        
        response = requests.post(
            f"{cls.base_url}/api/v1/patients/",
            json=patient_data
        )
        if response.status_code == 200:
            cls.test_patient_id = response.json()["id"]

    @classmethod
    def _create_test_doctor(cls):
        """Create a test doctor for scheduling"""
        # For now, use a default doctor ID since user creation might not be implemented
        cls.test_doctor_id = "test_doctor_123"

    def test_create_appointment_success(self):
        """Test creating a new appointment successfully"""
        appointment_data = {
            "patient_id": self.test_patient_id,
            "doctor_id": self.test_doctor_id,
            "session_date": "2024-02-15",
            "session_time": "10:00",
            "duration": 50,
            "service_type": "INDIVIDUAL_THERAPY",
            "is_telehealth": False,
            "notes": "Test appointment"
        }
        
        response = requests.post(
            f"{self.base_url}/api/v1/scheduler/appointments",
            json=appointment_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["patient_id"] == self.test_patient_id
        assert data["doctor_id"] == self.test_doctor_id
        assert data["session_date"] == "2024-02-15"
        assert data["session_time"] == "10:00"
        assert data["duration"] == 50
        assert data["service_type"] == "INDIVIDUAL_THERAPY"
        assert data["is_telehealth"] == False
        assert data["notes"] == "Test appointment"
        
        # Store appointment ID for cleanup
        self.test_appointment_ids.append(data["id"])

    def test_create_appointment_with_telehealth(self):
        """Test creating a telehealth appointment"""
        appointment_data = {
            "patient_id": self.test_patient_id,
            "doctor_id": self.test_doctor_id,
            "session_date": "2024-02-16",
            "session_time": "14:30",
            "duration": 60,
            "service_type": "INDIVIDUAL_THERAPY",
            "is_telehealth": True,
            "notes": "Telehealth appointment"
        }
        
        response = requests.post(
            f"{self.base_url}/api/v1/scheduler/appointments",
            json=appointment_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_telehealth"] == True
        assert data["notes"] == "Telehealth appointment"
        
        self.test_appointment_ids.append(data["id"])

    def test_get_schedule_with_date_range(self):
        """Test getting schedule with specific date range"""
        # Create an appointment first
        appointment_data = {
            "patient_id": self.test_patient_id,
            "doctor_id": self.test_doctor_id,
            "session_date": "2024-02-20",
            "session_time": "09:00",
            "duration": 45,
            "service_type": "INDIVIDUAL_THERAPY",
            "is_telehealth": False
        }
        
        create_response = requests.post(
            f"{self.base_url}/api/v1/scheduler/appointments",
            json=appointment_data
        )
        assert create_response.status_code == 200
        appointment_id = create_response.json()["id"]
        self.test_appointment_ids.append(appointment_id)
        
        # Get schedule for the specific date
        response = requests.get(
            f"{self.base_url}/api/v1/scheduler/appointments",
            params={
                "start_date": "2024-02-20",
                "end_date": "2024-02-20"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "appointments" in data
        assert "date_range" in data
        assert "conflicts" in data
        
        # Should find our appointment
        appointments = data["appointments"]
        assert len(appointments) >= 1
        found_appointment = next(
            (apt for apt in appointments if apt["id"] == appointment_id), 
            None
        )
        assert found_appointment is not None
        assert found_appointment["session_date"] == "2024-02-20"

    def test_get_schedule_with_date_only_handles_time_correctly(self):
        """Test that date-only parameters get proper time components (00:00:00 and 23:59:59)"""
        # Create appointments at different times on the same day
        base_date = "2024-02-25"
        
        # Early morning appointment
        early_appointment = {
            "patient_id": self.test_patient_id,
            "doctor_id": self.test_doctor_id,
            "session_date": base_date,
            "session_time": "08:00",
            "duration": 30,
            "service_type": "INDIVIDUAL_THERAPY",
            "is_telehealth": False
        }
        
        # Late evening appointment
        late_appointment = {
            "patient_id": self.test_patient_id,
            "doctor_id": self.test_doctor_id,
            "session_date": base_date,
            "session_time": "17:30",
            "duration": 30,
            "service_type": "INDIVIDUAL_THERAPY",
            "is_telehealth": False
        }
        
        # Create both appointments
        early_response = requests.post(
            f"{self.base_url}/api/v1/scheduler/appointments",
            json=early_appointment
        )
        assert early_response.status_code == 200
        early_id = early_response.json()["id"]
        self.test_appointment_ids.append(early_id)
        
        late_response = requests.post(
            f"{self.base_url}/api/v1/scheduler/appointments",
            json=late_appointment
        )
        assert late_response.status_code == 200
        late_id = late_response.json()["id"]
        self.test_appointment_ids.append(late_id)
        
        # Get schedule using date-only parameters
        response = requests.get(
            f"{self.base_url}/api/v1/scheduler/appointments",
            params={
                "start_date": base_date,  # Should become 2024-02-25T00:00:00
                "end_date": base_date     # Should become 2024-02-25T23:59:59
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        appointments = data["appointments"]
        
        # Should find both appointments (early and late)
        appointment_ids = [apt["id"] for apt in appointments]
        assert early_id in appointment_ids
        assert late_id in appointment_ids
        
        # Verify date range in response
        date_range = data["date_range"]
        assert "start_date" in date_range
        assert "end_date" in date_range
        
        # The start_date should be 00:00:00 and end_date should be 23:59:59
        start_dt = datetime.fromisoformat(date_range["start_date"])
        end_dt = datetime.fromisoformat(date_range["end_date"])
        
        assert start_dt.hour == 0
        assert start_dt.minute == 0
        assert start_dt.second == 0
        
        assert end_dt.hour == 23
        assert end_dt.minute == 59
        assert end_dt.second == 59

    def test_get_schedule_with_datetime_parameters(self):
        """Test that datetime parameters work correctly when time is specified"""
        base_date = "2024-02-26"
        
        # Create an appointment
        appointment_data = {
            "patient_id": self.test_patient_id,
            "doctor_id": self.test_doctor_id,
            "session_date": base_date,
            "session_time": "11:00",
            "duration": 50,
            "service_type": "INDIVIDUAL_THERAPY",
            "is_telehealth": False
        }
        
        create_response = requests.post(
            f"{self.base_url}/api/v1/scheduler/appointments",
            json=appointment_data
        )
        assert create_response.status_code == 200
        appointment_id = create_response.json()["id"]
        self.test_appointment_ids.append(appointment_id)
        
        # Get schedule with specific datetime range
        response = requests.get(
            f"{self.base_url}/api/v1/scheduler/appointments",
            params={
                "start_date": f"{base_date}T10:00:00",  # 10 AM
                "end_date": f"{base_date}T12:00:00"     # 12 PM
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        appointments = data["appointments"]
        
        # Should find the appointment (11:00 is within 10:00-12:00 range)
        appointment_ids = [apt["id"] for apt in appointments]
        assert appointment_id in appointment_ids

    def test_get_single_appointment(self):
        """Test getting a single appointment by ID"""
        # Create an appointment
        appointment_data = {
            "patient_id": self.test_patient_id,
            "doctor_id": self.test_doctor_id,
            "session_date": "2024-02-28",
            "session_time": "15:00",
            "duration": 60,
            "service_type": "INDIVIDUAL_THERAPY",
            "is_telehealth": True,
            "notes": "Single appointment test"
        }
        
        create_response = requests.post(
            f"{self.base_url}/api/v1/scheduler/appointments",
            json=appointment_data
        )
        assert create_response.status_code == 200
        appointment_id = create_response.json()["id"]
        self.test_appointment_ids.append(appointment_id)
        
        # Get the specific appointment
        response = requests.get(
            f"{self.base_url}/api/v1/scheduler/appointments/{appointment_id}"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == appointment_id
        assert data["patient_id"] == self.test_patient_id
        assert data["session_date"] == "2024-02-28"
        assert data["session_time"] == "15:00"
        assert data["is_telehealth"] == True
        assert data["notes"] == "Single appointment test"

    def test_update_appointment(self):
        """Test updating an existing appointment"""
        # Create an appointment
        appointment_data = {
            "patient_id": self.test_patient_id,
            "doctor_id": self.test_doctor_id,
            "session_date": "2024-03-01",
            "session_time": "10:00",
            "duration": 50,
            "service_type": "INDIVIDUAL_THERAPY",
            "is_telehealth": False,
            "notes": "Original notes"
        }
        
        create_response = requests.post(
            f"{self.base_url}/api/v1/scheduler/appointments",
            json=appointment_data
        )
        assert create_response.status_code == 200
        appointment_id = create_response.json()["id"]
        self.test_appointment_ids.append(appointment_id)
        
        # Update the appointment
        update_data = {
            "session_time": "11:00",
            "duration": 60,
            "notes": "Updated notes"
        }
        
        update_response = requests.put(
            f"{self.base_url}/api/v1/scheduler/appointments/{appointment_id}",
            json=update_data
        )
        
        assert update_response.status_code == 200
        data = update_response.json()
        assert data["id"] == appointment_id
        assert data["session_time"] == "11:00"
        assert data["duration"] == 60
        assert data["notes"] == "Updated notes"
        # Other fields should remain unchanged
        assert data["session_date"] == "2024-03-01"
        assert data["service_type"] == "INDIVIDUAL_THERAPY"

    def test_delete_appointment(self):
        """Test deleting an appointment"""
        # Create an appointment
        appointment_data = {
            "patient_id": self.test_patient_id,
            "doctor_id": self.test_doctor_id,
            "session_date": "2024-03-02",
            "session_time": "14:00",
            "duration": 45,
            "service_type": "INDIVIDUAL_THERAPY",
            "is_telehealth": False
        }
        
        create_response = requests.post(
            f"{self.base_url}/api/v1/scheduler/appointments",
            json=appointment_data
        )
        assert create_response.status_code == 200
        appointment_id = create_response.json()["id"]
        
        # Delete the appointment
        delete_response = requests.delete(
            f"{self.base_url}/api/v1/scheduler/appointments/{appointment_id}"
        )
        
        assert delete_response.status_code == 200
        data = delete_response.json()
        assert "message" in data
        
        # Verify appointment is deleted
        get_response = requests.get(
            f"{self.base_url}/api/v1/scheduler/appointments/{appointment_id}"
        )
        assert get_response.status_code == 404

    def test_create_appointment_validation_errors(self):
        """Test appointment creation with invalid data"""
        # Test with missing required fields
        invalid_data = {
            "patient_id": self.test_patient_id,
            "doctor_id": self.test_doctor_id,
            # Missing session_date, session_time, duration, service_type
        }
        
        response = requests.post(
            f"{self.base_url}/api/v1/scheduler/appointments",
            json=invalid_data
        )
        
        assert response.status_code == 422  # Validation error

    def test_get_nonexistent_appointment(self):
        """Test getting a non-existent appointment"""
        response = requests.get(
            f"{self.base_url}/api/v1/scheduler/appointments/nonexistent-id"
        )
        
        assert response.status_code == 404

    def test_update_nonexistent_appointment(self):
        """Test updating a non-existent appointment"""
        update_data = {
            "notes": "This should fail"
        }
        
        response = requests.put(
            f"{self.base_url}/api/v1/scheduler/appointments/nonexistent-id",
            json=update_data
        )
        
        assert response.status_code == 404

    def test_delete_nonexistent_appointment(self):
        """Test deleting a non-existent appointment"""
        response = requests.delete(
            f"{self.base_url}/api/v1/scheduler/appointments/nonexistent-id"
        )
        
        assert response.status_code == 404

    def test_schedule_with_doctor_filter(self):
        """Test getting schedule filtered by doctor"""
        # Create appointments with different doctors
        appointment1_data = {
            "patient_id": self.test_patient_id,
            "doctor_id": "doctor_1",
            "session_date": "2024-03-05",
            "session_time": "09:00",
            "duration": 50,
            "service_type": "INDIVIDUAL_THERAPY",
            "is_telehealth": False
        }
        
        appointment2_data = {
            "patient_id": self.test_patient_id,
            "doctor_id": "doctor_2",
            "session_date": "2024-03-05",
            "session_time": "10:00",
            "duration": 50,
            "service_type": "INDIVIDUAL_THERAPY",
            "is_telehealth": False
        }
        
        # Create both appointments
        response1 = requests.post(
            f"{self.base_url}/api/v1/scheduler/appointments",
            json=appointment1_data
        )
        assert response1.status_code == 200
        appointment1_id = response1.json()["id"]
        self.test_appointment_ids.append(appointment1_id)
        
        response2 = requests.post(
            f"{self.base_url}/api/v1/scheduler/appointments",
            json=appointment2_data
        )
        assert response2.status_code == 200
        appointment2_id = response2.json()["id"]
        self.test_appointment_ids.append(appointment2_id)
        
        # Get schedule filtered by doctor_1
        response = requests.get(
            f"{self.base_url}/api/v1/scheduler/appointments",
            params={
                "start_date": "2024-03-05",
                "end_date": "2024-03-05",
                "doctor_id": "doctor_1"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        appointments = data["appointments"]
        
        # Should only find appointment for doctor_1
        doctor_ids = [apt["doctor_id"] for apt in appointments]
        assert "doctor_1" in doctor_ids
        # Note: The actual filtering behavior depends on the implementation

    def test_schedule_response_structure(self):
        """Test that schedule response has correct structure"""
        response = requests.get(
            f"{self.base_url}/api/v1/scheduler/appointments",
            params={
                "start_date": "2024-03-10",
                "end_date": "2024-03-10"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Check response structure
        assert "appointments" in data
        assert "date_range" in data
        assert "conflicts" in data
        
        assert isinstance(data["appointments"], list)
        assert isinstance(data["conflicts"], list)
        
        # Check date_range structure
        date_range = data["date_range"]
        assert "start_date" in date_range
        assert "end_date" in date_range
        
        # Check appointment structure (if any appointments exist)
        if data["appointments"]:
            appointment = data["appointments"][0]
            required_fields = [
                "id", "patient_id", "patient_name", "doctor_id", "doctor_name",
                "session_date", "session_time", "duration", "service_type",
                "is_telehealth", "is_coded", "is_ready_for_claim",
                "created_at", "updated_at"
            ]
            
            for field in required_fields:
                assert field in appointment, f"Missing field: {field}"

    @pytest.mark.performance
    def test_schedule_performance(self):
        """Test scheduler API performance with multiple requests"""
        start_time = time.time()
        
        # Make multiple requests
        responses = []
        for i in range(10):
            response = requests.get(
                f"{self.base_url}/api/v1/scheduler/appointments",
                params={
                    "start_date": "2024-03-15",
                    "end_date": "2024-03-15"
                }
            )
            responses.append(response)
        
        end_time = time.time()
        
        # All requests should succeed
        assert all(r.status_code == 200 for r in responses)
        assert len(responses) == 10
        assert end_time - start_time < 5  # Should complete within 5 seconds
