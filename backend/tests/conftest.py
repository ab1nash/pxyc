"""
Pytest configuration and fixtures for API testing

This conftest provides a fully synthetic test environment that:
- Mocks all GCP/Vertex AI dependencies
- Uses in-memory SQLite databases
- Provides synthetic gazetteers and datasets (via test_data_generators)
- Never requires real cloud credentials

All test data is generated through test_data_generators.py for consistency.
"""

import pytest
import sys
import os
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch, MagicMock
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import centralized test data generators
from tests.test_data_generators import (
    SyntheticDataStore,
    get_all_synthetic_cpt_codes,
    get_all_synthetic_icd_codes,
    get_synthetic_state_rules,
    get_synthetic_payer_rules,
)


# ============================================================================
# GCP/Vertex AI Mocking - Applied at Session Level
# ============================================================================


@pytest.fixture(scope="session", autouse=True)
def mock_gcp_dependencies():
    """
    Mock all GCP dependencies for the entire test session.
    This ensures no test ever tries to connect to real GCP services.
    Uses SyntheticDataStore for consistent mock responses.
    """
    # Mock Vertex AI Config
    with patch("app.core.ai_core.vertex_config.get_vertex_config") as mock_config:
        mock_vertex_config = Mock()
        mock_vertex_config.project_id = "test-synthetic-project"
        mock_vertex_config.location = "test-region"
        mock_vertex_config.model_name = "test-model"
        mock_vertex_config.training_bucket = "test-bucket"
        mock_config.return_value = mock_vertex_config

        # Mock Vertex AI Client - uses test_data_generators
        with patch(
            "app.core.ai_core.vertex_client.VertexAIClient"
        ) as mock_vertex_client:
            mock_client_instance = SyntheticDataStore.get_mock_vertex_ai_client()
            mock_vertex_client.return_value = mock_client_instance

            # Mock Google Cloud Storage
            with patch("google.cloud.storage.Client") as mock_storage:
                mock_storage_client = Mock()
                mock_storage.return_value = mock_storage_client

                # Mock Vertex AI initialization
                with patch("vertexai.init") as mock_vertex_init:
                    mock_vertex_init.return_value = None

                    yield


@pytest.fixture(scope="session")
def synthetic_gazetteers():
    """
    Provide synthetic gazetteers from centralized test data store.
    Uses test_data_generators.SyntheticDataStore for consistency.
    """
    gazetteers = SyntheticDataStore.GAZETTEERS.copy()
    gazetteers["cpt_codes"] = get_all_synthetic_cpt_codes()
    gazetteers["icd_codes"] = get_all_synthetic_icd_codes()
    gazetteers["modifiers"] = list(SyntheticDataStore.MEDICAL_CODES["modifiers"].keys())
    gazetteers["place_of_service_codes"] = list(
        SyntheticDataStore.MEDICAL_CODES["place_of_service"].keys()
    )
    return gazetteers


@pytest.fixture(scope="session")
def synthetic_clinical_data():
    """
    Provide synthetic clinical documentation from centralized test data store.
    Uses test_data_generators.SyntheticDataStore for consistency.
    """
    return {
        "clinical_note": SyntheticDataStore.get_synthetic_clinical_note(),
        "clinical_note_crisis": SyntheticDataStore.get_synthetic_clinical_note(
            "crisis_intervention"
        ),
        "clinical_note_group": SyntheticDataStore.get_synthetic_clinical_note(
            "group_therapy"
        ),
        "session_types": ["individual", "group", "family", "crisis"],
        "session_durations": [30, 45, 60, 90],
    }


@pytest.fixture(scope="session")
def synthetic_billing_rules():
    """
    Provide synthetic billing rules from centralized test data store.
    Uses test_data_generators.SyntheticDataStore for consistency.
    """
    return SyntheticDataStore.BILLING_RULES


try:
    from main import app
except ImportError:
    # Fallback for when app module is not available
    app = None


@pytest.fixture
def client():
    """Create a test client with mocked authentication"""
    if app is None:
        pytest.skip("App module not available")

    # Mock authentication for tests
    from app.core.auth_core.auth_middleware import get_current_auth_context, AuthContext

    async def mock_auth_context():
        """Mock auth context for testing"""
        return AuthContext(
            user_id="test-user-123",
            clinic_id="test_clinic",
            username="testuser",
            email="test@example.com",
            role="admin",
            token="test-token-123",
        )

    # Override the authentication dependency
    app.dependency_overrides[get_current_auth_context] = mock_auth_context

    with TestClient(app) as test_client:
        yield test_client

    # Clean up overrides
    app.dependency_overrides.clear()


@pytest.fixture
def mock_patient_data():
    """
    Synthetic patient data from centralized test data store.
    Uses test_data_generators.SyntheticDataStore for consistency.
    IMPORTANT: This is completely synthetic data - not real patient information.
    """
    patient = SyntheticDataStore.get_synthetic_patient()
    # Format for API compatibility
    return {
        "demographics": {
            "first_name": patient["first_name"],
            "last_name": patient["last_name"],
            "date_of_birth": patient["date_of_birth"],
            "gender": patient["gender"],
            "phone": patient["phone"],
            "email": patient["email"],
            "address": patient["address"],
        },
        "insurance": patient["insurance"],
        "notes": patient["notes"],
    }


@pytest.fixture
def synthetic_patient():
    """Direct access to synthetic patient data."""
    return SyntheticDataStore.get_synthetic_patient()


@pytest.fixture
def synthetic_session():
    """Direct access to synthetic session data."""
    return SyntheticDataStore.get_synthetic_session_data()


@pytest.fixture
def synthetic_claim():
    """Direct access to synthetic claim data."""
    return SyntheticDataStore.get_synthetic_claim_data()


@pytest.fixture
def mock_ai_response():
    """Mock AI response for code extraction."""
    return SyntheticDataStore.get_mock_ai_code_extraction_response()


@pytest.fixture
def patient_cohort():
    """Generate a cohort of synthetic patients."""
    return SyntheticDataStore.generate_patient_cohort(10)


@pytest.fixture
def setup_test_databases():
    """
    Set up in-memory test databases for tenant isolation testing.
    Creates separate databases for clinic_a and clinic_b, plus metadata database.
    """
    from app.database import Base, _clinic_engines, _clinic_session_makers
    from app.metadata_db import metadata_engine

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
        Base.metadata.drop_all(bind=metadata_engine)
        Base.metadata.create_all(bind=metadata_engine)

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
        Base.metadata.drop_all(bind=metadata_engine)
