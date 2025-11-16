"""
Integration Tests for AI Services API Endpoints
Test-Driven Development for API layer
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.main import app
from app.core.auth_core.auth_middleware import get_current_auth_context, get_db_for_auth_context, AuthContext
from unittest.mock import MagicMock


# Test database setup
@pytest.fixture
def test_db():
    """Create in-memory test database"""
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    TestSessionLocal = sessionmaker(bind=engine)
    return TestSessionLocal()


@pytest.fixture
def mock_auth_context():
    """Mock authentication context"""
    context = MagicMock(spec=AuthContext)
    context.user_id = "test-user-123"
    context.clinic_id = "default_clinic"
    context.role = "admin"
    return context


@pytest.fixture
def client(test_db, mock_auth_context):
    """Test client with dependency overrides"""
    def override_get_db():
        try:
            yield test_db
        finally:
            pass
    
    def override_get_auth():
        return mock_auth_context
    
    app.dependency_overrides[get_db_for_auth_context] = override_get_db
    app.dependency_overrides[get_current_auth_context] = override_get_auth
    
    with TestClient(app) as c:
        yield c
    
    app.dependency_overrides.clear()


class TestAIConfigEndpoints:
    """Test AI configuration endpoints"""
    
    def test_get_ai_config(self, client):
        """Should get AI configuration"""
        response = client.get("/api/v1/ai/config")
        
        assert response.status_code == 200
        data = response.json()
        assert "clinic_id" in data
        assert "speech_to_text_enabled" in data
        assert "cpt_prediction_enabled" in data
    
    def test_get_ai_config_creates_default(self, client):
        """Should create default config if none exists"""
        response = client.get("/api/v1/ai/config")
        
        assert response.status_code == 200
        data = response.json()
        
        # Default config has all features enabled
        assert data["speech_to_text_enabled"] == True
        assert data["cpt_prediction_enabled"] == True
        assert data["rules_engine_enabled"] == True
    
    def test_update_ai_config(self, client):
        """Should update AI configuration"""
        updates = {
            "speech_to_text_enabled": False,
            "cpt_prediction_enabled": False
        }
        
        response = client.put("/api/v1/ai/config", json=updates)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert data["config"]["speech_to_text_enabled"] == False
        assert data["config"]["cpt_prediction_enabled"] == False
    
    def test_update_config_requires_admin(self, client, mock_auth_context):
        """Should reject non-admin users"""
        # Change role to non-admin
        mock_auth_context.role = "doctor"
        
        updates = {"speech_to_text_enabled": False}
        response = client.put("/api/v1/ai/config", json=updates)
        
        assert response.status_code == 403
        assert "admin" in response.json()["detail"].lower()


class TestCPTPredictionEndpoints:
    """Test CPT prediction endpoints"""
    
    def test_predict_cpt_codes(self, client):
        """Should predict CPT codes"""
        request_data = {
            "session_id": "test-session-001",
            "duration_minutes": 45,
            "interventions_used": ["cognitive behavioral therapy"],
            "has_mse": True,
            "audio_transcript": "Patient reports anxiety and discussed coping strategies"
        }
        
        response = client.post("/api/v1/ai/cpt/predict", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "predictions" in data
        assert len(data["predictions"]) >= 1
        
        # Should predict 90834 for 45-minute session
        base_pred = [p for p in data["predictions"] if p["type"] == "base"][0]
        assert base_pred["code"] == "90834"
        assert "confidence" in base_pred
    
    def test_predict_cpt_30_minute_session(self, client):
        """Should predict 90832 for 30-minute session"""
        request_data = {
            "session_id": "test-session-002",
            "duration_minutes": 30,
            "interventions_used": []
        }
        
        response = client.post("/api/v1/ai/cpt/predict", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        base_pred = [p for p in data["predictions"] if p["type"] == "base"][0]
        assert base_pred["code"] == "90832"
    
    def test_predict_with_interactive_complexity(self, client):
        """Should detect 90785 for complex sessions"""
        request_data = {
            "session_id": "test-session-003",
            "duration_minutes": 45,
            "audio_transcript": "Family member present during session. Highly agitated patient."
        }
        
        response = client.post("/api/v1/ai/cpt/predict", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # Should have add-on code
        add_on_preds = [p for p in data["predictions"] if p["type"] == "add_on"]
        assert len(add_on_preds) > 0
        assert any(p["code"] == "90785" for p in add_on_preds)
    
    def test_record_cpt_feedback(self, client):
        """Should record CPT feedback"""
        # First make a prediction
        predict_request = {
            "session_id": "test-session-004",
            "duration_minutes": 45
        }
        predict_response = client.post("/api/v1/ai/cpt/predict", json=predict_request)
        prediction_id = predict_response.json().get("prediction_id")
        
        # Then record feedback
        feedback_request = {
            "prediction_id": prediction_id,
            "final_cpt_code": "90834",
            "was_accepted": True
        }
        
        response = client.post("/api/v1/ai/cpt/feedback", json=feedback_request)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
    
    def test_get_cpt_stats(self, client):
        """Should get CPT prediction statistics"""
        response = client.get("/api/v1/ai/cpt/stats?days=30")
        
        assert response.status_code == 200
        data = response.json()
        assert "total_predictions" in data
        assert "acceptance_rate" in data


class TestRulesEngineEndpoints:
    """Test rules engine endpoints"""
    
    def test_check_compliance_telehealth(self, client):
        """Should check telehealth compliance"""
        request_data = {
            "cpt_code": "90834",
            "patient_state": "TX",
            "is_telehealth": True
        }
        
        response = client.post("/api/v1/ai/rules/check-compliance", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "alerts" in data
        assert "recommendations" in data
        assert "95" in data["required_modifiers"]
    
    def test_check_compliance_with_payer(self, client):
        """Should check payer-specific rules"""
        request_data = {
            "cpt_code": "90839",
            "patient_state": "CA",
            "payer_name": "Aetna",
            "is_telehealth": False
        }
        
        response = client.post("/api/v1/ai/rules/check-compliance", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "alerts" in data


class TestDenialPredictionEndpoints:
    """Test denial prediction endpoints"""
    
    def test_predict_denial_risk(self, client):
        """Should predict denial risk"""
        request_data = {
            "cpt_code": "90791",
            "payer_name": "UnitedHealthcare",
            "has_preauth": False,
            "diagnosis_codes": []
        }
        
        response = client.post("/api/v1/ai/denial/predict-risk", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "denial_probability" in data
        assert "risk_level" in data
        assert "risk_factors" in data


class TestUsageTrackingEndpoints:
    """Test usage tracking endpoints"""
    
    def test_get_usage_summary(self, client):
        """Should get usage summary"""
        response = client.get("/api/v1/ai/usage/summary?days=30")
        
        assert response.status_code == 200
        data = response.json()
        assert "total_api_calls" in data
        assert "services" in data
        assert isinstance(data["services"], list)
    
    def test_get_detailed_usage(self, client):
        """Should get detailed usage records"""
        response = client.get("/api/v1/ai/usage/detailed?days=7&limit=100")
        
        assert response.status_code == 200
        data = response.json()
        assert "records" in data
        assert isinstance(data["records"], list)
    
    def test_filter_detailed_usage_by_service(self, client):
        """Should filter usage by service name"""
        response = client.get("/api/v1/ai/usage/detailed?service_name=cpt_prediction&days=7")
        
        assert response.status_code == 200
        data = response.json()
        assert "records" in data


class TestFeatureToggleEnforcement:
    """Test that feature toggles are enforced"""
    
    def test_disabled_cpt_prediction_rejected(self, client):
        """Should reject CPT prediction when disabled"""
        # Disable CPT prediction
        client.put("/api/v1/ai/config", json={"cpt_prediction_enabled": False})
        
        # Try to predict
        request_data = {
            "session_id": "test-session",
            "duration_minutes": 45
        }
        
        response = client.post("/api/v1/ai/cpt/predict", json=request_data)
        
        assert response.status_code == 403
        assert "disabled" in response.json()["detail"].lower()
    
    def test_disabled_rules_engine_rejected(self, client):
        """Should reject rules engine when disabled"""
        # Disable rules engine
        client.put("/api/v1/ai/config", json={"rules_engine_enabled": False})
        
        # Try to check compliance
        request_data = {
            "cpt_code": "90834",
            "patient_state": "TX",
            "is_telehealth": True
        }
        
        response = client.post("/api/v1/ai/rules/check-compliance", json=request_data)
        
        assert response.status_code == 403


class TestUsageTracking:
    """Test that usage is tracked for all operations"""
    
    def test_cpt_prediction_tracked(self, client):
        """Should track CPT prediction usage"""
        # Make a prediction
        request_data = {
            "session_id": "test-tracking",
            "duration_minutes": 45
        }
        client.post("/api/v1/ai/cpt/predict", json=request_data)
        
        # Check usage was tracked
        usage_response = client.get("/api/v1/ai/usage/summary?days=1")
        data = usage_response.json()
        
        # Should have at least one API call
        assert data["total_api_calls"] >= 1
    
    def test_rules_check_tracked(self, client):
        """Should track rules engine usage"""
        request_data = {
            "cpt_code": "90834",
            "patient_state": "TX",
            "is_telehealth": True
        }
        client.post("/api/v1/ai/rules/check-compliance", json=request_data)
        
        # Check usage
        usage_response = client.get("/api/v1/ai/usage/summary?days=1")
        data = usage_response.json()
        
        # Should have calls tracked
        assert data["total_api_calls"] >= 1


class TestErrorHandling:
    """Test API error handling"""
    
    def test_invalid_cpt_request(self, client):
        """Should handle invalid requests gracefully"""
        invalid_request = {
            "session_id": "test",
            # Missing required duration_minutes
        }
        
        response = client.post("/api/v1/ai/cpt/predict", json=invalid_request)
        
        # Should return 422 for validation error
        assert response.status_code == 422
    
    def test_invalid_compliance_request(self, client):
        """Should handle invalid compliance requests"""
        invalid_request = {
            "cpt_code": "90834",
            # Missing required patient_state
        }
        
        response = client.post("/api/v1/ai/rules/check-compliance", json=invalid_request)
        
        assert response.status_code == 422
