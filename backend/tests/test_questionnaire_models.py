"""
Tests for Clinical Questionnaire Models
Following TDD approach
"""
import pytest
from datetime import datetime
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
    CompositeClinicalNote,
    StandardizedAssessmentResult,
    # Enums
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
    MemoryStatus,
    AttentionLevel,
    InsightLevel,
    JudgmentLevel,
    RiskLevel,
    SuicidalIdeationStatus,
)


class TestMSEAppearance:
    """Test Appearance domain of MSE"""
    
    def test_create_mse_appearance(self):
        """Test creating MSE Appearance with valid data"""
        appearance = MSEAppearance(
            grooming_hygiene=GroomingHygiene.WELL_GROOMED,
            dress=Dress.APPROPRIATE,
            apparent_age="Appears stated age"
        )
        
        assert appearance.grooming_hygiene == GroomingHygiene.WELL_GROOMED
        assert appearance.dress == Dress.APPROPRIATE
        assert appearance.apparent_age == "Appears stated age"
    
    def test_mse_appearance_with_comments(self):
        """Test MSE Appearance with optional comments"""
        appearance = MSEAppearance(
            grooming_hygiene=GroomingHygiene.DISHEVELED,
            dress=Dress.INAPPROPRIATE,
            apparent_age="Appears older",
            comments="Patient appeared to have not bathed recently"
        )
        
        assert appearance.comments is not None
        assert "bathed recently" in appearance.comments


class TestMSEBehavior:
    """Test Behavior/Attitude domain of MSE"""
    
    def test_create_mse_behavior(self):
        """Test creating MSE Behavior"""
        behavior = MSEBehavior(
            attitude=Attitude.COOPERATIVE,
            eye_contact=EyeContact.GOOD,
            motor_activity=MotorActivity.NORMAL
        )
        
        assert behavior.attitude == Attitude.COOPERATIVE
        assert behavior.eye_contact == EyeContact.GOOD
    
    def test_mse_behavior_with_multiple_behaviors(self):
        """Test MSE Behavior with multiple general behaviors"""
        behavior = MSEBehavior(
            attitude=Attitude.GUARDED,
            eye_contact=EyeContact.AVOIDANT,
            motor_activity=MotorActivity.AGITATED,
            general_behaviors=["Tearful", "Distracted", "Fidgety"]
        )
        
        assert len(behavior.general_behaviors) == 3
        assert "Tearful" in behavior.general_behaviors


class TestMSESpeech:
    """Test Speech domain of MSE"""
    
    def test_create_mse_speech(self):
        """Test creating MSE Speech"""
        speech = MSESpeech(
            rate=SpeechRate.NORMAL,
            volume=SpeechVolume.NORMAL,
            rhythm_articulation=SpeechArticulation.ARTICULATE,
            content_quantity=SpeechQuantity.FLUENT
        )
        
        assert speech.rate == SpeechRate.NORMAL
        assert speech.volume == SpeechVolume.NORMAL
    
    def test_mse_speech_pressured(self):
        """Test MSE Speech for manic presentation"""
        speech = MSESpeech(
            rate=SpeechRate.PRESSURED,
            volume=SpeechVolume.LOUD,
            rhythm_articulation=SpeechArticulation.NORMAL,
            content_quantity=SpeechQuantity.LOQUACIOUS
        )
        
        assert speech.rate == SpeechRate.PRESSURED
        assert speech.content_quantity == SpeechQuantity.LOQUACIOUS


class TestMSEMoodAffect:
    """Test Mood and Affect domain of MSE"""
    
    def test_create_mse_mood_affect(self):
        """Test creating MSE Mood/Affect"""
        mood_affect = MSEMoodAffect(
            stated_mood=Mood.ANXIOUS,
            mood_quote="I feel nervous all the time",
            affect_range=AffectRange.CONSTRICTED,
            affect_congruency=AffectCongruency.CONGRUENT,
            affect_stability=AffectStability.STABLE,
            affect_appropriateness="Appropriate to content"
        )
        
        assert mood_affect.stated_mood == Mood.ANXIOUS
        assert mood_affect.mood_quote == "I feel nervous all the time"
        assert mood_affect.affect_congruency == AffectCongruency.CONGRUENT
    
    def test_mse_mood_affect_depressed(self):
        """Test MSE for depressed presentation"""
        mood_affect = MSEMoodAffect(
            stated_mood=Mood.DEPRESSED,
            mood_quote="I feel hopeless",
            affect_range=AffectRange.BLUNTED,
            affect_congruency=AffectCongruency.CONGRUENT,
            affect_stability=AffectStability.STABLE,
            affect_appropriateness="Appropriate to content"
        )
        
        assert mood_affect.stated_mood == Mood.DEPRESSED
        assert mood_affect.affect_range == AffectRange.BLUNTED


class TestMSEThought:
    """Test Thought Process and Content domain"""
    
    def test_create_mse_thought(self):
        """Test creating MSE Thought"""
        thought = MSEThought(
            thought_process=ThoughtProcess.LOGICAL,
            thought_content_general=["Appropriate"],
            delusions=["No delusions"]
        )
        
        assert thought.thought_process == ThoughtProcess.LOGICAL
        assert "No delusions" in thought.delusions
    
    def test_mse_thought_with_delusions(self):
        """Test MSE Thought with psychotic symptoms"""
        thought = MSEThought(
            thought_process=ThoughtProcess.LOOSE_ASSOCIATIONS,
            thought_content_general=["Appropriate"],
            delusions=["Persecutory", "Grandiose", "Thought broadcasting"]
        )
        
        assert thought.thought_process == ThoughtProcess.LOOSE_ASSOCIATIONS
        assert len(thought.delusions) == 3
        assert "Persecutory" in thought.delusions


class TestMSEPerception:
    """Test Perception domain"""
    
    def test_create_mse_perception(self):
        """Test creating MSE Perception"""
        perception = MSEPerception(
            hallucinations=["No hallucinations"],
            illusions=["No illusions"]
        )
        
        assert "No hallucinations" in perception.hallucinations
    
    def test_mse_perception_with_hallucinations(self):
        """Test MSE Perception with auditory hallucinations"""
        perception = MSEPerception(
            hallucinations=["Auditory", "Visual"],
            hallucination_description="Reports hearing voices telling him he is worthless",
            illusions=["No illusions"]
        )
        
        assert "Auditory" in perception.hallucinations
        assert perception.hallucination_description is not None
        assert "voices" in perception.hallucination_description.lower()


class TestMSECognition:
    """Test Cognition domain"""
    
    def test_create_mse_cognition(self):
        """Test creating MSE Cognition"""
        cognition = MSECognition(
            alertness=Alertness.ALERT,
            orientation=["Person", "Place", "Time", "Situation"],
            memory="No impairment",
            attention_concentration=AttentionLevel.NORMAL,
            fund_of_knowledge="Age appropriate",
            abstraction="Intact"
        )
        
        assert cognition.alertness == Alertness.ALERT
        assert len(cognition.orientation) == 4  # Oriented x4
    
    def test_mse_cognition_with_impairment(self):
        """Test MSE Cognition with memory impairment"""
        cognition = MSECognition(
            alertness=Alertness.ALERT,
            orientation=["Person", "Place"],  # Disoriented to time
            memory="Short-term impairment",
            memory_test_result="Recalled 1/3 objects after 5 minutes",
            attention_concentration=AttentionLevel.DISTRACTED,
            fund_of_knowledge="Below average",
            abstraction="Concrete"
        )
        
        assert len(cognition.orientation) == 2  # Oriented x2 only
        assert cognition.memory_test_result is not None


class TestCompleteMSE:
    """Test Complete Mental Status Examination"""
    
    def test_create_complete_mse(self):
        """Test creating a complete MSE"""
        mse = MentalStatusExamination(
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
                rhythm_articulation=SpeechArticulation.ARTICULATE,
                content_quantity=SpeechQuantity.FLUENT
            ),
            mood_affect=MSEMoodAffect(
                stated_mood=Mood.ANXIOUS,
                mood_quote="I feel nervous",
                affect_range=AffectRange.FULL_RANGE,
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
                memory="No impairment",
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
        
        assert mse.appearance.grooming_hygiene == GroomingHygiene.WELL_GROOMED
        assert mse.behavior.attitude == Attitude.COOPERATIVE
        assert isinstance(mse.completed_at, datetime)
    
    def test_mse_generate_narrative(self):
        """Test MSE narrative generation"""
        mse = MentalStatusExamination(
            appearance=MSEAppearance(
                grooming_hygiene=GroomingHygiene.CASUALLY_GROOMED,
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
                stated_mood=Mood.DEPRESSED,
                mood_quote="I feel hopeless",
                affect_range=AffectRange.CONSTRICTED,
                affect_congruency=AffectCongruency.CONGRUENT,
                affect_stability=AffectStability.STABLE,
                affect_appropriateness="Appropriate"
            ),
            thought=MSEThought(
                thought_process=ThoughtProcess.LOGICAL,
                thought_content_general=["Depressed content"],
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
                insight=InsightLevel.FAIR,
                judgment=JudgmentLevel.GOOD,
                reliability="Reliable"
            )
        )
        
        narrative = mse.generate_narrative()
        
        assert "casually groomed" in narrative.lower()
        assert "cooperative" in narrative.lower()
        assert "depressed" in narrative.lower()
        assert "I feel hopeless" in narrative
        assert "logical" in narrative.lower()
        assert "oriented x4" in narrative.lower()


class TestRiskAssessment:
    """Test Risk Assessment model"""
    
    def test_create_risk_assessment_low_risk(self):
        """Test creating low-risk assessment"""
        risk = RiskAssessment(
            suicidal_ideation_status=SuicidalIdeationStatus.CONVINCINGLY_DENIES,
            si_overall_risk=RiskLevel.LOW,
            si_protective_factors=["Strong family support", "Engaged in treatment"]
        )
        
        assert risk.suicidal_ideation_status == SuicidalIdeationStatus.CONVINCINGLY_DENIES
        assert risk.si_overall_risk == RiskLevel.LOW
        assert len(risk.si_protective_factors) == 2
    
    def test_create_risk_assessment_high_risk(self):
        """Test creating high-risk assessment with active SI"""
        risk = RiskAssessment(
            suicidal_ideation_status=SuicidalIdeationStatus.ACTIVE_SI,
            si_plan_present=True,
            si_plan_details="Reports plan to overdose on medications",
            si_intent_present=True,
            si_means_access=True,
            si_means_details="Has access to prescription medications",
            si_history_of_attempts=True,
            si_attempt_details="Overdose attempt 2 years ago",
            si_risk_factors=["Hopelessness", "History of attempts", "Access to means"],
            si_protective_factors=["Responsibility to children"],
            si_overall_risk=RiskLevel.HIGH
        )
        
        assert risk.suicidal_ideation_status == SuicidalIdeationStatus.ACTIVE_SI
        assert risk.si_plan_present is True
        assert risk.si_overall_risk == RiskLevel.HIGH
        assert "Hopelessness" in risk.si_risk_factors


class TestStandardizedAssessments:
    """Test Standardized Assessment Results"""
    
    def test_create_phq9_result(self):
        """Test creating PHQ-9 result"""
        result = StandardizedAssessmentResult(
            assessment_name="PHQ-9",
            score=15,
            interpretation="Moderately Severe Depression"
        )
        
        assert result.assessment_name == "PHQ-9"
        assert result.score == 15
        assert result.interpretation == "Moderately Severe Depression"
    
    def test_create_gad7_result(self):
        """Test creating GAD-7 result"""
        result = StandardizedAssessmentResult(
            assessment_name="GAD-7",
            score=12,
            interpretation="Moderate Anxiety"
        )
        
        assert result.assessment_name == "GAD-7"
        assert result.score == 12
    
    def test_create_asq_result(self):
        """Test creating ASQ result (screen positive/negative)"""
        result = StandardizedAssessmentResult(
            assessment_name="ASQ",
            score=None,
            interpretation="Screen Positive"
        )
        
        assert result.assessment_name == "ASQ"
        assert result.score is None
        assert result.interpretation == "Screen Positive"


class TestCompositeClinicalNote:
    """Test Composite Clinical Note"""
    
    def test_create_composite_note(self):
        """Test creating a composite clinical note"""
        note = CompositeClinicalNote(
            session_id="session_123",
            session_start=datetime(2025, 10, 31, 14, 0, 0),
            session_end=datetime(2025, 10, 31, 14, 55, 0),
            duration_minutes=55,
            created_by="provider_789",
            clinic_id="clinic_abc",
            patient_id="patient_456"
        )
        
        assert note.session_id == "session_123"
        assert note.duration_minutes == 55
        assert note.clinic_id == "clinic_abc"
    
    def test_composite_note_with_mse(self):
        """Test composite note with MSE"""
        mse = MentalStatusExamination(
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
                affect_range=AffectRange.FULL_RANGE,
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
        
        note = CompositeClinicalNote(
            session_id="session_123",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=45,
            mental_status_exam=mse,
            created_by="provider_789",
            clinic_id="clinic_abc",
            patient_id="patient_456"
        )
        
        assert note.mental_status_exam is not None
        assert note.mental_status_exam.mood_affect.stated_mood == Mood.ANXIOUS
    
    def test_composite_note_with_all_components(self):
        """Test composite note with all components"""
        note = CompositeClinicalNote(
            session_id="session_456",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=60,
            audio_transcript="Patient discussed anxiety symptoms and work stress...",
            subjective_report="Patient reports increased anxiety over past week",
            interventions_used=["CBT", "Cognitive restructuring", "Relaxation techniques"],
            content_of_therapy="Explored automatic thoughts related to work performance",
            progress_toward_goals="Fair progress toward anxiety reduction",
            clinical_summary="Patient showing gradual improvement",
            created_by="provider_789",
            clinic_id="clinic_abc",
            patient_id="patient_456"
        )
        
        note.standardized_assessments.append(
            StandardizedAssessmentResult(
                assessment_name="GAD-7",
                score=10,
                interpretation="Moderate Anxiety"
            )
        )
        
        assert note.audio_transcript is not None
        assert len(note.interventions_used) == 3
        assert len(note.standardized_assessments) == 1
        assert note.to_dict() is not None
    
    def test_composite_note_narrative_summary(self):
        """Test generating narrative summary from composite note"""
        note = CompositeClinicalNote(
            session_id="session_789",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=45,
            subjective_report="Patient reports feeling overwhelmed",
            audio_transcript="Discussed coping strategies for managing stress...",
            interventions_used=["Active listening", "Psychoeducation"],
            progress_toward_goals="Minimal progress",
            created_by="provider_789",
            clinic_id="clinic_abc",
            patient_id="patient_456"
        )
        
        narrative = note.get_narrative_summary()
        
        assert "Subjective" in narrative
        assert "feeling overwhelmed" in narrative
        assert "Interventions" in narrative
        assert "Progress" in narrative

