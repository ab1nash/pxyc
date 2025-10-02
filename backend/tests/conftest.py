"""
Pytest configuration and fixtures for API testing
"""
import pytest
import sys
import os
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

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


@pytest.fixture
def setup_test_databases():
    """
    Set up in-memory test databases for tenant isolation testing.
    Creates separate databases for clinic_a and clinic_b, plus metadata database.
    """
    from app.database import Base, _clinic_engines, _clinic_session_makers
    from app.metadata_db import metadata_engine, metadata_session_maker, MetadataBase

    # Create in-memory SQLite databases for test clinics
    test_clinics = ["clinic_a", "clinic_b"]

    for clinic_id in test_clinics:
        # Create in-memory database
        engine = create_engine(
            "sqlite:///:memory:", connect_args={"check_same_thread": False}
        )

        # Store in global cache
        _clinic_engines[clinic_id] = engine
        _clinic_session_makers[clinic_id] = sessionmaker(
            autocommit=False, autoflush=False, bind=engine
        )

        # Create all tables
        Base.metadata.create_all(bind=engine)

    # Also create metadata database for user registry
    if metadata_engine:
        MetadataBase.metadata.drop_all(bind=metadata_engine)
        MetadataBase.metadata.create_all(bind=metadata_engine)

    yield

    # Cleanup clinic databases
    for clinic_id in test_clinics:
        if clinic_id in _clinic_engines:
            _clinic_engines[clinic_id].dispose()
            del _clinic_engines[clinic_id]
        if clinic_id in _clinic_session_makers:
            del _clinic_session_makers[clinic_id]

    # Cleanup metadata database
    if metadata_engine:
        MetadataBase.metadata.drop_all(bind=metadata_engine)
