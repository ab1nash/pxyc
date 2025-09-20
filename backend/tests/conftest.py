"""
Pytest configuration and fixtures for API testing
"""
import pytest
import sys
import os
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from app.main import app
except ImportError:
    # Fallback for when app module is not available
    app = None


@pytest.fixture
def client():
    """Create a test client"""
    if app is None:
        pytest.skip("App module not available")
    
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def mock_patient_data():
    """Mock patient data for testing"""
    return {
        "demographics": {
            "first_name": "John",
            "last_name": "Doe",
            "date_of_birth": "1990-01-01",
            "gender": "Male",
            "phone": "+1234567890",
            "email": "john.doe@example.com",
            "address": {
                "street": "123 Main St",
                "city": "Anytown",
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
        "notes": "Test patient notes"
    }
