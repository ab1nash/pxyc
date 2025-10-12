"""
Lean integration test for claim generation API

Tests the end-to-end claim generation workflow through the API
"""
import pytest
from fastapi.testclient import TestClient


def test_generate_claim_endpoint_structure():
    """
    Test that claim generation endpoint structure is correct
    
    Note: This is a structure test. Full integration testing would require
    database setup and authentication mocking.
    """
    from app.api.claims import GenerateClaimRequest
    
    # Test request model validation
    request = GenerateClaimRequest(
        encounter_id="enc123",
        patient_id="pat123",
        rendering_provider_id="prov123",
        billing_provider_id="org123",
        prior_authorization_number="AUTH123",
        is_emergency=False,
        notes="Test claim"
    )
    
    assert request.encounter_id == "enc123"
    assert request.patient_id == "pat123"
    assert request.prior_authorization_number == "AUTH123"
    assert request.is_emergency is False


def test_service_context_builder():
    """Test the service context building helper"""
    from app.api.claims import _build_service_context
    from app.api.claims import GenerateClaimRequest
    
    request = GenerateClaimRequest(
        encounter_id="enc123",
        patient_id="pat123",
        rendering_provider_id="prov123",
        billing_provider_id="org123"
    )
    
    # Mock database session
    service_context = _build_service_context(request, "test_clinic", None)
    
    assert service_context.patient_id == "pat123"
    assert service_context.clinic_id == "test_clinic"
    assert service_context.encounter_id == "enc123"
    assert len(service_context.clinical_diagnoses) > 0
    assert service_context.service_type == "Individual Psychotherapy"


def test_cms1500_pdf_adapter():
    """Test PDF adapter can generate mock PDF"""
    from app.payer_integration.cms1500_pdf_adapter import CMS1500PDFAdapter
    from app.models.canonical_claim import (
        CanonicalClaimModel, PayerInfo, InsuredInfo, ProviderInfo,
        ClaimDetails, ClaimTotals, DiagnosisInfo, ServiceLine
    )
    from datetime import datetime
    
    # Create minimal canonical claim
    claim = CanonicalClaimModel(
        claim_id="CLM-TEST-001",
        clinic_id="test_clinic",
        patient_id="pat123",
        payer=PayerInfo(name="Test Payer", address="123 Payer St"),
        patient={
            "first_name": "John",
            "last_name": "Doe",
            "date_of_birth": "1980-01-01",
            "gender": "M"
        },
        insured=InsuredInfo(
            name="John Doe",
            member_id="MEM123",
            relationship_to_patient="self"
        ),
        billing_provider=ProviderInfo(
            full_name="Test Clinic",
            npi="1234567890"
        ),
        rendering_provider=ProviderInfo(
            full_name="Dr. Smith",
            npi="0987654321"
        ),
        claim_details=ClaimDetails(),
        diagnoses=[
            DiagnosisInfo(pointer="A", code="F331", description="Depression")
        ],
        service_lines=[
            ServiceLine(
                date_of_service="2024-01-15",
                place_of_service="11",
                cpt_code="90834",
                diagnosis_pointers=["A"],
                charges=150.0,
                units=1,
                rendering_provider_npi="0987654321"
            )
        ],
        claim_totals=ClaimTotals(total_charges=150.0, amount_paid=0.0)
    )
    
    adapter = CMS1500PDFAdapter()
    pdf_bytes = adapter.generate(claim)
    
    assert pdf_bytes is not None
    assert len(pdf_bytes) > 0
    assert pdf_bytes.startswith(b'%PDF-')  # Valid PDF starts with PDF header


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

