"""
Level 0 Gate Test - Root Test Suite Health Check
This test must pass before running any other tests.

This gate test checks:
- Python environment and imports
- FastAPI app initialization
- Basic database connectivity
- Core dependencies availability
"""
import pytest
import sys
import os


@pytest.mark.gate
@pytest.mark.gate_l0
def test_python_environment():
    """Verify Python version and basic environment"""
    assert sys.version_info >= (3, 8), "Python 3.8+ required"
    assert sys.executable, "Python executable must be available"


@pytest.mark.gate
@pytest.mark.gate_l0
def test_core_imports():
    """Verify all core modules can be imported"""
    try:
        import fastapi
        import sqlalchemy
        import pydantic
        import pytest
        assert True
    except ImportError as e:
        pytest.fail(f"Failed to import core dependency: {e}")


@pytest.mark.gate
@pytest.mark.gate_l0
def test_app_initialization():
    """Verify FastAPI app can be initialized"""
    try:
        from app.main import app
        assert app is not None
        assert hasattr(app, 'routes')
        assert len(app.routes) > 0
    except Exception as e:
        pytest.fail(f"Failed to initialize app: {e}")


@pytest.mark.gate
@pytest.mark.gate_l0
def test_database_module():
    """Verify database module is accessible"""
    try:
        from app.database import Base
        from sqlalchemy import create_engine
        
        # Test in-memory database creation
        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(bind=engine)
        engine.dispose()
        assert True
    except Exception as e:
        pytest.fail(f"Database module check failed: {e}")


@pytest.mark.gate
@pytest.mark.gate_l0
def test_basic_api_health(client):
    """Verify basic API health endpoint works"""
    try:
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
    except Exception as e:
        pytest.fail(f"Health check failed: {e}")

