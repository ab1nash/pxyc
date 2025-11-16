"""
Test configuration for error handling tests
"""
import pytest
import sys
import os
from unittest.mock import Mock, MagicMock, patch

# Add the backend directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


# Mock the database and other dependencies
@pytest.fixture(autouse=True)
def mock_dependencies():
    """Mock external dependencies for all tests"""
    try:
        with patch("app.database.get_db") as mock_get_db, patch(
            "app.services.session_service.SessionService", create=True
        ) as mock_session_service, patch(
            "app.services.claim_service.ClaimService", create=True
        ) as mock_claim_service:

            # Mock database session
            mock_db = Mock()
            mock_get_db.return_value = mock_db

            # Mock services
            mock_session_service.return_value = Mock()
            mock_claim_service.return_value = Mock()

            yield {
                "db": mock_db,
                "session_service": mock_session_service.return_value,
                "claim_service": mock_claim_service.return_value,
            }
    except Exception:
        # If mocking fails, just yield empty dict
        yield {}
