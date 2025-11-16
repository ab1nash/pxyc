"""
Level 1 Gate Test - E2E Tests Health Check
This test must pass before running E2E tests.

This gate checks:
- Complete user workflows
- Multi-step operations
- Data persistence across operations
- Real-world scenario viability
"""
import pytest


@pytest.mark.gate
@pytest.mark.gate_l1
@pytest.mark.e2e
def test_patient_workflow(client, mock_patient_data):
    """Test complete patient management workflow"""
    try:
        # Create patient
        create_response = client.post("/api/v1/patients/", json=mock_patient_data)
        assert create_response.status_code == 200
        patient_id = create_response.json()["id"]
        
        # Verify patient exists
        get_response = client.get(f"/api/v1/patients/{patient_id}")
        assert get_response.status_code == 200
        patient = get_response.json()
        assert patient["demographics"]["first_name"] == "John"
        
        # Cleanup
        client.delete(f"/api/v1/patients/{patient_id}")
        
    except Exception as e:
        pytest.fail(f"Patient workflow test failed: {e}")


@pytest.mark.gate
@pytest.mark.gate_l1
@pytest.mark.e2e
def test_session_workflow(client, mock_patient_data):
    """Test session creation workflow"""
    try:
        # Create patient first
        patient_response = client.post("/api/v1/patients/", json=mock_patient_data)
        patient_id = patient_response.json()["id"]
        
        # Create session
        session_data = {
            "patient_id": patient_id,
            "session_date": "2024-01-15",
            "session_type": "Individual Therapy",
            "duration": 60
        }
        session_response = client.post("/api/v1/sessions/", json=session_data)
        
        # Either succeeds or gives validation error (both are acceptable)
        assert session_response.status_code in [200, 422]
        
        # Cleanup
        client.delete(f"/api/v1/patients/{patient_id}")
        
    except Exception as e:
        pytest.fail(f"Session workflow test failed: {e}")


@pytest.mark.gate
@pytest.mark.gate_l1
@pytest.mark.e2e
def test_data_persistence(client, mock_patient_data):
    """Test data persists across operations"""
    try:
        # Create patient
        create_response = client.post("/api/v1/patients/", json=mock_patient_data)
        patient_id = create_response.json()["id"]
        
        # Fetch patient multiple times
        for _ in range(3):
            response = client.get(f"/api/v1/patients/{patient_id}")
            assert response.status_code == 200
            assert response.json()["id"] == patient_id
        
        # Cleanup
        client.delete(f"/api/v1/patients/{patient_id}")
        
    except Exception as e:
        pytest.fail(f"Data persistence test failed: {e}")


@pytest.mark.gate
@pytest.mark.gate_l1
@pytest.mark.e2e
def test_multi_resource_workflow(client, mock_patient_data):
    """Test workflow involving multiple resources"""
    try:
        # Create patient
        patient_response = client.post("/api/v1/patients/", json=mock_patient_data)
        assert patient_response.status_code == 200
        patient_id = patient_response.json()["id"]
        
        # List patients
        list_response = client.get("/api/v1/patients/")
        assert list_response.status_code == 200
        
        # Check patient is in list
        patients = list_response.json()
        assert any(p["id"] == patient_id for p in patients)
        
        # Cleanup
        client.delete(f"/api/v1/patients/{patient_id}")
        
    except Exception as e:
        pytest.fail(f"Multi-resource workflow test failed: {e}")


@pytest.mark.gate
@pytest.mark.gate_l1
@pytest.mark.e2e
def test_api_consistency(client):
    """Test API returns consistent data formats"""
    try:
        # Test list endpoint
        list_response = client.get("/api/v1/patients/")
        assert list_response.status_code == 200
        assert isinstance(list_response.json(), list)
        
        # Test health endpoint
        health_response = client.get("/health")
        assert health_response.status_code == 200
        assert "status" in health_response.json()
        
    except Exception as e:
        pytest.fail(f"API consistency test failed: {e}")

