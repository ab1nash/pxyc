"""
Level 1 Gate Test - Integration Tests Health Check
This test must pass before running integration tests.

This gate checks:
- API endpoint availability
- Database integration
- Cross-service communication
- External service mocking capability
"""
import pytest


@pytest.mark.gate
@pytest.mark.gate_l1
@pytest.mark.integration
def test_api_endpoints_available(client, populate_test_clinic_db):
    """Verify main API endpoints are available"""
    endpoints = [
        "/health",
        "/api/v1/patients/",
        "/api/v1/sessions/",
        "/api/v1/claims/",
    ]

    for endpoint in endpoints:
        response = client.get(endpoint)
        # Should not be 404 (endpoint exists)
        assert response.status_code != 404, f"Endpoint {endpoint} not found"


@pytest.mark.gate
@pytest.mark.gate_l1
@pytest.mark.integration
def test_database_connection(client, populate_test_clinic_db):
    """Test database can be accessed through API"""
    try:
        response = client.get("/api/v1/patients/")
        assert response.status_code in [200, 401], "Database connection failed"
    except Exception as e:
        pytest.fail(f"Database connection test failed: {e}")


@pytest.mark.gate
@pytest.mark.gate_l1
@pytest.mark.integration
def test_crud_operations(client, mock_patient_data, populate_test_clinic_db):
    """Test basic CRUD operations work"""
    try:
        # Create
        create_response = client.post("/api/v1/patients/", json=mock_patient_data)
        assert create_response.status_code == 200
        patient_id = create_response.json()["id"]

        # Read
        get_response = client.get(f"/api/v1/patients/{patient_id}")
        assert get_response.status_code == 200

        # Delete
        delete_response = client.delete(f"/api/v1/patients/{patient_id}")
        assert delete_response.status_code == 200

    except Exception as e:
        pytest.fail(f"CRUD operations test failed: {e}")


@pytest.mark.gate
@pytest.mark.gate_l1
@pytest.mark.integration
def test_error_handling(client, populate_test_clinic_db):
    """Test API error handling works"""
    try:
        # Test validation error
        response = client.post("/api/v1/patients/", json={"invalid": "data"})
        assert response.status_code == 422

        # Test not found error
        response = client.get("/api/v1/patients/nonexistent-id")
        assert response.status_code == 404

    except Exception as e:
        pytest.fail(f"Error handling test failed: {e}")


@pytest.mark.gate
@pytest.mark.gate_l1
@pytest.mark.integration
def test_cors_configuration(client):
    """Test CORS is properly configured"""
    try:
        response = client.options(
            "/api/v1/patients/",
            headers={
                "Origin": "http://localhost:3001",
                "Access-Control-Request-Method": "GET"
            }
        )
        assert response.status_code == 200
        
    except Exception as e:
        pytest.fail(f"CORS configuration test failed: {e}")
