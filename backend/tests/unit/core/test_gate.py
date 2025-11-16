"""
Level 2 Gate Test - Core Unit Tests Health Check
This test must pass before running core-specific unit tests.

This gate checks:
- Core modules are importable
- Medical coding engines work
- Business logic is accessible
- Core utilities function
"""
import pytest


@pytest.mark.gate
@pytest.mark.gate_l2
@pytest.mark.unit
def test_core_modules_import():
    """Verify core modules can be imported"""
    try:
        from app.core import config
        from app.core import security
        assert config
        assert security
    except Exception as e:
        pytest.fail(f"Failed to import core modules: {e}")


@pytest.mark.gate
@pytest.mark.gate_l2
@pytest.mark.unit
def test_medical_coding_import():
    """Test medical coding modules can be imported"""
    try:
        from app.core.medical_coding import base_engine
        from app.core.medical_coding.base_engine import MedicalCodingEngine
        assert base_engine
        assert MedicalCodingEngine
    except Exception as e:
        pytest.fail(f"Failed to import medical coding: {e}")


@pytest.mark.gate
@pytest.mark.gate_l2
@pytest.mark.unit
def test_medical_coding_engine():
    """Test medical coding engine initialization"""
    try:
        from app.core.medical_coding.base_engine import MedicalCodingEngine
        
        engine = MedicalCodingEngine()
        assert engine is not None
        
    except Exception as e:
        pytest.fail(f"Medical coding engine test failed: {e}")


@pytest.mark.gate
@pytest.mark.gate_l2
@pytest.mark.unit
def test_security_utilities():
    """Test security utilities are available"""
    try:
        from app.core.security import get_password_hash, verify_password
        
        # Test password hashing
        password = "test_password"
        hashed = get_password_hash(password)
        assert hashed != password
        assert verify_password(password, hashed)
        
    except Exception as e:
        pytest.fail(f"Security utilities test failed: {e}")


@pytest.mark.gate
@pytest.mark.gate_l2
@pytest.mark.unit
def test_config_loading():
    """Test configuration can be loaded"""
    try:
        from app.core.config import settings
        
        assert settings
        assert settings.API_V1_STR
        assert settings.PROJECT_NAME
        
    except Exception as e:
        pytest.fail(f"Config loading test failed: {e}")

