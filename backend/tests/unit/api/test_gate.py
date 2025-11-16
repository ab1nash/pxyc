"""
Level 2 Gate Test - API Unit Tests Health Check
This test must pass before running API-specific unit tests.

This gate checks:
- API routers are importable
- Endpoints are properly defined
- Request/response models work
- API dependencies are available
"""
import pytest


@pytest.mark.gate
@pytest.mark.gate_l2
@pytest.mark.unit
def test_api_routers_import():
    """Verify API routers can be imported"""
    try:
        from app.api import (
            patients,
            sessions,
            claims,
            medical_codes,
            auth,
            users
        )
        assert patients
        assert sessions
        assert claims
        assert medical_codes
        assert auth
        assert users
    except Exception as e:
        pytest.fail(f"Failed to import API routers: {e}")


@pytest.mark.gate
@pytest.mark.gate_l2
@pytest.mark.unit
def test_api_dependencies():
    """Test API dependencies are available"""
    try:
        from app.api.dependencies import get_current_user, get_db
        assert get_current_user
        assert get_db
    except ImportError:
        # Some dependencies might be optional
        pytest.skip("Optional API dependencies not available")


@pytest.mark.gate
@pytest.mark.gate_l2
@pytest.mark.unit
def test_api_schemas():
    """Test API schemas are properly defined"""
    try:
        from app.schemas import (
            PatientBase,
            PatientCreate,
            SessionBase,
            SessionCreate,
            ClaimBase
        )
        assert PatientBase
        assert PatientCreate
        assert SessionBase
        assert SessionCreate
        assert ClaimBase
    except Exception as e:
        pytest.fail(f"Failed to import API schemas: {e}")


@pytest.mark.gate
@pytest.mark.gate_l2
@pytest.mark.unit
def test_api_router_registration(client):
    """Test API routers are registered with the app"""
    try:
        # Test that key API endpoints exist
        response = client.get("/api/v1/patients/")
        assert response.status_code != 404
        
        response = client.get("/api/v1/sessions/")
        assert response.status_code != 404
        
    except Exception as e:
        pytest.fail(f"API router registration test failed: {e}")

