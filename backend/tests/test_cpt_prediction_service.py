"""
Tests for CPT Prediction Service
Test-Driven Development for AI Phase 3
"""
import pytest
from datetime import datetime
from app.services.ai.cpt_prediction_service import CPTPredictionService
from app.models.questionnaire import CompositeClinicalNote


@pytest.fixture
def cpt_service():
    """CPT prediction service fixture"""
    return CPTPredictionService()


@pytest.fixture
def sample_clinical_note_30min():
    """Sample 30-minute therapy session"""
    return CompositeClinicalNote(
        session_id="test-session-001",
        session_start=datetime(2025, 10, 31, 10, 0),
        session_end=datetime(2025, 10, 31, 10, 30),
        duration_minutes=30,
        audio_transcript="Patient reports feelings of anxiety. Discussed coping strategies.",
        interventions_used=["cognitive behavioral therapy", "mindfulness"],
        subjective_report="Patient reports moderate anxiety this week",
        created_by="test-provider-001",
        clinic_id="test-clinic",
        patient_id="test-patient-001"
    )


@pytest.fixture
def sample_clinical_note_60min():
    """Sample 60-minute therapy session"""
    return CompositeClinicalNote(
        session_id="test-session-002",
        session_start=datetime(2025, 10, 31, 10, 0),
        session_end=datetime(2025, 10, 31, 11, 0),
        duration_minutes=60,
        audio_transcript="Patient highly agitated. Family member present. Crisis intervention provided.",
        interventions_used=["crisis intervention", "safety planning"],
        subjective_report="Patient in acute distress with suicidal ideation",
        created_by="test-provider-001",
        clinic_id="test-clinic",
        patient_id="test-patient-001"
    )


class TestCPTPredictionBasic:
    """Test basic CPT prediction functionality"""
    
    def test_service_initialization(self, cpt_service):
        """Test service initializes correctly"""
        assert cpt_service is not None
        assert hasattr(cpt_service, 'CPT_CODES')
        assert '90832' in cpt_service.CPT_CODES
        assert '90834' in cpt_service.CPT_CODES
        assert '90837' in cpt_service.CPT_CODES
    
    def test_cpt_codes_definitions(self, cpt_service):
        """Test CPT code definitions are complete"""
        assert cpt_service.CPT_CODES['90832']['duration_range'] == (16, 37)
        assert cpt_service.CPT_CODES['90834']['duration_range'] == (38, 52)
        assert cpt_service.CPT_CODES['90837']['duration_range'] == (53, 999)
        assert cpt_service.CPT_CODES['90832']['base_code'] == True


class TestDurationBasedPrediction:
    """Test duration-based CPT code prediction"""
    
    def test_predict_90832_for_30min_session(self, cpt_service, sample_clinical_note_30min):
        """Should predict 90832 for 30-minute session"""
        result = cpt_service.predict_cpt_codes(
            clinical_note=sample_clinical_note_30min,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        assert result['success'] == True
        assert len(result['predictions']) >= 1
        
        base_prediction = [p for p in result['predictions'] if p['type'] == 'base'][0]
        assert base_prediction['code'] == '90832'
        assert base_prediction['confidence'] >= 0.7
        assert '30 minutes' in base_prediction['justification'].lower()
    
    def test_predict_90834_for_45min_session(self, cpt_service):
        """Should predict 90834 for 45-minute session"""
        note = CompositeClinicalNote(
            session_id="test-45min",
            session_start=datetime(2025, 10, 31, 10, 0),
            session_end=datetime(2025, 10, 31, 10, 45),
            duration_minutes=45,
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = cpt_service.predict_cpt_codes(note, "test-user", "test-clinic")
        
        assert result['success'] == True
        base_prediction = [p for p in result['predictions'] if p['type'] == 'base'][0]
        assert base_prediction['code'] == '90834'
    
    def test_predict_90837_for_60min_session(self, cpt_service):
        """Should predict 90837 for 60-minute session"""
        note = CompositeClinicalNote(
            session_id="test-60min",
            session_start=datetime(2025, 10, 31, 10, 0),
            session_end=datetime(2025, 10, 31, 11, 0),
            duration_minutes=60,
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = cpt_service.predict_cpt_codes(note, "test-user", "test-clinic")
        
        assert result['success'] == True
        base_prediction = [p for p in result['predictions'] if p['type'] == 'base'][0]
        assert base_prediction['code'] == '90837'


class TestInteractiveComplexity:
    """Test detection of interactive complexity (90785)"""
    
    def test_detect_90785_with_family_present(self, cpt_service):
        """Should detect 90785 when family member is present"""
        note = CompositeClinicalNote(
            session_id="test-family",
            session_start=datetime(2025, 10, 31, 10, 0),
            session_end=datetime(2025, 10, 31, 10, 45),
            duration_minutes=45,
            audio_transcript="Family present during session. Discussed treatment goals with mother.",
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = cpt_service.predict_cpt_codes(note, "test-user", "test-clinic")
        
        assert result['success'] == True
        add_on_predictions = [p for p in result['predictions'] if p['type'] == 'add_on']
        assert len(add_on_predictions) > 0
        
        complexity_pred = next((p for p in add_on_predictions if p['code'] == '90785'), None)
        assert complexity_pred is not None
        assert 'family present' in complexity_pred['justification'].lower()
    
    def test_detect_90785_with_high_agitation(self, cpt_service, sample_clinical_note_60min):
        """Should detect 90785 for highly agitated patient"""
        result = cpt_service.predict_cpt_codes(
            sample_clinical_note_60min,
            "test-user",
            "test-clinic"
        )
        
        add_on_predictions = [p for p in result['predictions'] if p['type'] == 'add_on']
        complexity_pred = next((p for p in add_on_predictions if p['code'] == '90785'), None)
        assert complexity_pred is not None
    
    def test_no_90785_for_simple_session(self, cpt_service, sample_clinical_note_30min):
        """Should NOT detect 90785 for simple session without complexity"""
        # Remove complexity keywords from transcript
        sample_clinical_note_30min.audio_transcript = "Patient reports feeling better. Reviewed coping skills."
        
        result = cpt_service.predict_cpt_codes(
            sample_clinical_note_30min,
            "test-user",
            "test-clinic"
        )
        
        add_on_predictions = [p for p in result['predictions'] if p['type'] == 'add_on']
        complexity_pred = next((p for p in add_on_predictions if p['code'] == '90785'), None)
        assert complexity_pred is None


class TestCrisisIntervention:
    """Test detection of crisis intervention codes"""
    
    def test_detect_90839_for_crisis(self, cpt_service):
        """Should suggest 90839 for crisis intervention"""
        from app.models.questionnaire import RiskAssessment, RiskLevel, SuicidalIdeationStatus
        
        note = CompositeClinicalNote(
            session_id="test-crisis",
            session_start=datetime(2025, 10, 31, 10, 0),
            session_end=datetime(2025, 10, 31, 11, 15),
            duration_minutes=75,
            audio_transcript="Crisis intervention. Patient endorsing active suicidal ideation with plan.",
            risk_assessment=RiskAssessment(
                suicidal_ideation_status=SuicidalIdeationStatus.ACTIVE_SI,
                si_overall_risk=RiskLevel.HIGH
            ),
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = cpt_service.predict_cpt_codes(note, "test-user", "test-clinic")
        
        base_prediction = [p for p in result['predictions'] if p['type'] == 'base'][0]
        # Should suggest crisis code for high-risk + crisis keywords
        assert base_prediction['code'] in ['90839', '90837']


class TestFeatureExtraction:
    """Test feature extraction from clinical notes"""
    
    def test_extract_basic_features(self, cpt_service, sample_clinical_note_30min):
        """Test extraction of basic features"""
        features = cpt_service._extract_features(sample_clinical_note_30min)
        
        assert features['duration_minutes'] == 30
        assert features['has_transcript'] == True
        assert features['interventions_count'] == 2
        assert 'cognitive behavioral therapy' in features['interventions']
    
    def test_extract_text_corpus(self, cpt_service, sample_clinical_note_30min):
        """Test text corpus extraction"""
        features = cpt_service._extract_features(sample_clinical_note_30min)
        
        assert 'text_corpus' in features
        assert 'anxiety' in features['text_corpus'].lower()
        assert 'coping' in features['text_corpus'].lower()
    
    def test_extract_risk_indicators(self, cpt_service):
        """Test risk indicator extraction"""
        from app.models.questionnaire import RiskAssessment, RiskLevel, SuicidalIdeationStatus
        
        note = CompositeClinicalNote(
            session_id="test-risk",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=45,
            risk_assessment=RiskAssessment(
                suicidal_ideation_status=SuicidalIdeationStatus.PASSIVE_SI,
                si_overall_risk=RiskLevel.MODERATE
            ),
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        features = cpt_service._extract_features(note)
        
        assert features['has_si_hi'] == True
        assert features['high_risk'] == False  # Moderate, not High


class TestFeedbackRecording:
    """Test feedback loop functionality"""
    
    def test_record_accepted_prediction(self, cpt_service):
        """Test recording when prediction is accepted"""
        result = cpt_service.record_prediction_feedback(
            session_id="test-session",
            predicted_codes=["90834"],
            final_code="90834",
            was_accepted=True
        )
        
        assert result['success'] == True
        assert 'feedback recorded' in result['message'].lower()
    
    def test_record_overridden_prediction(self, cpt_service):
        """Test recording when prediction is overridden"""
        result = cpt_service.record_prediction_feedback(
            session_id="test-session",
            predicted_codes=["90834"],
            final_code="90837",
            was_accepted=False,
            override_reason="Session was longer than typical"
        )
        
        assert result['success'] == True


class TestConfidenceScoring:
    """Test confidence score calculations"""
    
    def test_high_confidence_for_optimal_duration(self, cpt_service):
        """Should have high confidence when duration is in middle of range"""
        # 90834 range is 38-52 minutes, midpoint ~45
        note = CompositeClinicalNote(
            session_id="test-optimal",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=45,
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = cpt_service.predict_cpt_codes(note, "test-user", "test-clinic")
        base_prediction = [p for p in result['predictions'] if p['type'] == 'base'][0]
        
        assert base_prediction['confidence'] >= 0.85
    
    def test_lower_confidence_for_edge_duration(self, cpt_service):
        """Should have lower confidence when duration is at edge of range"""
        # 38 minutes is at lower edge of 90834 range
        note = CompositeClinicalNote(
            session_id="test-edge",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=38,
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = cpt_service.predict_cpt_codes(note, "test-user", "test-clinic")
        base_prediction = [p for p in result['predictions'] if p['type'] == 'base'][0]
        
        # Should still be reasonably confident but less than optimal
        assert 0.7 <= base_prediction['confidence'] < 0.95


class TestErrorHandling:
    """Test error handling and edge cases"""
    
    def test_handles_missing_transcript(self, cpt_service):
        """Should handle notes without transcript"""
        note = CompositeClinicalNote(
            session_id="test-no-transcript",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=45,
            audio_transcript=None,
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = cpt_service.predict_cpt_codes(note, "test-user", "test-clinic")
        
        # Should still work based on duration
        assert result['success'] == True
        assert len(result['predictions']) >= 1
    
    def test_handles_very_short_session(self, cpt_service):
        """Should handle very short sessions gracefully"""
        note = CompositeClinicalNote(
            session_id="test-short",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=10,
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = cpt_service.predict_cpt_codes(note, "test-user", "test-clinic")
        
        # Should still provide a prediction (likely fallback)
        assert result['success'] == True
        assert len(result['predictions']) >= 1

