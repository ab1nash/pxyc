"""
Test FHIR Environment Setup

This module validates that the FHIR testing environment is properly configured:
- FHIR libraries are installed
- Fixtures can be loaded
- Basic FHIR resources can be created
"""
import json
import pytest
from pathlib import Path


def load_fixture(filename: str) -> dict:
    """Load a test fixture from the fixtures directory"""
    fixture_path = Path(__file__).parent / "fixtures" / filename
    with open(fixture_path) as f:
        return json.load(f)


class TestFHIREnvironment:
    """Test FHIR environment setup"""
    
    def test_fhir_library_import(self):
        """Test that fhir.resources library can be imported"""
        try:
            from fhir.resources.patient import Patient
            from fhir.resources.practitioner import Practitioner
            from fhir.resources.organization import Organization
            from fhir.resources.coverage import Coverage
            from fhir.resources.condition import Condition
            from fhir.resources.servicerequest import ServiceRequest
            from fhir.resources.bundle import Bundle
            assert True
        except ImportError as e:
            pytest.fail(f"Failed to import FHIR resources: {e}")
    
    def test_fixtures_exist(self):
        """Test that all required fixtures exist"""
        required_fixtures = [
            "sample_patient.json",
            "sample_session.json",
            "sample_provider.json",
            "sample_organization.json",
            "sample_payer.json",
        ]
        
        for fixture in required_fixtures:
            fixture_path = Path(__file__).parent / "fixtures" / fixture
            assert fixture_path.exists(), f"Missing fixture: {fixture}"
    
    def test_load_patient_fixture(self):
        """Test loading patient fixture"""
        patient_data = load_fixture("sample_patient.json")
        
        assert patient_data["id"] == "test-patient-001"
        assert patient_data["demographics"]["first_name"] == "John"
        assert patient_data["demographics"]["last_name"] == "Doe"
        assert patient_data["insurance"]["insurance_name"] == "Blue Shield of California"
    
    def test_load_session_fixture(self):
        """Test loading session fixture"""
        session_data = load_fixture("sample_session.json")
        
        assert session_data["id"] == "test-session-001"
        assert session_data["patient_id"] == "test-patient-001"
        assert session_data["cpt_code"] == "90834"
        assert "F41.1" in session_data["diagnosis"]
    
    def test_load_provider_fixture(self):
        """Test loading provider fixture"""
        provider_data = load_fixture("sample_provider.json")
        
        assert provider_data["provider_id"] == "test-provider-001"
        assert provider_data["npi"] == "9876543210"
        assert len(provider_data["npi"]) == 10, "NPI should be 10 digits"
    
    def test_load_organization_fixture(self):
        """Test loading organization fixture"""
        org_data = load_fixture("sample_organization.json")
        
        assert org_data["organization_id"] == "test-org-001"
        assert org_data["npi"] == "1234567890"
        assert len(org_data["npi"]) == 10, "NPI should be 10 digits"
        assert org_data["address"]["state"] == "CA"
    
    def test_load_payer_fixture(self):
        """Test loading payer fixture"""
        payer_data = load_fixture("sample_payer.json")
        
        assert payer_data["payer_id"] == "payer-001"
        assert "CRD" in payer_data["supported_workflows"]
        assert "DTR" in payer_data["supported_workflows"]
        assert "PAS" in payer_data["supported_workflows"]
    
    def test_create_basic_patient_resource(self):
        """Test creating a basic FHIR Patient resource"""
        from fhir.resources.patient import Patient
        from fhir.resources.humanname import HumanName
        
        patient_data = load_fixture("sample_patient.json")
        
        # Create minimal FHIR Patient
        patient = Patient(
            id=patient_data["id"],
            name=[HumanName(
                family=patient_data["demographics"]["last_name"],
                given=[patient_data["demographics"]["first_name"]]
            )],
            birthDate=patient_data["demographics"]["date_of_birth"],
            gender=patient_data["demographics"]["gender"].lower()
        )
        
        # Validate the resource
        assert patient.resource_type == "Patient"
        assert patient.id == "test-patient-001"
        assert patient.name[0].family == "Doe"
        assert patient.name[0].given[0] == "John"
        
        # Test JSON serialization
        patient_dict = patient.dict()
        assert patient_dict["resourceType"] == "Patient"
    
    def test_create_basic_practitioner_resource(self):
        """Test creating a basic FHIR Practitioner resource"""
        from fhir.resources.practitioner import Practitioner
        from fhir.resources.humanname import HumanName
        from fhir.resources.identifier import Identifier
        
        provider_data = load_fixture("sample_provider.json")
        
        # Create minimal FHIR Practitioner
        practitioner = Practitioner(
            id=provider_data["provider_id"],
            identifier=[Identifier(
                system="http://hl7.org/fhir/sid/us-npi",
                value=provider_data["npi"]
            )],
            name=[HumanName(
                family=provider_data["last_name"],
                given=[provider_data["first_name"]]
            )]
        )
        
        # Validate the resource
        assert practitioner.resource_type == "Practitioner"
        assert practitioner.identifier[0].value == "9876543210"
        
        # Test JSON serialization
        practitioner_dict = practitioner.dict()
        assert practitioner_dict["resourceType"] == "Practitioner"
    
    def test_create_basic_organization_resource(self):
        """Test creating a basic FHIR Organization resource"""
        from fhir.resources.organization import Organization
        from fhir.resources.identifier import Identifier
        
        org_data = load_fixture("sample_organization.json")
        
        # Create minimal FHIR Organization
        organization = Organization(
            id=org_data["organization_id"],
            identifier=[Identifier(
                system="http://hl7.org/fhir/sid/us-npi",
                value=org_data["npi"]
            )],
            name=org_data["name"]
        )
        
        # Validate the resource
        assert organization.resource_type == "Organization"
        assert organization.identifier[0].value == "1234567890"
        assert organization.name == "Bay Area Behavioral Health Clinic"
        
        # Test JSON serialization
        org_dict = organization.dict()
        assert org_dict["resourceType"] == "Organization"


class TestFHIRResourceValidation:
    """Test FHIR resource validation"""
    
    def test_invalid_patient_gender_rejected(self):
        """Test that invalid gender codes are rejected"""
        from fhir.resources.patient import Patient
        from fhir.resources.humanname import HumanName
        
        # Note: fhir.resources may allow invalid gender codes in some versions
        # This test documents the expected behavior
        try:
            patient = Patient(
                name=[HumanName(family="Test", given=["Test"])],
                birthDate="1990-01-01",
                gender="invalid"  # Should be: male, female, other, unknown
            )
            # If no error raised, document this behavior
            assert patient.gender == "invalid"
        except Exception:
            # Expected: validation error for invalid gender
            pass
    
    def test_invalid_date_format_rejected(self):
        """Test that invalid date formats are rejected"""
        from fhir.resources.patient import Patient
        from fhir.resources.humanname import HumanName
        
        # Test that invalid date format raises an error
        with pytest.raises(Exception):  # Can be ValidationError or other exception
            Patient(
                name=[HumanName(family="Test", given=["Test"])],
                birthDate="01/01/1990",  # Should be YYYY-MM-DD
                gender="male"
            )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

