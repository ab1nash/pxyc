"""
Tests for FHIR Bundle Builders (PAS workflow)
"""
import pytest
import json
from pathlib import Path
from app.fhir.builders.bundle_builder import PASBundleBuilder


def load_fixture(filename: str) -> dict:
    """Load test fixture"""
    fixture_path = Path(__file__).parent.parent / "fixtures" / filename
    with open(fixture_path) as f:
        return json.load(f)


class TestPASBundleBuilder:
    """Test PAS Request Bundle builder"""
    
    def test_build_complete_pas_bundle(self):
        """Test building complete PAS request bundle with all resources"""
        # Load fixtures
        patient = load_fixture("sample_patient.json")
        session = load_fixture("sample_session.json")
        provider = load_fixture("sample_provider.json")
        organization = load_fixture("sample_organization.json")
        payer = load_fixture("sample_payer.json")
        
        # Build PAS bundle
        builder = PASBundleBuilder()
        bundle = builder.build_pa_request(
            pxyc_patient=patient,
            pxyc_session=session,
            pxyc_provider=provider,
            pxyc_organization=organization,
            pxyc_payer=payer
        )
        
        # Validate bundle
        assert bundle.resource_type == "Bundle"
        assert bundle.type == "collection"
        assert bundle.timestamp is not None
        assert bundle.entry is not None
        
        # Count entries (should have multiple resources)
        # Expected: Patient, Practitioner, Organization(s), Coverage, Condition, ServiceRequest, Claim
        assert len(bundle.entry) >= 7
        
        # Validate entry types
        resource_types = [entry.resource.resource_type for entry in bundle.entry]
        assert "Patient" in resource_types
        assert "Practitioner" in resource_types
        assert "Organization" in resource_types
        assert "Coverage" in resource_types
        assert "Condition" in resource_types
        assert "ServiceRequest" in resource_types
        assert "Claim" in resource_types
    
    def test_pas_claim_has_correct_use(self):
        """Test that PAS Claim has use='preauthorization'"""
        patient = load_fixture("sample_patient.json")
        session = load_fixture("sample_session.json")
        provider = load_fixture("sample_provider.json")
        organization = load_fixture("sample_organization.json")
        payer = load_fixture("sample_payer.json")
        
        builder = PASBundleBuilder()
        bundle = builder.build_pa_request(
            pxyc_patient=patient,
            pxyc_session=session,
            pxyc_provider=provider,
            pxyc_organization=organization,
            pxyc_payer=payer
        )
        
        # Find Claim resource
        claim = None
        for entry in bundle.entry:
            if entry.resource.resource_type == "Claim":
                claim = entry.resource
                break
        
        assert claim is not None
        assert claim.use == "preauthorization"  # Critical for PAS
        assert claim.status == "active"
    
    def test_bundle_json_serialization(self):
        """Test that complete bundle can be serialized to JSON"""
        patient = load_fixture("sample_patient.json")
        session = load_fixture("sample_session.json")
        provider = load_fixture("sample_provider.json")
        organization = load_fixture("sample_organization.json")
        payer = load_fixture("sample_payer.json")
        
        builder = PASBundleBuilder()
        bundle = builder.build_pa_request(
            pxyc_patient=patient,
            pxyc_session=session,
            pxyc_provider=provider,
            pxyc_organization=organization,
            pxyc_payer=payer
        )
        
        # Should not raise exception
        bundle_dict = bundle.dict()
        
        assert bundle_dict["resourceType"] == "Bundle"
        assert "entry" in bundle_dict
        assert len(bundle_dict["entry"]) >= 7
    
    def test_bundle_contains_valid_references(self):
        """Test that resources in bundle have proper references"""
        patient = load_fixture("sample_patient.json")
        session = load_fixture("sample_session.json")
        provider = load_fixture("sample_provider.json")
        organization = load_fixture("sample_organization.json")
        payer = load_fixture("sample_payer.json")
        
        builder = PASBundleBuilder()
        bundle = builder.build_pa_request(
            pxyc_patient=patient,
            pxyc_session=session,
            pxyc_provider=provider,
            pxyc_organization=organization,
            pxyc_payer=payer
        )
        
        # Extract resource IDs
        patient_id = None
        provider_id = None
        
        for entry in bundle.entry:
            if entry.resource.resource_type == "Patient":
                patient_id = entry.resource.id
            elif entry.resource.resource_type == "Practitioner":
                provider_id = entry.resource.id
        
        assert patient_id is not None
        assert provider_id is not None
        
        # Check that Claim references these resources
        claim = None
        for entry in bundle.entry:
            if entry.resource.resource_type == "Claim":
                claim = entry.resource
                break
        
        assert claim is not None
        assert f"Patient/{patient_id}" in claim.patient.reference
        assert f"Practitioner/{provider_id}" in claim.provider.reference
    
    def test_bundle_includes_diagnosis(self):
        """Test that bundle includes Condition resource for diagnosis"""
        patient = load_fixture("sample_patient.json")
        session = load_fixture("sample_session.json")
        provider = load_fixture("sample_provider.json")
        organization = load_fixture("sample_organization.json")
        payer = load_fixture("sample_payer.json")
        
        builder = PASBundleBuilder()
        bundle = builder.build_pa_request(
            pxyc_patient=patient,
            pxyc_session=session,
            pxyc_provider=provider,
            pxyc_organization=organization,
            pxyc_payer=payer
        )
        
        # Find Condition resource
        condition = None
        for entry in bundle.entry:
            if entry.resource.resource_type == "Condition":
                condition = entry.resource
                break
        
        assert condition is not None
        # Check ICD-10 code is present
        assert condition.code is not None
        assert condition.code.coding[0].system == "http://hl7.org/fhir/sid/icd-10-cm"
        assert "F41.1" in condition.code.coding[0].code

