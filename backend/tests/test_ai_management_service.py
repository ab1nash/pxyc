"""
Tests for AI Management Service
Test usage tracking and configuration management
"""
import pytest
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.services.ai_management_service import AIManagementService
from app.models.ai_management import (
    AIServiceConfig,
    AIUsageTracking,
    CPTPredictionResult,
    DenialPrediction
)


@pytest.fixture
def db_session():
    """Create in-memory database for testing"""
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


@pytest.fixture
def ai_mgmt_service(db_session):
    """AI Management service fixture"""
    return AIManagementService(db_session)


class TestConfigurationManagement:
    """Test AI feature configuration management"""
    
    def test_get_config_creates_default(self, ai_mgmt_service):
        """Should create default config if none exists"""
        config = ai_mgmt_service.get_ai_config("test-clinic")
        
        assert config is not None
        assert config.clinic_id == "test-clinic"
        assert config.speech_to_text_enabled == True
        assert config.cpt_prediction_enabled == True
        assert config.rules_engine_enabled == True
    
    def test_get_existing_config(self, ai_mgmt_service):
        """Should retrieve existing config"""
        # Create config
        config1 = ai_mgmt_service.get_ai_config("test-clinic")
        
        # Retrieve same config
        config2 = ai_mgmt_service.get_ai_config("test-clinic")
        
        assert config1.id == config2.id
    
    def test_update_config(self, ai_mgmt_service):
        """Should update configuration"""
        config = ai_mgmt_service.get_ai_config("test-clinic")
        
        updates = {
            'speech_to_text_enabled': False,
            'cpt_prediction_enabled': False
        }
        
        updated = ai_mgmt_service.update_ai_config(
            "test-clinic",
            updates,
            "test-admin"
        )
        
        assert updated.speech_to_text_enabled == False
        assert updated.cpt_prediction_enabled == False
        assert updated.rules_engine_enabled == True  # Unchanged
        assert updated.updated_by == "test-admin"
    
    def test_is_feature_enabled(self, ai_mgmt_service):
        """Should check if feature is enabled"""
        # Default config has all features enabled
        assert ai_mgmt_service.is_feature_enabled("test-clinic", "speech_to_text") == True
        assert ai_mgmt_service.is_feature_enabled("test-clinic", "cpt_prediction") == True
        
        # Disable a feature
        ai_mgmt_service.update_ai_config(
            "test-clinic",
            {'speech_to_text_enabled': False},
            "test-admin"
        )
        
        assert ai_mgmt_service.is_feature_enabled("test-clinic", "speech_to_text") == False
    
    def test_config_to_dict(self, ai_mgmt_service):
        """Should convert config to dictionary"""
        config = ai_mgmt_service.get_ai_config("test-clinic")
        config_dict = config.to_dict()
        
        assert isinstance(config_dict, dict)
        assert config_dict['clinic_id'] == "test-clinic"
        assert 'speech_to_text_enabled' in config_dict
        assert 'updated_at' in config_dict


class TestUsageTracking:
    """Test AI service usage tracking"""
    
    def test_track_basic_usage(self, ai_mgmt_service):
        """Should track basic usage record"""
        usage = ai_mgmt_service.track_usage(
            clinic_id="test-clinic",
            service_name="speech_to_text",
            operation="transcribe",
            user_id="test-user",
            audio_duration_seconds=120.5,
            success=True
        )
        
        assert usage.id is not None
        assert usage.service_name == "speech_to_text"
        assert usage.audio_duration_seconds == 120.5
        assert usage.success == True
    
    def test_track_usage_with_tokens(self, ai_mgmt_service):
        """Should track token usage"""
        usage = ai_mgmt_service.track_usage(
            clinic_id="test-clinic",
            service_name="cpt_prediction",
            operation="predict",
            user_id="test-user",
            input_tokens=1000,
            output_tokens=50,
            processing_time_ms=150,
            success=True
        )
        
        assert usage.input_tokens == 1000
        assert usage.output_tokens == 50
        assert usage.processing_time_ms == 150
    
    def test_track_failed_operation(self, ai_mgmt_service):
        """Should track failed operations"""
        usage = ai_mgmt_service.track_usage(
            clinic_id="test-clinic",
            service_name="rules_engine",
            operation="check_compliance",
            user_id="test-user",
            success=False,
            error_message="API timeout"
        )
        
        assert usage.success == False
        assert usage.error_message == "API timeout"
    
    def test_track_usage_with_metadata(self, ai_mgmt_service):
        """Should track usage with metadata"""
        metadata = {
            "session_id": "session-123",
            "patient_id": "patient-456"
        }
        
        usage = ai_mgmt_service.track_usage(
            clinic_id="test-clinic",
            service_name="cpt_prediction",
            operation="predict",
            user_id="test-user",
            success=True,
            metadata=metadata
        )
        
        assert usage.metadata_json == metadata
        assert usage.metadata_json['session_id'] == "session-123"


class TestUsageSummary:
    """Test usage summary generation"""
    
    def test_get_usage_summary_empty(self, ai_mgmt_service):
        """Should handle empty usage"""
        summary = ai_mgmt_service.get_usage_summary("test-clinic", days=30)
        
        assert summary['total_api_calls'] == 0
        assert summary['total_errors'] == 0
        assert summary['success_rate'] == 0
        assert len(summary['services']) == 0
    
    def test_get_usage_summary_with_data(self, ai_mgmt_service):
        """Should generate summary from usage data"""
        # Create test data
        for i in range(10):
            ai_mgmt_service.track_usage(
                clinic_id="test-clinic",
                service_name="speech_to_text",
                operation="transcribe",
                audio_duration_seconds=60.0,
                success=True
            )
        
        for i in range(5):
            ai_mgmt_service.track_usage(
                clinic_id="test-clinic",
                service_name="cpt_prediction",
                operation="predict",
                input_tokens=1000,
                output_tokens=100,
                success=True
            )
        
        # Add one failure
        ai_mgmt_service.track_usage(
            clinic_id="test-clinic",
            service_name="cpt_prediction",
            operation="predict",
            success=False
        )
        
        summary = ai_mgmt_service.get_usage_summary("test-clinic", days=30)
        
        assert summary['total_api_calls'] == 16
        assert summary['total_errors'] == 1
        assert summary['success_rate'] == pytest.approx(93.8, 0.1)
        assert len(summary['services']) == 2
    
    def test_usage_summary_aggregates_by_service(self, ai_mgmt_service):
        """Should aggregate usage by service"""
        # Create usage for multiple services
        for _ in range(3):
            ai_mgmt_service.track_usage(
                clinic_id="test-clinic",
                service_name="speech_to_text",
                operation="transcribe",
                audio_duration_seconds=120.0,
                success=True
            )
        
        for _ in range(2):
            ai_mgmt_service.track_usage(
                clinic_id="test-clinic",
                service_name="rules_engine",
                operation="check",
                success=True
            )
        
        summary = ai_mgmt_service.get_usage_summary("test-clinic", days=30)
        
        services = summary['services']
        assert len(services) == 2
        
        speech_svc = next(s for s in services if s['service_name'] == 'speech_to_text')
        assert speech_svc['total_calls'] == 3
        assert speech_svc['total_audio_minutes'] == pytest.approx(6.0, 0.1)
    
    def test_usage_summary_respects_time_window(self, ai_mgmt_service, db_session):
        """Should only include usage within time window"""
        # Create old usage (outside window)
        old_usage = AIUsageTracking(
            clinic_id="test-clinic",
            service_name="old_service",
            operation="test",
            success=True
        )
        old_usage.created_at = datetime.utcnow() - timedelta(days=60)
        db_session.add(old_usage)
        db_session.commit()
        
        # Create recent usage (within window)
        ai_mgmt_service.track_usage(
            clinic_id="test-clinic",
            service_name="new_service",
            operation="test",
            success=True
        )
        
        summary = ai_mgmt_service.get_usage_summary("test-clinic", days=30)
        
        # Should only count recent usage
        assert summary['total_api_calls'] == 1
        service_names = [s['service_name'] for s in summary['services']]
        assert 'new_service' in service_names
        assert 'old_service' not in service_names


class TestDetailedUsage:
    """Test detailed usage record retrieval"""
    
    def test_get_detailed_usage(self, ai_mgmt_service):
        """Should retrieve detailed usage records"""
        # Create test data
        for i in range(5):
            ai_mgmt_service.track_usage(
                clinic_id="test-clinic",
                service_name="cpt_prediction",
                operation="predict",
                success=True
            )
        
        records = ai_mgmt_service.get_detailed_usage("test-clinic", days=7, limit=100)
        
        assert len(records) == 5
        assert all(isinstance(r, dict) for r in records)
    
    def test_filter_by_service_name(self, ai_mgmt_service):
        """Should filter by service name"""
        ai_mgmt_service.track_usage(
            clinic_id="test-clinic",
            service_name="speech_to_text",
            operation="transcribe",
            success=True
        )
        ai_mgmt_service.track_usage(
            clinic_id="test-clinic",
            service_name="cpt_prediction",
            operation="predict",
            success=True
        )
        
        records = ai_mgmt_service.get_detailed_usage(
            "test-clinic",
            service_name="speech_to_text",
            days=7
        )
        
        assert len(records) == 1
        assert records[0]['service_name'] == "speech_to_text"
    
    def test_limit_results(self, ai_mgmt_service):
        """Should respect limit parameter"""
        for i in range(20):
            ai_mgmt_service.track_usage(
                clinic_id="test-clinic",
                service_name="test_service",
                operation="test",
                success=True
            )
        
        records = ai_mgmt_service.get_detailed_usage("test-clinic", limit=10)
        
        assert len(records) == 10


class TestCPTPredictionTracking:
    """Test CPT prediction result tracking"""
    
    def test_save_cpt_prediction(self, ai_mgmt_service):
        """Should save CPT prediction result"""
        prediction = ai_mgmt_service.save_cpt_prediction(
            clinic_id="test-clinic",
            session_id="session-123",
            user_id="user-456",
            duration_minutes=45,
            predicted_cpt_codes=[
                {"code": "90834", "confidence": 0.92}
            ],
            prediction_confidence=0.92
        )
        
        assert prediction.id is not None
        assert prediction.session_id == "session-123"
        assert prediction.duration_minutes == 45
        assert len(prediction.predicted_cpt_codes) == 1
    
    def test_record_cpt_selection(self, ai_mgmt_service):
        """Should record user's CPT code selection"""
        # First save a prediction
        prediction = ai_mgmt_service.save_cpt_prediction(
            clinic_id="test-clinic",
            session_id="session-123",
            user_id="user-456",
            duration_minutes=45,
            predicted_cpt_codes=[{"code": "90834"}]
        )
        
        # Then record selection
        updated = ai_mgmt_service.record_cpt_selection(
            prediction_id=prediction.id,
            final_cpt_code="90834",
            was_accepted=True
        )
        
        assert updated.final_cpt_code == "90834"
        assert updated.was_prediction_accepted == True
        assert updated.finalized_at is not None
    
    def test_record_override(self, ai_mgmt_service):
        """Should record when prediction is overridden"""
        prediction = ai_mgmt_service.save_cpt_prediction(
            clinic_id="test-clinic",
            session_id="session-123",
            user_id="user-456",
            duration_minutes=45,
            predicted_cpt_codes=[{"code": "90834"}]
        )
        
        updated = ai_mgmt_service.record_cpt_selection(
            prediction_id=prediction.id,
            final_cpt_code="90837",
            was_accepted=False,
            override_reason="Session duration was actually 60 minutes"
        )
        
        assert updated.was_prediction_accepted == False
        assert updated.override_reason is not None
    
    def test_get_cpt_prediction_stats_empty(self, ai_mgmt_service):
        """Should handle empty prediction stats"""
        stats = ai_mgmt_service.get_cpt_prediction_stats("test-clinic", days=30)
        
        assert stats['total_predictions'] == 0
        assert stats['acceptance_rate'] == 0
    
    def test_get_cpt_prediction_stats(self, ai_mgmt_service):
        """Should calculate CPT prediction statistics"""
        # Create predictions with selections
        for i in range(10):
            pred = ai_mgmt_service.save_cpt_prediction(
                clinic_id="test-clinic",
                session_id=f"session-{i}",
                user_id="user-1",
                duration_minutes=45,
                predicted_cpt_codes=[{"code": "90834"}]
            )
            
            # Accept 8 out of 10
            ai_mgmt_service.record_cpt_selection(
                prediction_id=pred.id,
                final_cpt_code="90834",
                was_accepted=(i < 8)
            )
        
        stats = ai_mgmt_service.get_cpt_prediction_stats("test-clinic", days=30)
        
        assert stats['total_predictions'] == 10
        assert stats['accepted_predictions'] == 8
        assert stats['acceptance_rate'] == 80.0


class TestDenialPredictionTracking:
    """Test denial prediction tracking (minimal)"""
    
    def test_save_denial_prediction(self, ai_mgmt_service):
        """Should save denial prediction"""
        prediction = ai_mgmt_service.save_denial_prediction(
            clinic_id="test-clinic",
            session_id="session-123",
            denial_probability=0.65,
            risk_level="MODERATE",
            top_risk_factors=[
                {"factor": "Missing pre-auth", "impact": "high"}
            ],
            recommended_actions=["Verify pre-authorization"]
        )
        
        assert prediction.id is not None
        assert prediction.denial_probability == 0.65
        assert prediction.risk_level == "MODERATE"
        assert len(prediction.top_risk_factors) == 1
        assert len(prediction.recommended_actions) == 1
    
    def test_denial_prediction_to_dict(self, ai_mgmt_service):
        """Should convert denial prediction to dict"""
        prediction = ai_mgmt_service.save_denial_prediction(
            clinic_id="test-clinic",
            session_id="session-123",
            denial_probability=0.3,
            risk_level="LOW",
            top_risk_factors=[]
        )
        
        prediction_dict = prediction.to_dict()
        
        assert isinstance(prediction_dict, dict)
        assert prediction_dict['risk_level'] == "LOW"
        assert 'predicted_at' in prediction_dict

