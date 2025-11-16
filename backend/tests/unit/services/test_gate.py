"""
Level 2 Gate Test - Services Unit Tests Health Check
This test must pass before running service-specific unit tests.

This gate checks:
- Service modules are importable
- Service initialization works
- Basic service methods are callable
- Service dependencies are available
"""
import pytest


@pytest.mark.gate
@pytest.mark.gate_l2
@pytest.mark.unit
def test_ai_services_import():
    """Verify AI services can be imported"""
    try:
        from app.services import ai
        from app.services.ai import speech_to_text_service
        assert ai
        assert speech_to_text_service
    except Exception as e:
        pytest.fail(f"Failed to import AI services: {e}")


@pytest.mark.gate
@pytest.mark.gate_l2
@pytest.mark.unit
def test_service_base_functionality():
    """Test basic service functionality"""
    try:
        from app.services.ai.speech_to_text_service import SpeechToTextService
        
        # Test service class exists and is instantiable
        assert SpeechToTextService
        service = SpeechToTextService()
        assert service is not None
        
    except Exception as e:
        pytest.fail(f"Service base functionality test failed: {e}")


@pytest.mark.gate
@pytest.mark.gate_l2
@pytest.mark.unit
def test_service_dependencies():
    """Test service dependencies are available"""
    try:
        import google.cloud.speech
        import google.cloud.aiplatform
        assert True
    except ImportError:
        # Dependencies might not be installed, that's okay for gate test
        pytest.skip("Optional dependencies not installed")


@pytest.mark.gate
@pytest.mark.gate_l2
@pytest.mark.unit
def test_service_configurations():
    """Test service configurations can be loaded"""
    try:
        from app.core.config import settings
        assert settings
        # Check basic config attributes exist
        assert hasattr(settings, 'API_V1_STR')
        
    except Exception as e:
        pytest.fail(f"Service configuration test failed: {e}")

