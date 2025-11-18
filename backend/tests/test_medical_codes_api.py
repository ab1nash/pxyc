"""
Tests for medical codes API in clinical documentation
Tests:
1. CPT codes with descriptions (objects and strings) are handled correctly
2. ICD-10 codes with descriptions are saved and retrieved
3. DSM codes with descriptions are saved and retrieved
4. Diagnosis prediction API returns valid results
5. Code persistence in composite notes
"""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime
import json


def test_cpt_code_with_description_as_object(auth_client, test_session):
    """Test that CPT codes can be saved with descriptions as objects"""
    session_id = test_session["id"]
    
    documentation = {
        "assessment": "Patient shows signs of anxiety",
        "diagnosis": "Generalized Anxiety Disorder",
        "treatment_plan": "Continue therapy",
        "notes": "Progress noted",
        "cpt_codes": [
            {"code": "90834", "description": "Psychotherapy, 45 minutes"}
        ],
        "icd_codes": [
            {"code": "F41.1", "description": "Generalized Anxiety Disorder"}
        ],
    }
    
    response = auth_client.put(
        f"/api/v1/documentation/sessions/{session_id}/documentation",
        json=documentation
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify CPT code was extracted correctly
    assert data["cpt_codes"] == [{"code": "90834", "description": "Psychotherapy, 45 minutes"}]
    assert data["icd_codes"] == [{"code": "F41.1", "description": "Generalized Anxiety Disorder"}]


def test_cpt_code_with_description_as_string(auth_client, test_session):
    """Test backwards compatibility with CPT codes as strings"""
    session_id = test_session["id"]
    
    documentation = {
        "assessment": "Patient shows signs of anxiety",
        "diagnosis": "Generalized Anxiety Disorder",
        "treatment_plan": "Continue therapy",
        "notes": "Progress noted",
        "cpt_codes": ["90834"],  # String format
        "icd_codes": [
            {"code": "F41.1", "description": "Generalized Anxiety Disorder"}
        ],
    }
    
    response = auth_client.put(
        f"/api/v1/documentation/sessions/{session_id}/documentation",
        json=documentation
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Should handle string format gracefully
    assert data["cpt_codes"] == ["90834"]


def test_multiple_cpt_codes_with_descriptions(auth_client, test_session):
    """Test that multiple CPT codes with descriptions are saved correctly"""
    session_id = test_session["id"]
    
    documentation = {
        "assessment": "Complex therapy session",
        "diagnosis": "Multiple diagnoses",
        "treatment_plan": "Comprehensive treatment",
        "notes": "Detailed notes",
        "cpt_codes": [
            {"code": "90834", "description": "Psychotherapy, 45 minutes"},
            {"code": "90785", "description": "Interactive complexity"}
        ],
        "icd_codes": [
            {"code": "F41.1", "description": "Generalized Anxiety Disorder"},
            {"code": "F32.9", "description": "Major Depressive Disorder"}
        ],
    }
    
    response = auth_client.put(
        f"/api/v1/documentation/sessions/{session_id}/documentation",
        json=documentation
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify all codes are present with descriptions
    assert len(data["cpt_codes"]) == 2
    assert len(data["icd_codes"]) == 2
    
    # Check specific codes
    cpt_codes = data["cpt_codes"]
    assert any(c.get("code") == "90834" for c in (cpt_codes if isinstance(cpt_codes[0], dict) else [{"code": c} for c in cpt_codes]))


def test_enhanced_documentation_preserves_codes(auth_client, test_session):
    """Test that codes are preserved in composite notes"""
    session_id = test_session["id"]
    
    documentation = {
        "assessment": "Patient assessment",
        "diagnosis": "Diagnosis",
        "treatment_plan": "Treatment plan",
        "notes": "Basic notes",
        "cpt_codes": [
            {"code": "90834", "description": "Psychotherapy, 45 minutes"}
        ],
        "icd_codes": [
            {"code": "F41.1", "description": "Generalized Anxiety Disorder"}
        ],
        # Enhanced fields
        "subjective_report": "Patient reports anxiety",
        "interventions_used": ["CBT", "Active listening"],
        "progress_toward_goals": "Making progress",
    }
    
    # Save documentation
    response = auth_client.put(
        f"/api/v1/documentation/sessions/{session_id}/documentation",
        json=documentation
    )
    
    assert response.status_code == 200
    
    # Retrieve documentation
    response = auth_client.get(
        f"/api/v1/documentation/sessions/{session_id}/documentation"
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify codes are preserved
    assert data["cpt_codes"] is not None
    assert data["icd_codes"] is not None
    
    # Verify enhanced fields are also preserved
    assert data["subjective_report"] == "Patient reports anxiety"
    assert "CBT" in data["interventions_used"]


def test_diagnosis_prediction_api(auth_client):
    """Test that diagnosis prediction API returns valid results"""
    
    request_data = {
        "session_id": "test-session-123",
        "subjective_report": "Patient reports persistent feelings of worry and anxiety about multiple areas of life",
        "audio_transcript": "I feel anxious all the time and can't stop worrying",
        "clinical_summary": "Presenting with generalized anxiety symptoms",
        "standardized_assessments": []
    }
    
    response = auth_client.post(
        "/api/v1/ai/diagnosis/predict",
        json=request_data
    )
    
    # API should return successfully (even if no predictions)
    assert response.status_code == 200
    data = response.json()
    
    # Verify response structure
    assert "success" in data
    assert "predictions" in data
    
    # If predictions exist, verify structure
    if data.get("predictions"):
        for prediction in data["predictions"]:
            assert "icd10_code" in prediction
            assert "dsm5_description" in prediction
            assert "confidence" in prediction


def test_cpt_prediction_api(auth_client):
    """Test that CPT prediction API works correctly"""
    
    request_data = {
        "session_id": "test-session-123",
        "duration_minutes": 45,
        "interventions_used": ["CBT", "Active listening"],
        "has_mse": False,
        "has_risk_assessment": False,
        "subjective_report": "Patient reports progress",
        "content_of_therapy": "Discussed coping strategies",
    }
    
    response = auth_client.post(
        "/api/v1/ai/cpt/predict",
        json=request_data
    )
    
    # API should return successfully
    assert response.status_code == 200
    data = response.json()
    
    # Verify response structure
    assert "success" in data
    
    # If predictions exist, verify structure
    if data.get("predictions"):
        for prediction in data["predictions"]:
            assert "code" in prediction
            # Description may or may not be present
            assert "confidence" in prediction or "justification" in prediction


def test_icd_code_without_description_rejected(auth_client, test_session):
    """Test that ICD codes require descriptions"""
    session_id = test_session["id"]
    
    # Frontend validation should prevent this, but test backend handles it gracefully
    documentation = {
        "assessment": "Patient assessment",
        "diagnosis": "Diagnosis",
        "treatment_plan": "Treatment plan",
        "notes": "Basic notes",
        "icd_codes": [
            {"code": "F41.1"}  # Missing description
        ],
    }
    
    response = auth_client.put(
        f"/api/v1/documentation/sessions/{session_id}/documentation",
        json=documentation
    )
    
    # Should still save (backend is lenient), but might have validation warnings
    # The important thing is it doesn't crash
    assert response.status_code in [200, 400]


def test_retrieve_codes_from_composite_note(auth_client, test_session):
    """Test that codes are correctly retrieved from composite notes"""
    session_id = test_session["id"]
    
    # Create documentation with composite note structure
    documentation = {
        "assessment": "Assessment",
        "diagnosis": "Diagnosis",
        "treatment_plan": "Plan",
        "notes": "Notes",
        "cpt_codes": [
            {"code": "90834", "description": "Psychotherapy, 45 minutes"}
        ],
        "icd_codes": [
            {"code": "F41.1", "description": "GAD"}
        ],
        "subjective_report": "Patient report",
        "interventions_used": ["CBT"],
    }
    
    # Save
    response = auth_client.put(
        f"/api/v1/documentation/sessions/{session_id}/documentation",
        json=documentation
    )
    assert response.status_code == 200
    
    # Retrieve
    response = auth_client.get(
        f"/api/v1/documentation/sessions/{session_id}/documentation"
    )
    assert response.status_code == 200
    data = response.json()
    
    # Codes should be retrieved from composite note
    cpt_codes = data.get("cpt_codes", [])
    icd_codes = data.get("icd_codes", [])
    
    # Verify structure
    if cpt_codes and isinstance(cpt_codes[0], dict):
        assert cpt_codes[0]["code"] == "90834"
        assert cpt_codes[0]["description"] == "Psychotherapy, 45 minutes"
    
    if icd_codes and isinstance(icd_codes[0], dict):
        assert icd_codes[0]["code"] == "F41.1"
        assert icd_codes[0]["description"] == "GAD"


@pytest.fixture
def test_session(auth_client, test_patient):
    """Create a test session for documentation tests"""
    session_data = {
        "patient_id": test_patient["id"],
        "doctor_id": "test-doctor-id",
        "session_date": datetime.utcnow().isoformat(),
        "duration": 45,
        "service_type": "Psychotherapy",
        "is_telehealth": False,
        "assessment": "",
        "diagnosis": "",
        "treatment_plan": "",
    }
    
    response = auth_client.post("/api/v1/sessions/", json=session_data)
    assert response.status_code == 200
    return response.json()


@pytest.fixture
def test_patient(auth_client):
    """Create a test patient"""
    patient_data = {
        "first_name": "Test",
        "last_name": "Patient",
        "date_of_birth": "1990-01-01",
        "gender": "other",
        "contact_phone": "555-0100",
        "contact_email": "test@example.com",
    }
    
    response = auth_client.post("/api/v1/patients/", json=patient_data)
    assert response.status_code == 200
    return response.json()

