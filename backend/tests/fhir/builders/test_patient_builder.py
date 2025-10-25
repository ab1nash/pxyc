"""
Tests for FHIR Patient Builder
"""
import pytest
import json
from pathlib import Path
from app.fhir.builders.patient_builder import PatientBuilder


def load_fixture(filename: str) -> dict:
    """Load test fixture"""
    fixture_path = Path(__file__).parent.parent / "fixtures" / filename
    with open(fixture_path) as f:
        return json.load(f)


class TestPatientBuilder:
    """Test Patient resource builder"""
    
    def test_build_patient_from_fixture(self):
        """Test building FHIR Patient from fixture data"""
        patient_data = load_fixture("sample_patient.json")
        builder = PatientBuilder()
        
        fhir_patient = builder.build(patient_data)
        
        # Validate resource type
        assert fhir_patient.resource_type == "Patient"
        
        # Validate ID
        assert fhir_patient.id == "test-patient-001"
        
        # Validate name
        assert fhir_patient.name[0].family == "Doe"
        assert fhir_patient.name[0].given[0] == "John"
        assert fhir_patient.name[0].use == "official"
        
        # Validate birthDate (FHIR converts to date object)
        assert str(fhir_patient.birthDate) == "1985-06-15"
        
        # Validate gender
        assert fhir_patient.gender == "male"
        
        # Validate address
        assert fhir_patient.address[0].line[0] == "123 Main Street"
        assert fhir_patient.address[0].city == "San Francisco"
        assert fhir_patient.address[0].state == "CA"
        assert fhir_patient.address[0].postalCode == "94102"
        assert fhir_patient.address[0].country == "US"
        
        # Validate telecom
        phone_found = False
        email_found = False
        for telecom in fhir_patient.telecom:
            if telecom.system == "phone":
                assert telecom.value == "555-123-4567"
                phone_found = True
            elif telecom.system == "email":
                assert telecom.value == "john.doe@example.com"
                email_found = True
        
        assert phone_found
        assert email_found
        
        # Validate identifiers
        assert len(fhir_patient.identifier) >= 1
        assert fhir_patient.identifier[0].value == "test-patient-001"
    
    def test_patient_json_serialization(self):
        """Test that built patient can be serialized to JSON"""
        patient_data = load_fixture("sample_patient.json")
        builder = PatientBuilder()
        
        fhir_patient = builder.build(patient_data)
        
        # Should not raise exception
        patient_dict = fhir_patient.dict()
        
        assert patient_dict["resourceType"] == "Patient"
        assert patient_dict["id"] == "test-patient-001"
    
    def test_gender_mapping(self):
        """Test gender code mapping"""
        builder = PatientBuilder()
        
        assert builder._map_gender("M") == "male"
        assert builder._map_gender("F") == "female"
        assert builder._map_gender("O") == "other"
        assert builder._map_gender("U") == "unknown"
        assert builder._map_gender("X") == "unknown"  # Unknown code defaults to unknown
    
    def test_minimal_patient(self):
        """Test building patient with minimal data"""
        minimal_data = {
            "id": "min-001",
            "demographics": {
                "first_name": "Jane",
                "last_name": "Smith",
                "date_of_birth": "1990-01-01",
                "gender": "F",
                "state": "NY"
            }
        }
        
        builder = PatientBuilder()
        fhir_patient = builder.build(minimal_data)
        
        assert fhir_patient.resource_type == "Patient"
        assert fhir_patient.name[0].given[0] == "Jane"
        assert fhir_patient.name[0].family == "Smith"
        assert fhir_patient.gender == "female"

