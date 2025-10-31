"""
Tests for Clinical Note Composer Service
"""
import pytest
from datetime import datetime, timedelta
from app.services.clinical_note_composer import ClinicalNoteComposer
from app.models.questionnaire import (
    MentalStatusExamination,
    MSEAppearance,
    MSEBehavior,
    MSESpeech,
    MSEMoodAffect,
    MSEThought,
    MSEPerception,
    MSECognition,
    MSEInsightJudgment,
    RiskAssessment,
    StandardizedAssessmentResult,
    GroomingHygiene,
    Dress,
    Attitude,
    EyeContact,
    MotorActivity,
    SpeechRate,
    SpeechVolume,
    SpeechArticulation,
    SpeechQuantity,
    Mood,
    AffectRange,
    AffectCongruency,
    AffectStability,
    ThoughtProcess,
    Alertness,
    AttentionLevel,
    InsightLevel,
    JudgmentLevel,
    RiskLevel,
    SuicidalIdeationStatus
)


@pytest.fixture
def composer():
    """Create ClinicalNoteComposer instance"""
    return ClinicalNoteComposer()


@pytest.fixture
def sample_mse():
    """Create sample Mental Status Examination"""
    return MentalStatusExamination(
        appearance=MSEAppearance(
            grooming_hygiene=GroomingHygiene.WELL_GROOMED,
            dress=Dress.APPROPRIATE,
            apparent_age="Appears stated age"
        ),
        behavior=MSEBehavior(
            attitude=Attitude.COOPERATIVE,
            eye_contact=EyeContact.GOOD,
            motor_activity=MotorActivity.NORMAL
        ),
        speech=MSESpeech(
            rate=SpeechRate.NORMAL,
            volume=SpeechVolume.NORMAL,
            rhythm_articulation=SpeechArticulation.NORMAL,
            content_quantity=SpeechQuantity.NORMAL
        ),
        mood_affect=MSEMoodAffect(
            stated_mood=Mood.ANXIOUS,
            mood_quote="I feel nervous all the time",
            affect_range=AffectRange.CONSTRICTED,
            affect_congruency=AffectCongruency.CONGRUENT,
            affect_stability=AffectStability.STABLE,
            affect_appropriateness="Appropriate"
        ),
        thought=MSEThought(
            thought_process=ThoughtProcess.LOGICAL,
            thought_content_general=["Anxious content"],
            delusions=["No delusions"]
        ),
        perception=MSEPerception(
            hallucinations=["No hallucinations"],
            illusions=["No illusions"]
        ),
        cognition=MSECognition(
            alertness=Alertness.ALERT,
            orientation=["Person", "Place", "Time", "Situation"],
            memory="Intact",
            attention_concentration=AttentionLevel.NORMAL,
            fund_of_knowledge="Age appropriate",
            abstraction="Intact"
        ),
        insight_judgment=MSEInsightJudgment(
            insight=InsightLevel.GOOD,
            judgment=JudgmentLevel.GOOD,
            reliability="Reliable"
        )
    )


@pytest.fixture
def sample_risk_assessment():
    """Create sample Risk Assessment"""
    return RiskAssessment(
        suicidal_ideation_status=SuicidalIdeationStatus.CONVINCINGLY_DENIES,
        si_overall_risk=RiskLevel.LOW,
        si_protective_factors=["Strong family support", "Engaged in treatment"]
    )


class TestClinicalNoteComposer:
    """Test Clinical Note Composer"""
    
    def test_compose_basic_note(self, composer):
        """Test composing basic clinical note"""
        start = datetime(2025, 10, 31, 14, 0, 0)
        end = datetime(2025, 10, 31, 14, 45, 0)
        
        note = composer.compose_note(
            session_id="session_001",
            session_start=start,
            session_end=end,
            created_by="provider_123",
            clinic_id="clinic_abc",
            patient_id="patient_456"
        )
        
        assert note.session_id == "session_001"
        assert note.duration_minutes == 45
        assert note.clinic_id == "clinic_abc"
        assert note.patient_id == "patient_456"
    
    def test_compose_note_with_transcript(self, composer):
        """Test composing note with audio transcript"""
        start = datetime.utcnow()
        end = start + timedelta(minutes=55)
        
        transcript = "Patient reports increased anxiety over the past week. Difficulty sleeping and concentrating at work."
        
        note = composer.compose_note(
            session_id="session_002",
            session_start=start,
            session_end=end,
            audio_transcript=transcript,
            created_by="provider_123",
            clinic_id="clinic_abc",
            patient_id="patient_456"
        )
        
        assert note.audio_transcript == transcript
        assert note.duration_minutes == 55
    
    def test_compose_note_with_mse(self, composer, sample_mse):
        """Test composing note with Mental Status Exam"""
        start = datetime.utcnow()
        end = start + timedelta(minutes=45)
        
        note = composer.compose_note(
            session_id="session_003",
            session_start=start,
            session_end=end,
            mental_status_exam=sample_mse,
            created_by="provider_123",
            clinic_id="clinic_abc",
            patient_id="patient_456"
        )
        
        assert note.mental_status_exam is not None
        assert note.mental_status_exam.mood_affect.stated_mood == Mood.ANXIOUS
    
    def test_compose_note_with_all_components(
        self, composer, sample_mse, sample_risk_assessment
    ):
        """Test composing complete note with all components"""
        start = datetime.utcnow()
        end = start + timedelta(minutes=60)
        
        assessments = [
            StandardizedAssessmentResult(
                assessment_name="PHQ-9",
                score=15,
                interpretation="Moderately Severe Depression"
            ),
            StandardizedAssessmentResult(
                assessment_name="GAD-7",
                score=12,
                interpretation="Moderate Anxiety"
            )
        ]
        
        note = composer.compose_note(
            session_id="session_004",
            session_start=start,
            session_end=end,
            audio_transcript="Patient discussed work-related stress and anxiety symptoms...",
            mental_status_exam=sample_mse,
            risk_assessment=sample_risk_assessment,
            standardized_assessments=assessments,
            subjective_report="Patient reports feeling overwhelmed",
            interventions_used=["CBT", "Cognitive restructuring", "Relaxation techniques"],
            content_of_therapy="Explored automatic thoughts about work performance",
            progress_toward_goals="Fair progress toward anxiety reduction",
            clinical_summary="Patient showing gradual improvement in anxiety management",
            created_by="provider_123",
            clinic_id="clinic_abc",
            patient_id="patient_456"
        )
        
        assert note.duration_minutes == 60
        assert note.audio_transcript is not None
        assert note.mental_status_exam is not None
        assert note.risk_assessment is not None
        assert len(note.standardized_assessments) == 2
        assert len(note.interventions_used) == 3
        
        # Test to_dict conversion
        note_dict = note.to_dict()
        assert note_dict["session_id"] == "session_004"
        assert note_dict["duration_minutes"] == 60


class TestFeatureExtraction:
    """Test AI feature extraction from composite notes"""
    
    def test_extract_basic_features(self, composer):
        """Test extracting basic features"""
        start = datetime(2025, 10, 31, 14, 0, 0)
        end = datetime(2025, 10, 31, 15, 0, 0)
        
        note = composer.compose_note(
            session_id="session_101",
            session_start=start,
            session_end=end,
            created_by="provider_123",
            clinic_id="clinic_abc",
            patient_id="patient_456"
        )
        
        features = composer.extract_features_for_ai(note)
        
        assert features["session_duration_minutes"] == 60
        assert features["session_date_year"] == 2025
        assert features["session_date_month"] == 10
    
    def test_extract_features_with_assessments(
        self, composer, sample_mse, sample_risk_assessment
    ):
        """Test feature extraction with standardized assessments"""
        start = datetime.utcnow()
        end = start + timedelta(minutes=45)
        
        assessments = [
            StandardizedAssessmentResult(
                assessment_name="PHQ-9",
                score=18,
                interpretation="Severe Depression"
            ),
            StandardizedAssessmentResult(
                assessment_name="GAD-7",
                score=15,
                interpretation="Severe Anxiety"
            )
        ]
        
        note = composer.compose_note(
            session_id="session_102",
            session_start=start,
            session_end=end,
            standardized_assessments=assessments,
            mental_status_exam=sample_mse,
            risk_assessment=sample_risk_assessment,
            created_by="provider_123",
            clinic_id="clinic_abc",
            patient_id="patient_456"
        )
        
        features = composer.extract_features_for_ai(note)
        
        assert features["phq9_score"] == 18
        assert features["gad7_score"] == 15
        assert features["has_suicidal_ideation"] is False
        assert features["si_risk_level"] == "low"
    
    def test_extract_features_with_interventions(self, composer):
        """Test feature extraction identifies intervention types"""
        start = datetime.utcnow()
        end = start + timedelta(minutes=45)
        
        note = composer.compose_note(
            session_id="session_103",
            session_start=start,
            session_end=end,
            interventions_used=[
                "Cognitive restructuring",
                "Behavioral activation",
                "Psychoeducation on CBT model"
            ],
            created_by="provider_123",
            clinic_id="clinic_abc",
            patient_id="patient_456"
        )
        
        features = composer.extract_features_for_ai(note)
        
        assert features["interventions_count"] == 3
        assert features["uses_cbt"] is True
        assert features["uses_dbt"] is False
    
    def test_extract_features_high_risk(self, composer):
        """Test feature extraction with high-risk patient"""
        start = datetime.utcnow()
        end = start + timedelta(minutes=60)
        
        high_risk = RiskAssessment(
            suicidal_ideation_status=SuicidalIdeationStatus.ACTIVE_SI,
            si_plan_present=True,
            si_plan_details="Reports plan",
            si_overall_risk=RiskLevel.HIGH,
            si_risk_factors=["Hopelessness", "Access to means"]
        )
        
        note = composer.compose_note(
            session_id="session_104",
            session_start=start,
            session_end=end,
            risk_assessment=high_risk,
            interventions_used=["Crisis intervention", "Safety planning"],
            created_by="provider_123",
            clinic_id="clinic_abc",
            patient_id="patient_456"
        )
        
        features = composer.extract_features_for_ai(note)
        
        assert features["has_suicidal_ideation"] is True
        assert features["si_risk_level"] == "high"
        assert features["has_crisis_intervention"] is True


class TestNoteValidation:
    """Test clinical note validation"""
    
    def test_validate_complete_note(self, composer, sample_mse, sample_risk_assessment):
        """Test validation of complete note"""
        start = datetime.utcnow()
        end = start + timedelta(minutes=45)
        
        note = composer.compose_note(
            session_id="session_201",
            session_start=start,
            session_end=end,
            mental_status_exam=sample_mse,
            risk_assessment=sample_risk_assessment,
            subjective_report="Patient reports anxiety",
            interventions_used=["CBT"],
            progress_toward_goals="Fair progress",
            created_by="provider_123",
            clinic_id="clinic_abc",
            patient_id="patient_456"
        )
        
        validation = composer.validate_note_completeness(note)
        
        assert validation["valid"] is True
        assert len(validation["issues"]) == 0
        assert validation["completeness_score"] > 0.5
    
    def test_validate_incomplete_note(self, composer):
        """Test validation catches missing required fields"""
        start = datetime.utcnow()
        end = start + timedelta(minutes=45)
        
        note = composer.compose_note(
            session_id="session_202",
            session_start=start,
            session_end=end,
            created_by="provider_123",
            clinic_id="clinic_abc",
            patient_id="patient_456"
            # Missing risk_assessment (required)
        )
        
        validation = composer.validate_note_completeness(note)
        
        assert validation["valid"] is False
        assert len(validation["issues"]) > 0
        assert any("risk assessment" in issue.lower() for issue in validation["issues"])
    
    def test_validate_note_with_warnings(self, composer, sample_risk_assessment):
        """Test validation generates warnings for recommended fields"""
        start = datetime.utcnow()
        end = start + timedelta(minutes=45)
        
        note = composer.compose_note(
            session_id="session_203",
            session_start=start,
            session_end=end,
            risk_assessment=sample_risk_assessment,
            # Missing interventions_used and progress (not critical but recommended)
            created_by="provider_123",
            clinic_id="clinic_abc",
            patient_id="patient_456"
        )
        
        validation = composer.validate_note_completeness(note)
        
        assert validation["valid"] is True  # No critical issues
        assert len(validation["warnings"]) > 0
        assert any("interventions" in w.lower() for w in validation["warnings"])
    
    def test_validate_short_session(self, composer, sample_risk_assessment):
        """Test validation catches sessions below minimum billable time"""
        start = datetime.utcnow()
        end = start + timedelta(minutes=10)  # Too short
        
        note = composer.compose_note(
            session_id="session_204",
            session_start=start,
            session_end=end,
            risk_assessment=sample_risk_assessment,
            created_by="provider_123",
            clinic_id="clinic_abc",
            patient_id="patient_456"
        )
        
        validation = composer.validate_note_completeness(note)
        
        assert validation["valid"] is False
        assert any("duration" in issue.lower() for issue in validation["issues"])
    
    def test_completeness_score_calculation(self, composer, sample_mse, sample_risk_assessment):
        """Test completeness score calculation"""
        start = datetime.utcnow()
        end = start + timedelta(minutes=60)
        
        # Minimal note
        minimal_note = composer.compose_note(
            session_id="session_301",
            session_start=start,
            session_end=end,
            risk_assessment=sample_risk_assessment,
            created_by="provider_123",
            clinic_id="clinic_abc",
            patient_id="patient_456"
        )
        
        minimal_validation = composer.validate_note_completeness(minimal_note)
        
        # Complete note
        complete_note = composer.compose_note(
            session_id="session_302",
            session_start=start,
            session_end=end,
            audio_transcript="Full transcript...",
            mental_status_exam=sample_mse,
            risk_assessment=sample_risk_assessment,
            standardized_assessments=[
                StandardizedAssessmentResult(assessment_name="PHQ-9", score=10)
            ],
            subjective_report="Patient report",
            interventions_used=["CBT"],
            content_of_therapy="Content",
            progress_toward_goals="Progress",
            clinical_summary="Summary",
            created_by="provider_123",
            clinic_id="clinic_abc",
            patient_id="patient_456"
        )
        
        complete_validation = composer.validate_note_completeness(complete_note)
        
        assert complete_validation["completeness_score"] > minimal_validation["completeness_score"]
        assert complete_validation["completeness_score"] == 1.0  # All 9 components

